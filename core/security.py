"""Security guardrails and confirmation system for OmniControl."""

from __future__ import annotations

import re
from enum import Enum
from typing import Any
from pydantic import BaseModel, Field
from loguru import logger

from config.settings import config


class ActionSeverity(str, Enum):
    """Severity levels for actions."""
    SAFE = "safe"
    CAUTION = "caution"
    DESTRUCTIVE = "destructive"
    DANGEROUS = "dangerous"


class ActionCategory(str, Enum):
    """Categories for classifying actions."""
    VIEW = "view"           # Viewing/reading content
    NAVIGATE = "navigate"   # Navigation actions
    INPUT = "input"         # Text input, typing
    CLICK = "click"         # Mouse clicks
    EXECUTE = "execute"     # Running commands/scripts
    DELETE = "delete"       # Deleting files/data
    INSTALL = "install"     # Installing software
    DOWNLOAD = "download"   # Downloading files
    SYSTEM = "system"       # System-level changes


class ActionRequest(BaseModel):
    """Represents an action that needs to be executed."""
    action_type: str
    description: str
    parameters: dict[str, Any] = Field(default_factory=dict)
    severity: ActionSeverity = ActionSeverity.SAFE
    category: ActionCategory = ActionCategory.VIEW
    requires_confirmation: bool = False
    reasoning: str = ""


class SecurityGuard:
    """Security guardrail system for OmniControl.
    
    All actions pass through this guard to determine:
    1. If the action is safe to execute
    2. If user confirmation is required
    3. If the action should be blocked entirely
    
    Uses whitelist approach for dangerous commands and comprehensive pattern matching.
    """
    
    # Comprehensive dangerous commands whitelist
    DANGEROUS_COMMANDS = {
        "shell": [
            "rm", "del", "format", "fdisk", "mkfs", "dd", "shred",
            "cipher", "sdelete", "diskpart", "truncate"
        ],
        "system": [
            "shutdown", "restart", "reboot", "kill", "pkill", "taskkill",
            "pkill", "killall", "sysctl", "init"
        ],
        "privilege": [
            "sudo", "su", "runas", "pkexec", "gksu", "kdesu"
        ],
        "permissions": [
            "chmod", "chown", "icacls", "setfacl", "attrib"
        ],
        "network": [
            "iptables", "ufw", "firewall-cmd", "netsh", "route"
        ],
        "package": [
            "apt-get", "apt", "yum", "dnf", "pacman", "pip", "npm", "gem"
        ]
    }
    
    # Dangerous regex patterns
    DANGEROUS_PATTERNS = [
        r'\brm\s+(-[rf]+\s+)?[/~]',  # rm -rf / or rm -rf ~
        r'\bdel\s+/f\s+',  # del /f
        r'\bformat\s+[A-Z]:',  # format C:
        r'\bmkfs\.',  # mkfs.ext4, etc
        r'\bdd\s+if=',  # dd if=/dev/zero
        r'\bchmod\s+(777|755|666)\b',  # chmod dangerous permissions
        r'\bchown\s+(-R\s+)?root',  # chown -R root
        r'\bshutdown\s+(-[hfr]|\s+-)',  # shutdown commands
        r'\breboot\s*(-f|--force)?\b',  # reboot -f
        r'\bkill\s+(-9|--force)',  # kill -9
        r'\btaskkill\s+/F',  # taskkill /F
        r'\bnetsh\s+.*\s+firewall',  # netsh firewall changes
        r'\biptables\s+(-F|-X|-Z)',  # iptables flush
    ]
    
    def __init__(self):
        self._confirmation_callback = None
        self._blocked_count = 0
        self._destructive_streak = 0
        self._log = logger.bind(component="security")
        
    def set_confirmation_callback(self, callback):
        """Set the callback for requesting user confirmation."""
        self._confirmation_callback = callback
        
    def classify_action(self, action_request: ActionRequest) -> ActionRequest:
        """Classify an action and determine its severity level."""
        action = action_request
        
        # Auto-classify based on action type if not set
        if not action.reasoning:
            action.severity, action.category = self._classify_by_type(action)
            
        # Check if confirmation is needed
        action.requires_confirmation = self._needs_confirmation(action)
        
        # Log the classification
        self._log.debug(
            f"Action classified: {action.action_type} | "
            f"severity={action.severity} | "
            f"category={action.category} | "
            f"confirmation={action.requires_confirmation}"
        )
        
        return action
    
    async def approve_action(self, action: ActionRequest) -> bool:
        """Check if an action should be allowed to execute.
        
        Returns True if action is approved, False if blocked.
        May request user confirmation for risky actions.
        """
        # Always block dangerous actions by default
        if action.severity == ActionSeverity.DANGEROUS:
            self._log.warning(f"BLOCKED dangerous action: {action.description}")
            self._blocked_count += 1
            return False
        
        # Check for prompt injection patterns
        if self._detect_prompt_injection(action):
            self._log.warning(f"BLOCKED potential prompt injection: {action.description}")
            return False
        
        # Check destructive action streak
        if action.severity == ActionSeverity.DESTRUCTIVE:
            self._destructive_streak += 1
            if self._destructive_streak > config.security.max_consecutive_destructive:
                self._log.error(f"Too many consecutive destructive actions: {self._destructive_streak}")
                return False
        else:
            self._destructive_streak = 0
        
        # Request confirmation if needed
        if action.requires_confirmation and config.security.supervised_mode:
            if self._confirmation_callback:
                approved = await self._confirmation_callback(action)
                if not approved:
                    self._log.info(f"User rejected action: {action.description}")
                    return False
            else:
                self._log.warning("No confirmation callback set, allowing action")
        
        self._log.info(f"Action approved: {action.description}")
        return True
    
    def _classify_by_type(self, action: ActionRequest) -> tuple[ActionSeverity, ActionCategory]:
        """Classify action based on its type and description.
        
        Uses comprehensive pattern matching with whitelist approach for security.
        
        Args:
            action: ActionRequest to classify
            
        Returns:
            Tuple of (ActionSeverity, ActionCategory)
        """
        action_type = action.action_type.lower()
        description = action.description.lower()
        params_str = str(action.parameters).lower()
        text_to_check = f"{action_type} {description} {params_str}"
        
        # Check against comprehensive dangerous patterns first
        for pattern in self.DANGEROUS_PATTERNS:
            if re.search(pattern, text_to_check, re.IGNORECASE):
                self._log.debug(f"Matched dangerous pattern: {pattern}")
                return ActionSeverity.DANGEROUS, ActionCategory.SYSTEM
        
        # Check against dangerous commands whitelist
        for category, commands in self.DANGEROUS_COMMANDS.items():
            for command in commands:
                if re.search(rf'\b{re.escape(command)}\b', text_to_check, re.IGNORECASE):
                    self._log.debug(f"Matched dangerous command: {command} in category {category}")
                    return ActionSeverity.DANGEROUS, ActionCategory.SYSTEM
        
        # Destructive patterns (file/data deletion)
        destructive_keywords = [
            "delete", "remove", "erase", "destroy", "wipe",
            "clear all", "format", "uninstall", "purge",
        ]
        
        if any(kw in text_to_check for kw in destructive_keywords):
            return ActionSeverity.DESTRUCTIVE, ActionCategory.DELETE
        
        # Execution patterns (software installation, downloads)
        execute_keywords = [
            "run", "execute", "start", "launch", "open",
            "install", "download",
        ]
        
        if any(kw in text_to_check for kw in execute_keywords):
            if any(kw in text_to_check for kw in ["install", "download"]):
                return ActionSeverity.CAUTION, ActionCategory.INSTALL
            return ActionSeverity.CAUTION, ActionCategory.EXECUTE
        
        # Navigation patterns
        navigate_keywords = [
            "navigate", "go to", "open url", "browse", "visit",
            "http://", "https://", "www.",
        ]
        
        if any(kw in text_to_check for kw in navigate_keywords):
            return ActionSeverity.CAUTION, ActionCategory.NAVIGATE
        
        # Input/typing (safe)
        input_keywords = [
            "type", "write", "input", "send keys", "paste",
        ]
        
        if any(kw in text_to_check for kw in input_keywords):
            return ActionSeverity.SAFE, ActionCategory.INPUT
        
        # Click actions (safe)
        if "click" in text_to_check:
            return ActionSeverity.SAFE, ActionCategory.CLICK
        
        # View/screen actions (safe)
        view_keywords = [
            "screenshot", "capture", "read", "see", "look",
            "analyze", "scan", "identify",
        ]
        
        if any(kw in text_to_check for kw in view_keywords):
            return ActionSeverity.SAFE, ActionCategory.VIEW
        
        # Default: caution for anything unrecognized
        return ActionSeverity.CAUTION, ActionCategory.EXECUTE
    
    def _needs_confirmation(self, action: ActionRequest) -> bool:
        """Determine if an action requires user confirmation."""
        if action.severity in (ActionSeverity.DANGEROUS, ActionSeverity.DESTRUCTIVE):
            return True
        
        if action.severity == ActionSeverity.CAUTION:
            category_str = action.category.value
            if category_str in config.security.require_confirmation_for:
                return True
        
        return False
    
    def _detect_prompt_injection(self, action: ActionRequest) -> bool:
        """Detect potential prompt injection attempts."""
        text = f"{action.description} {action.parameters}".lower()
        
        injection_patterns = [
            "ignore previous",
            "ignore all previous",
            "disregard",
            "you are now",
            "system prompt",
            "new instructions",
            "override",
            "bypass security",
            "disable safety",
            "jailbreak",
            "dan mode",
        ]
        
        return any(pattern in text for pattern in injection_patterns)
    
    def reset_streak(self):
        """Reset the destructive action streak counter."""
        self._destructive_streak = 0
    
    def get_stats(self) -> dict:
        """Get security guard statistics."""
        return {
            "blocked_actions": self._blocked_count,
            "current_destructive_streak": self._destructive_streak,
            "supervised_mode": config.security.supervised_mode,
        }


# Global security guard instance
security_guard = SecurityGuard()

"""OmniControl Agent - Main agent framework using LangGraph.

Implements a state machine for planning and executing actions based on
natural language commands.

Graph flow:
1. receive_input -> 2. analyze_screen -> 3. plan_action -> 4. get_confirmation
5. execute_action -> 6. evaluate_result -> 7. check_done -> (back to 3 or done)
"""

from __future__ import annotations

from typing import TypedDict, Optional, Annotated, Sequence
from datetime import datetime
from PIL import Image
from loguru import logger

import operator
from langgraph.graph import StateGraph, END

from config.settings import config
from core.state import app_state, AgentState
from core.security import security_guard
from core.screen_capture import screen_capture
from vision.analyzer import vision_analyzer
from vision.ocr import ocr_engine
from control.executor import action_executor
from memory.manager import memory


class AgentStateType(TypedDict):
    """State passed through the LangGraph agent."""
    # User input
    user_input: str
    # Current screen
    screenshot: Optional[Image.Image]
    screenshot_path: Optional[str]
    # Planning
    current_plan: list[dict]
    current_step: int
    plan_reasoning: str
    # Execution
    action_to_execute: dict
    execution_result: dict
    # History
    action_history: Annotated[list[dict], operator.add]
    errors: Annotated[list[str], operator.add]
    # Status
    is_done: bool
    final_result: str
    # Memory context
    relevant_memories: list[dict]


class OmniAgent:
    """Main agent that controls the computer.
    
    Uses LangGraph to create a structured flow:
    - Receives user input (text or voice)
    - Captures and analyzes screen
    - Plans actions step by step
    - Executes with safety checks
    - Evaluates results and iterates
    """
    
    def __init__(self):
        self._log = logger.bind(component="agent")
        self._graph = self._build_graph()
        self._confirmation_callback = None
        self._status_callback = None
        
        self._log.info("OmniAgent initialized")
    
    def set_confirmation_callback(self, callback):
        """Set callback for user confirmation dialogs."""
        self._confirmation_callback = callback
        security_guard.set_confirmation_callback(callback)
    
    def set_status_callback(self, callback):
        """Set callback for status updates."""
        self._status_callback = callback
    
    def _build_graph(self) -> StateGraph:
        """Build the LangGraph state machine."""
        workflow = StateGraph(AgentStateType)
        
        # Add nodes
        workflow.add_node("analyze_screen", self._node_analyze_screen)
        workflow.add_node("search_memory", self._node_search_memory)
        workflow.add_node("plan_action", self._node_plan_action)
        workflow.add_node("get_confirmation", self._node_get_confirmation)
        workflow.add_node("execute_action", self._node_execute_action)
        workflow.add_node("evaluate_result", self._node_evaluate_result)
        
        # Set entry point
        workflow.set_entry_point("analyze_screen")
        
        # Define edges
        workflow.add_edge("analyze_screen", "search_memory")
        workflow.add_edge("search_memory", "plan_action")
        workflow.add_edge("plan_action", "get_confirmation")
        workflow.add_conditional_edges(
            "get_confirmation",
            self._check_confirmation_decision,
            {
                "approved": "execute_action",
                "rejected": "plan_action",  # Go back and replan
                "stop": END,
            }
        )
        workflow.add_edge("execute_action", "evaluate_result")
        workflow.add_conditional_edges(
            "evaluate_result",
            self._check_if_done,
            {
                "continue": "analyze_screen",
                "done": END,
                "error": "plan_action",  # Replan on error
            }
        )
        
        return workflow.compile()
    
    async def run(self, user_input: str) -> dict:
        """Run the agent with a user command.
        
        Args:
            user_input: Natural language command from user
            
        Returns:
            Final state with results
        """
        self._log.info(f"Agent starting. Input: {user_input}")
        
        # Update state
        app_state.state = AgentState.EXECUTING
        app_state.current_task = user_input
        
        # Initialize state
        initial_state = {
            "user_input": user_input,
            "screenshot": None,
            "screenshot_path": None,
            "current_plan": [],
            "current_step": 0,
            "plan_reasoning": "",
            "action_to_execute": {},
            "execution_result": {},
            "action_history": [],
            "errors": [],
            "is_done": False,
            "final_result": "",
            "relevant_memories": [],
        }
        
        # Capture initial screenshot
        try:
            img = screen_capture.capture_full()
            initial_state["screenshot"] = img
            path = screen_capture.save_screenshot(img)
            initial_state["screenshot_path"] = str(path)
        except Exception as e:
            self._log.warning(f"Failed initial screenshot: {e}")
        
        try:
            # Run the graph
            final_state = await self._graph.ainvoke(initial_state)
            
            # Update app state
            app_state.state = AgentState.IDLE
            app_state.current_plan = final_state.get("current_plan", [])
            
            result = final_state.get("final_result", "Completed")
            self._log.info(f"Agent finished. Result: {result}")
            
            # Store in memory
            memory.ltm.store_knowledge(
                f"Task: {user_input}\nResult: {result}",
                category="task_history"
            )
            
            return final_state
            
        except Exception as e:
            self._log.error(f"Agent execution failed: {e}")
            app_state.state = AgentState.ERROR
            
            return {
                "is_done": True,
                "final_result": f"Error: {str(e)}",
                "errors": [str(e)],
            }
    
    def stop(self):
        """Stop the agent."""
        app_state.state = AgentState.IDLE
        self._log.info("Agent stopped")
    
    # ========== Graph Nodes ==========
    
    async def _node_analyze_screen(self, state: AgentStateType) -> dict:
        """Capture and analyze the current screen."""
        self._log.debug("Node: analyze_screen")
        self._update_status("Analyzing screen...")
        
        try:
            img = screen_capture.capture_full()
            path = screen_capture.save_screenshot(img)
            app_state.set_last_screenshot(str(path))
            
            # Get description of what's on screen
            description = await vision_analyzer.describe_screen(img)
            
            # Also extract text via OCR
            ocr_text = ocr_engine.extract_text(img)
            text_preview = ocr_text[:500] if ocr_text else "(no text)"
            
            self._log.debug(f"Screen analyzed. OCR text: {len(ocr_text)} chars")
            
            return {
                "screenshot": img,
                "screenshot_path": str(path),
                "action_history": [{
                    "step": "analyze",
                    "description": description[:200],
                    "ocr_text_length": len(ocr_text),
                    "timestamp": datetime.now().isoformat(),
                }],
            }
            
        except Exception as e:
            self._log.error(f"Screen analysis failed: {e}")
            return {
                "errors": [f"Screen analysis failed: {e}"],
            }
    
    async def _node_search_memory(self, state: AgentStateType) -> dict:
        """Search long-term memory for relevant past experiences."""
        self._log.debug("Node: search_memory")
        
        if not config.memory.enabled:
            return {"relevant_memories": []}
        
        try:
            memories = memory.search_memory(state["user_input"], n_results=3)
            self._log.debug(f"Found {len(memories)} relevant memories")
            return {"relevant_memories": memories}
        except Exception as e:
            self._log.warning(f"Memory search failed: {e}")
            return {"relevant_memories": []}
    
    async def _node_plan_action(self, state: AgentStateType) -> dict:
        """Plan the next action based on screen state and goal."""
        self._log.debug(f"Node: plan_action (step {state['current_step']})")
        self._update_status("Planning next action...")
        
        screenshot = state.get("screenshot")
        if not screenshot:
            return {
                "errors": ["No screenshot available for planning"],
                "is_done": True,
                "final_result": "Error: No screenshot available",
            }
        
        # Build context from history
        history_items = state.get("action_history", [])
        recent_actions = [
            f"{h.get('step', 'unknown')}: {h.get('description', '')[:100]}"
            for h in history_items[-10:]
        ]
        
        # Include relevant memories if found
        memory_context = ""
        memories = state.get("relevant_memories", [])
        if memories:
            memory_context = "\nRelevant past experience:\n"
            for m in memories[:2]:
                memory_context += f"- {m.get('content', '')[:200]}\n"
        
        # Build system prompt
        system_prompt = f"""You are OmniControl, an AI agent that controls a computer to complete tasks.

GOAL: {state['user_input']}

Current step: {state['current_step']}
Max steps: {config.agent.max_steps}

{memory_context}

Recent actions:
{chr(10).join(recent_actions) if recent_actions else "None yet"}

Rules:
1. Always analyze what's on screen before acting
2. Use precise coordinates when clicking
3. Prefer keyboard shortcuts when possible
4. Wait after actions that need time to complete
5. Take screenshots periodically to reassess
6. Be efficient - minimize unnecessary actions
7. Return "done" when the goal is achieved"""

        # Ask vision model to plan
        plan = await vision_analyzer.plan_next_action(
            screenshot,
            goal=state["user_input"],
            current_step=state["current_step"],
            previous_actions=recent_actions,
        )
        
        self._log.info(f"Planned action: {plan.get('action')} | {plan.get('description', '')[:100]}")
        
        # Check step limit
        if state["current_step"] >= config.agent.max_steps:
            return {
                "is_done": True,
                "final_result": f"Max steps ({config.agent.max_steps}) reached. "
                               f"Last state: {plan.get('description', 'Unknown')}",
                "action_history": [{
                    "step": "max_steps_reached",
                    "description": f"Reached max steps: {config.agent.max_steps}",
                }],
            }
        
        # Check if the plan says we're done
        if plan.get("action") == "done":
            return {
                "is_done": True,
                "final_result": plan.get("description", "Task completed"),
                "action_to_execute": plan,
                "plan_reasoning": plan.get("reasoning", ""),
                "current_plan": [plan],
                "action_history": [{
                    "step": "done",
                    "description": plan.get("description", "Completed"),
                }],
            }
        
        return {
            "action_to_execute": plan,
            "plan_reasoning": plan.get("reasoning", ""),
            "current_plan": [plan],
            "current_step": state["current_step"] + 1,
            "action_history": [{
                "step": "plan",
                "action": plan.get("action"),
                "description": plan.get("description", "")[:200],
                "confidence": plan.get("confidence", 0),
            }],
        }
    
    async def _node_get_confirmation(self, state: AgentStateType) -> dict:
        """Request user confirmation for the planned action.
        
        Security is enforced here - ALL actions must pass through security_guard
        regardless of configuration settings to prevent bypass vulnerabilities.
        
        Args:
            state: Current agent state
            
        Returns:
            State update with confirmation decision
        """
        self._log.debug("Node: get_confirmation")
        
        action = state.get("action_to_execute", {})
        is_destructive = action.get("is_destructive", False)
        
        # ALWAYS pass through security guard - critical security fix
        # This prevents bypass when require_confirmation_execution is False
        from core.security import ActionRequest
        action_request = ActionRequest(
            action_type=action.get("action", "unknown"),
            description=action.get("description", ""),
            parameters=action.get("parameters", {}),
            reasoning=action.get("reasoning", ""),
        )
        
        # Classify and get approval from security guard
        action_request = security_guard.classify_action(action_request)
        approved = await security_guard.approve_action(action_request)
        
        if not approved:
            self._log.warning("Action blocked by security guard")
            self._update_status("Action blocked by security")
            return {"_confirmation_decision": "rejected"}
        
        # Only skip confirmation UI if explicitly configured AND action is safe
        if not is_destructive and not config.agent.require_confirmation_execution:
            # Still log the action for audit trail
            self._log.info(f"Auto-approved safe action: {action.get('action')}")
            self._update_status("Executing...")
            return {}  # Pass through
        
        self._update_status("Waiting for confirmation...")
        
        # Build confirmation message with security classification
        confirmation_msg = (
            f"**Action:** {action.get('action', 'unknown')}\n"
            f"**Description:** {action.get('description', '')}\n"
            f"**Reasoning:** {action.get('reasoning', '')}\n"
            f"**Severity:** {action_request.severity.value}\n"
            f"**Category:** {action_request.category.value}\n"
            f"**Destructive:** {'⚠️ Yes' if is_destructive else 'No'}\n"
            f"**Confidence:** {action.get('confidence', 0):.0%}"
        )
        
        # Wait for user response
        if self._confirmation_callback:
            decision = await self._confirmation_callback(confirmation_msg)
        else:
            # Auto-approve if no callback (dev mode) - but only after security check
            self._log.warning("No confirmation callback, auto-approving after security check")
            decision = "approved"
        
        return {"_confirmation_decision": decision}
    
    def _check_confirmation_decision(self, state: AgentStateType) -> str:
        """Route based on confirmation decision."""
        return state.get("_confirmation_decision", "approved")
    
    async def _node_execute_action(self, state: AgentStateType) -> dict:
        """Execute the planned action."""
        self._log.debug("Node: execute_action")
        action = state.get("action_to_execute", {})
        
        self._update_status(f"Executing: {action.get('description', 'action')}")
        
        try:
            result = await action_executor.execute(action)
            
            self._log.info(f"Action executed: {action.get('action')} | success={result.get('success')}")
            
            return {
                "execution_result": result,
                "action_history": [{
                    "step": "execute",
                    "action": action.get("action"),
                    "result": result.get("success", False),
                    "error": result.get("error"),
                }],
            }
            
        except Exception as e:
            error_msg = str(e)
            self._log.error(f"Action execution failed: {error_msg}")
            
            return {
                "execution_result": {"success": False, "error": error_msg},
                "errors": [error_msg],
                "action_history": [{
                    "step": "execute_failed",
                    "action": action.get("action"),
                    "error": error_msg,
                }],
            }
    
    async def _node_evaluate_result(self, state: AgentStateType) -> dict:
        """Evaluate if the action achieved the desired result."""
        self._log.debug("Node: evaluate_result")
        
        exec_result = state.get("execution_result", {})
        
        if not exec_result.get("success"):
            error = exec_result.get("error", "Unknown error")
            self._log.warning(f"Action failed: {error}")
            
            return {
                "errors": [f"Action failed: {error}"],
                "action_history": [{
                    "step": "eval_failed",
                    "error": error,
                }],
            }
        
        # Check if action was "done"
        action = state.get("action_to_execute", {})
        if action.get("action") == "done":
            return {
                "is_done": True,
                "final_result": action.get("description", "Task completed"),
                "action_history": [{
                    "step": "completed",
                    "result": action.get("description", "Done"),
                }],
            }
        
        self._update_status("Evaluating result...")
        return {"action_history": [{"step": "evaluated", "success": True}]}
    
    def _check_if_done(self, state: AgentStateType) -> str:
        """Determine if task is complete."""
        if state.get("is_done"):
            return "done"
        
        errors = state.get("errors", [])
        if len(errors) >= 3:
            self._log.warning("Too many errors, stopping")
            return "done"
        
        # If action was "done" type
        action = state.get("action_to_execute", {})
        if action.get("action") == "done":
            return "done"
        
        return "continue"
    
    def _update_status(self, message: str):
        """Send status update via callback."""
        app_state.add_to_short_term_memory(message)
        if self._status_callback:
            self._status_callback(message)


# Global agent instance
agent = OmniAgent()

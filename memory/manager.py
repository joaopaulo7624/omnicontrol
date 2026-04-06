"""Memory system - Short-term and long-term memory with vector DB.

Uses ChromaDB for semantic search over past actions and knowledge.
"""

from __future__ import annotations

import json
from typing import Optional
from datetime import datetime
from pathlib import Path
from loguru import logger

from config.settings import config


class ShortTermMemory:
    """In-memory short-term context for current session."""
    
    def __init__(self, max_items: int = 50):
        self._max_items = max_items
        self._actions: list[dict] = []
        self._observations: list[str] = []
        self._errors: list[str] = []
        self._log = logger.bind(component="stm")
    
    def add_action(self, action: str, result: str, success: bool = True):
        """Record an action and its result."""
        entry = {
            "action": action,
            "result": result,
            "success": success,
            "timestamp": datetime.now().isoformat(),
        }
        self._actions.append(entry)
        self._trim()
    
    def add_observation(self, observation: str):
        """Add an observation about the current state."""
        self._observations.append(observation)
        self._trim()
    
    def add_error(self, error: str):
        """Record an error that occurred."""
        self._errors.append(error)
        self._trim()
    
    def get_context(self, max_actions: int = 10) -> dict:
        """Get current short-term context."""
        return {
            "recent_actions": self._actions[-max_actions:],
            "recent_observations": self._observations[-5:],
            "recent_errors": self._errors[-3:],
        }
    
    def get_summary(self) -> str:
        """Get a text summary of recent activity."""
        parts = []
        
        if self._actions:
            recent = self._actions[-5:]
            parts.append("Recent actions:")
            for i, a in enumerate(recent, 1):
                status = "✓" if a["success"] else "✗"
                parts.append(f"  {i}. {status} {a['action']} -> {a['result'][:100]}")
        
        if self._errors:
            parts.append("\nRecent errors:")
            for e in self._errors[-3:]:
                parts.append(f"  - {e[:100]}")
        
        return "\n".join(parts) if parts else "No recent activity"
    
    def clear(self):
        """Clear short-term memory."""
        self._actions.clear()
        self._observations.clear()
        self._errors.clear()
    
    def _trim(self):
        """Trim to max size."""
        if len(self._actions) > self._max_items:
            self._actions = self._actions[-self._max_items:]
        if len(self._observations) > self._max_items:
            self._observations = self._observations[-self._max_items:]
        if len(self._errors) > self._max_items:
            self._errors = self._errors[-self._max_items:]


class LongTermMemory:
    """Persistent vector-based memory using ChromaDB.
    
    Enables semantic search over past actions and learned knowledge.
    """
    
    def __init__(self):
        self._log = logger.bind(component="ltm")
        self._collection = None
        self._initialized = False
        
        if config.memory.enabled:
            self._initialize()
    
    def _initialize(self):
        """Initialize ChromaDB."""
        try:
            import chromadb
            from chromadb.utils import embedding_functions
            
            persist_dir = Path(config.memory.persist_directory)
            persist_dir.mkdir(parents=True, exist_ok=True)
            
            # Initialize client
            client = chromadb.PersistentClient(path=str(persist_dir))
            
            # Use sentence transformer embeddings
            try:
                embedding_func = embedding_functions.SentenceTransformerEmbeddingFunction(
                    model_name=config.memory.embedding_model
                )
            except Exception as e:
                self._log.warning(f"Failed to load embedding model: {e}, using default")
                embedding_func = embedding_functions.DefaultEmbeddingFunction()
            
            # Get or create collection
            self._collection = client.get_or_create_collection(
                name=config.memory.collection_name,
                embedding_function=embedding_func,
                metadata={"hnsw:space": "cosine"},
            )
            
            self._initialized = True
            self._log.info(
                f"Long-term memory initialized: "
                f"{self._collection.count()} items"
            )
            
        except ImportError:
            self._log.warning("chromadb not installed, long-term memory disabled")
        except Exception as e:
            self._log.error(f"Failed to initialize long-term memory: {e}")
    
    def store(self, content: str, metadata: Optional[dict] = None) -> str:
        """Store content in long-term memory.
        
        Args:
            content: Text content to store
            metadata: Optional metadata dict
            
        Returns:
            ID of stored item
        """
        if not self._initialized:
            self._log.warning("LTM not initialized, cannot store")
            return ""
        
        try:
            import hashlib
            item_id = hashlib.md5(
                f"{content[:100]}-{datetime.now().isoformat()}".encode()
            ).hexdigest()
            
            meta = metadata or {}
            meta["stored_at"] = datetime.now().isoformat()
            
            self._collection.add(
                documents=[content],
                ids=[item_id],
                metadatas=[meta],
            )
            
            self._log.debug(f"Stored in LTM: {item_id}")
            return item_id
            
        except Exception as e:
            self._log.error(f"Failed to store in LTM: {e}")
            return ""
    
    def search(self, query: str, n_results: int = 5) -> list[dict]:
        """Search long-term memory for relevant information.
        
        Args:
            query: Search query
            n_results: Number of results to return
            
        Returns:
            List of results with content and metadata
        """
        if not self._initialized:
            self._log.warning("LTM not initialized, cannot search")
            return []
        
        try:
            results = self._collection.query(
                query_texts=[query],
                n_results=n_results,
            )
            
            items = []
            for i, doc in enumerate(results.get("documents", [[]])[0]):
                item = {
                    "content": doc,
                    "id": results.get("ids", [[]])[0][i] if i < len(results.get("ids", [[]])[0]) else "",
                    "metadata": results.get("metadatas", [[]])[0][i] if i < len(results.get("metadatas", [[]])[0]) else {},
                    "distance": results.get("distances", [[]])[0][i] if i < len(results.get("distances", [[]])[0]) else None,
                }
                items.append(item)
            
            return items
            
        except Exception as e:
            self._log.error(f"Failed to search LTM: {e}")
            return []
    
    def store_action(self, task: str, action: str, result: str):
        """Store an action record in LTM."""
        content = f"Task: {task}\nAction: {action}\nResult: {result}"
        self.store(content, {
            "type": "action",
            "task": task,
            "action": action,
        })
    
    def store_knowledge(self, knowledge: str, category: str = "general"):
        """Store learned knowledge."""
        self.store(knowledge, {
            "type": "knowledge",
            "category": category,
        })
    
    def get_task_history(self, task_pattern: str, n_results: int = 3) -> list[dict]:
        """Find similar past tasks."""
        return self.search(f"Task: {task_pattern}", n_results=n_results)
    
    @property
    def count(self) -> int:
        """Get number of items in LTM."""
        if self._initialized and self._collection:
            return self._collection.count()
        return 0


class MemoryManager:
    """Unified interface for both short and long-term memory."""
    
    def __init__(self):
        self.stm = ShortTermMemory()
        self.ltm = LongTermMemory()
        self._log = logger.bind(component="memory")
    
    def record_action(self, task: str, action: str, result: str, success: bool = True):
        """Record an action in both memories."""
        self.stm.add_action(action, result, success)
        self.ltm.store_action(task, action, result)
    
    def add_context(self, observation: str):
        """Add context to short-term memory."""
        self.stm.add_observation(observation)
    
    def search_memory(self, query: str) -> list[dict]:
        """Search long-term memory."""
        return self.ltm.search(query)
    
    def get_context_summary(self) -> str:
        """Get current context summary for the agent."""
        return self.stm.get_summary()
    
    def store_knowledge(self, knowledge: str, category: str = "general"):
        """Store knowledge in long-term memory."""
        self.ltm.store_knowledge(knowledge, category)
    
    def get_stats(self) -> dict:
        """Get memory statistics."""
        return {
            "stm_actions": len(self.stm._actions),
            "stm_observations": len(self.stm._observations),
            "stm_errors": len(self.stm._errors),
            "ltm_items": self.ltm.count,
        }


# Global memory manager instance
memory = MemoryManager()

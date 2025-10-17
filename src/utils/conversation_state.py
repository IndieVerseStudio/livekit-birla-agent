"""
Conversation State Management System
Tracks conversation mode, intent, flow state, and provides error recovery.
File-based JSON storage with session scoping.
"""

import json
import os
from datetime import datetime
from typing import Dict, Any, Optional, List
from pathlib import Path
import threading
from enum import Enum


class ConversationMode(str, Enum):
    """Conversation modes for routing agent behavior"""
    GREETING = "GREETING"
    PROBLEM_STATEMENT = "PROBLEM_STATEMENT"
    PROBLEM_SOLVING = "PROBLEM_SOLVING"
    ANSWERING_QUESTION = "ANSWERING_QUESTION"
    PROVIDING_DATA = "PROVIDING_DATA"
    CLARIFICATION = "CLARIFICATION"
    OFF_TOPIC = "OFF_TOPIC"
    CLOSING = "CLOSING"


class FlowStep(str, Enum):
    """Common flow steps across different intents"""
    GREETING = "GREETING"
    IDENTITY_VERIFICATION = "IDENTITY_VERIFICATION"
    NAME_CONFIRMATION = "NAME_CONFIRMATION"
    INTENT_CLASSIFICATION = "INTENT_CLASSIFICATION"
    DATA_COLLECTION = "DATA_COLLECTION"
    PROCESSING = "PROCESSING"
    RESOLUTION = "RESOLUTION"
    RECORD_CREATION = "RECORD_CREATION"
    CLOSURE = "CLOSURE"


class ConversationStateManager:
    """
    Manages conversation state with file-based JSON persistence.
    Thread-safe for concurrent access within a session.
    """
    
    def __init__(self, state_dir: str = "conversation_states"):
        """
        Initialize state manager
        
        Args:
            state_dir: Directory to store state files
        """
        self.state_dir = Path(state_dir)
        self.state_dir.mkdir(exist_ok=True)
        self._locks = {}  # Per-session locks for thread safety
        self._lock = threading.Lock()  # Lock for _locks dict access
    
    def _get_session_lock(self, session_id: str) -> threading.Lock:
        """Get or create a lock for a specific session"""
        with self._lock:
            if session_id not in self._locks:
                self._locks[session_id] = threading.Lock()
            return self._locks[session_id]
    
    def _get_state_file_path(self, session_id: str) -> Path:
        """Get the file path for a session's state"""
        # Sanitize session_id for filesystem
        safe_session_id = "".join(c for c in session_id if c.isalnum() or c in ('-', '_'))
        return self.state_dir / f"state_{safe_session_id}.json"
    
    def initialize_state(self, session_id: str, initial_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Initialize a new conversation state
        
        Args:
            session_id: Unique session identifier (typically room name)
            initial_data: Optional initial data to merge into state
            
        Returns:
            Initialized state dictionary
        """
        lock = self._get_session_lock(session_id)
        
        with lock:
            default_state = {
                "session_id": session_id,
                "conversation_mode": ConversationMode.GREETING,
                "current_intent": None,
                "intent_confidence": 0.0,
                "flow_state": {
                    "step": FlowStep.GREETING,
                    "completed_steps": [],
                    "data": {}
                },
                "customer_data": {
                    "opus_id": None,
                    "phone": None,
                    "name": None,
                    "user_type": None,  # PAINTER or CONTRACTOR
                    "calling_from_registered": None
                },
                "last_agent_action": "GREETING",
                "last_user_input": None,
                "turn_count": 0,
                "error_recovery": {
                    "empty_response_count": 0,
                    "confusion_count": 0,
                    "last_error": None,
                    "recovery_attempts": 0
                },
                "conversation_history_summary": [],
                "metadata": {
                    "started_at": datetime.now().isoformat(),
                    "last_updated": datetime.now().isoformat(),
                    "version": "1.0"
                }
            }
            
            # Merge initial data if provided
            if initial_data:
                default_state.update(initial_data)
            
            # Write to file
            state_file = self._get_state_file_path(session_id)
            with open(state_file, 'w', encoding='utf-8') as f:
                json.dump(default_state, f, indent=2, ensure_ascii=False)
            
            return default_state
    
    def get_state(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Get current conversation state
        
        Args:
            session_id: Session identifier
            
        Returns:
            State dictionary or None if not found
        """
        lock = self._get_session_lock(session_id)
        
        with lock:
            state_file = self._get_state_file_path(session_id)
            
            if not state_file.exists():
                return None
            
            try:
                with open(state_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error reading state for {session_id}: {e}")
                return None
    
    def update_state(self, session_id: str, updates: Dict[str, Any], merge: bool = True) -> Dict[str, Any]:
        """
        Update conversation state
        
        Args:
            session_id: Session identifier
            updates: Dictionary of fields to update
            merge: If True, deep merge. If False, replace top-level keys
            
        Returns:
            Updated state dictionary
        """
        lock = self._get_session_lock(session_id)
        
        with lock:
            # Get current state or initialize if not exists
            current_state = self.get_state(session_id)
            if current_state is None:
                current_state = self.initialize_state(session_id)
            
            # Update metadata
            updates["metadata"] = updates.get("metadata", {})
            updates["metadata"]["last_updated"] = datetime.now().isoformat()
            
            # Merge or replace
            if merge:
                current_state = self._deep_merge(current_state, updates)
            else:
                current_state.update(updates)
            
            # Increment turn count if user input changed
            if "last_user_input" in updates and updates["last_user_input"]:
                current_state["turn_count"] = current_state.get("turn_count", 0) + 1
            
            # Write to file
            state_file = self._get_state_file_path(session_id)
            with open(state_file, 'w', encoding='utf-8') as f:
                json.dump(current_state, f, indent=2, ensure_ascii=False)
            
            return current_state
    
    def _deep_merge(self, base: Dict, update: Dict) -> Dict:
        """Deep merge two dictionaries"""
        result = base.copy()
        
        for key, value in update.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._deep_merge(result[key], value)
            else:
                result[key] = value
        
        return result
    
    def transition_step(self, session_id: str, new_step: str, mark_completed: bool = True) -> Dict[str, Any]:
        """
        Transition to a new flow step
        
        Args:
            session_id: Session identifier
            new_step: New step to transition to
            mark_completed: Whether to mark current step as completed
            
        Returns:
            Updated state dictionary
        """
        state = self.get_state(session_id)
        if not state:
            state = self.initialize_state(session_id)
        
        current_step = state.get("flow_state", {}).get("step")
        completed_steps = state.get("flow_state", {}).get("completed_steps", [])
        
        # Mark current step as completed
        if mark_completed and current_step and current_step not in completed_steps:
            completed_steps.append(current_step)
        
        updates = {
            "flow_state": {
                "step": new_step,
                "completed_steps": completed_steps
            }
        }
        
        return self.update_state(session_id, updates, merge=True)
    
    def record_error(self, session_id: str, error_type: str, error_details: Optional[str] = None) -> Dict[str, Any]:
        """
        Record an error for recovery tracking
        
        Args:
            session_id: Session identifier
            error_type: Type of error (empty_response, confusion, tool_failure)
            error_details: Optional error details
            
        Returns:
            Updated state dictionary
        """
        state = self.get_state(session_id)
        if not state:
            state = self.initialize_state(session_id)
        
        error_recovery = state.get("error_recovery", {})
        
        # Increment appropriate counter
        if error_type == "empty_response":
            error_recovery["empty_response_count"] = error_recovery.get("empty_response_count", 0) + 1
        elif error_type == "confusion":
            error_recovery["confusion_count"] = error_recovery.get("confusion_count", 0) + 1
        
        error_recovery["last_error"] = {
            "type": error_type,
            "details": error_details,
            "timestamp": datetime.now().isoformat()
        }
        error_recovery["recovery_attempts"] = error_recovery.get("recovery_attempts", 0) + 1
        
        updates = {"error_recovery": error_recovery}
        
        return self.update_state(session_id, updates, merge=True)
    
    def reset_error_count(self, session_id: str) -> Dict[str, Any]:
        """Reset error counters after successful recovery"""
        updates = {
            "error_recovery": {
                "empty_response_count": 0,
                "confusion_count": 0,
                "recovery_attempts": 0
            }
        }
        return self.update_state(session_id, updates, merge=True)
    
    def add_to_history_summary(self, session_id: str, event: str, max_history: int = 10) -> Dict[str, Any]:
        """
        Add an event to conversation history summary
        
        Args:
            session_id: Session identifier
            event: Event description (e.g., "Collected opus_id", "Verified identity")
            max_history: Maximum number of history items to keep
            
        Returns:
            Updated state dictionary
        """
        state = self.get_state(session_id)
        if not state:
            state = self.initialize_state(session_id)
        
        history = state.get("conversation_history_summary", [])
        history.append({
            "event": event,
            "timestamp": datetime.now().isoformat()
        })
        
        # Keep only last max_history items
        if len(history) > max_history:
            history = history[-max_history:]
        
        updates = {"conversation_history_summary": history}
        
        return self.update_state(session_id, updates, merge=True)
    
    def cleanup_state(self, session_id: str) -> bool:
        """
        Clean up state file when conversation ends
        
        Args:
            session_id: Session identifier
            
        Returns:
            True if cleanup successful, False otherwise
        """
        lock = self._get_session_lock(session_id)
        
        with lock:
            state_file = self._get_state_file_path(session_id)
            
            try:
                if state_file.exists():
                    # Archive instead of delete (optional - for debugging)
                    archive_file = state_file.with_suffix('.json.archived')
                    state_file.rename(archive_file)
                    return True
            except Exception as e:
                print(f"Error cleaning up state for {session_id}: {e}")
                return False
        
        # Clean up lock
        with self._lock:
            if session_id in self._locks:
                del self._locks[session_id]
        
        return True
    
    def get_context_summary(self, session_id: str) -> str:
        """
        Get a concise summary of conversation state for LLM injection
        
        Args:
            session_id: Session identifier
            
        Returns:
            Formatted context string
        """
        state = self.get_state(session_id)
        if not state:
            return "[New conversation - no state yet]"
        
        mode = state.get("conversation_mode", "UNKNOWN")
        intent = state.get("current_intent") or "Not yet determined"
        step = state.get("flow_state", {}).get("step", "UNKNOWN")
        turn = state.get("turn_count", 0)
        
        customer = state.get("customer_data", {})
        customer_info = ""
        if customer.get("name"):
            customer_info = f"{customer.get('user_type', '')} ({customer.get('name')}, {customer.get('opus_id', 'N/A')})"
        
        last_action = state.get("last_agent_action", "None")
        
        # Error recovery info
        error_recovery = state.get("error_recovery", {})
        error_info = ""
        if error_recovery.get("confusion_count", 0) > 0 or error_recovery.get("empty_response_count", 0) > 0:
            error_info = f" | ⚠️ Errors: {error_recovery.get('confusion_count', 0)} confusion, {error_recovery.get('empty_response_count', 0)} empty"
        
        context = f"""[CONVERSATION CONTEXT]
Mode: {mode} | Intent: {intent} | Step: {step}
{f'Customer: {customer_info}' if customer_info else 'Customer: Not yet identified'}
Last Action: {last_action} | Turn: {turn}{error_info}

[Continue naturally based on user's response]"""
        
        return context


# Global instance
_state_manager: Optional[ConversationStateManager] = None


def get_state_manager() -> ConversationStateManager:
    """Get or create global state manager instance"""
    global _state_manager
    if _state_manager is None:
        _state_manager = ConversationStateManager()
    return _state_manager


def init_conversation_state(session_id: str, initial_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Initialize conversation state for a session"""
    return get_state_manager().initialize_state(session_id, initial_data)


def get_conversation_state(session_id: str) -> Optional[Dict[str, Any]]:
    """Get current conversation state"""
    return get_state_manager().get_state(session_id)


def update_conversation_state(session_id: str, updates: Dict[str, Any], merge: bool = True) -> Dict[str, Any]:
    """Update conversation state"""
    return get_state_manager().update_state(session_id, updates, merge)


def get_context_summary(session_id: str) -> str:
    """Get context summary for LLM injection"""
    return get_state_manager().get_context_summary(session_id)


def cleanup_conversation_state(session_id: str) -> bool:
    """Cleanup state when conversation ends"""
    return get_state_manager().cleanup_state(session_id)


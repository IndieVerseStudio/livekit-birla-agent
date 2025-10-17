"""
State Injector for Auto-Injecting Context into LLM Calls
Hooks into LiveKit agent session to automatically inject conversation state
before each LLM call, making the agent context-aware.
"""

from typing import Optional
from utils.conversation_state import get_context_summary


class StateInjector:
    """
    Handles automatic injection of conversation state into LLM context.
    Provides concise, relevant context without overwhelming the prompt.
    """
    
    def __init__(self):
        self.injection_enabled = True
        self.max_context_length = 500  # chars
    
    def get_injected_context(self, session_id: str, user_input: Optional[str] = None) -> str:
        """
        Get formatted context to inject before LLM call
        
        Args:
            session_id: Session identifier
            user_input: Current user input (optional, for context)
            
        Returns:
            Formatted context string to prepend to instructions
        """
        if not self.injection_enabled:
            return ""
        
        # Get state summary
        context_summary = get_context_summary(session_id)
        
        # Add user input if provided
        if user_input:
            context_summary += f"\n\nUser just said: \"{user_input}\""
        
        # Truncate if too long
        if len(context_summary) > self.max_context_length:
            context_summary = context_summary[:self.max_context_length] + "..."
        
        return context_summary
    
    def format_instruction_with_context(
        self,
        base_instructions: str,
        session_id: str,
        user_input: Optional[str] = None
    ) -> str:
        """
        Format instructions with injected context
        
        Args:
            base_instructions: Base agent instructions
            session_id: Session identifier
            user_input: Current user input
            
        Returns:
            Instructions with context prepended
        """
        context = self.get_injected_context(session_id, user_input)
        
        if not context:
            return base_instructions
        
        # Inject context at the top, separated by newlines
        return f"{context}\n\n{'='*80}\n\n{base_instructions}"
    
    def enable(self):
        """Enable automatic context injection"""
        self.injection_enabled = True
    
    def disable(self):
        """Disable automatic context injection"""
        self.injection_enabled = False
    
    def set_max_context_length(self, length: int):
        """Set maximum context length in characters"""
        self.max_context_length = max(100, length)  # Minimum 100 chars


# Global instance
_state_injector: Optional[StateInjector] = None


def get_state_injector() -> StateInjector:
    """Get or create global state injector instance"""
    global _state_injector
    if _state_injector is None:
        _state_injector = StateInjector()
    return _state_injector


def inject_context_into_instructions(
    base_instructions: str,
    session_id: str,
    user_input: Optional[str] = None
) -> str:
    """
    Inject conversation context into instructions
    
    Args:
        base_instructions: Base agent instructions
        session_id: Session identifier
        user_input: Current user input
        
    Returns:
        Instructions with context injected
    """
    return get_state_injector().format_instruction_with_context(
        base_instructions,
        session_id,
        user_input
    )


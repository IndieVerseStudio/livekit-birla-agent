"""
Prerequisite Checker
Ensures common prerequisites (identity, name verification) are completed
before entering intent-specific flows.
"""

from typing import Dict, Any, Optional
from livekit.agents import function_tool, RunContext
from utils.conversation_state import get_conversation_state, update_conversation_state


class PrerequisiteChecker:
    """
    Checks and manages common prerequisites that must be completed
    before entering intent-specific flows.
    """
    
    REQUIRED_PREREQUISITES = {
        "identity_verified": False,
        "name_confirmed": False,
        "customer_data_collected": False
    }
    
    def check_prerequisites(self, session_id: str) -> Dict[str, Any]:
        """
        Check if all prerequisites are completed
        
        Args:
            session_id: Session identifier
            
        Returns:
            Dictionary with completion status and missing items
        """
        state = get_conversation_state(session_id)
        
        if not state:
            return {
                "all_complete": False,
                "missing": list(self.REQUIRED_PREREQUISITES.keys()),
                "prerequisites": self.REQUIRED_PREREQUISITES.copy()
            }
        
        # Get prerequisites from state
        prerequisites = state.get("prerequisites", self.REQUIRED_PREREQUISITES.copy())
        
        # Check customer data
        customer_data = state.get("customer_data", {})
        
        # Update prerequisite status based on state
        prerequisites["identity_verified"] = bool(customer_data.get("opus_id") or customer_data.get("phone"))
        prerequisites["name_confirmed"] = bool(customer_data.get("name"))
        prerequisites["customer_data_collected"] = (
            prerequisites["identity_verified"] and 
            prerequisites["name_confirmed"] and
            customer_data.get("user_type") is not None
        )
        
        # Update state with current prerequisites
        update_conversation_state(session_id, {"prerequisites": prerequisites}, merge=True)
        
        # Find missing prerequisites
        missing = [key for key, value in prerequisites.items() if not value]
        
        return {
            "all_complete": len(missing) == 0,
            "missing": missing,
            "prerequisites": prerequisites,
            "customer_data": customer_data
        }
    
    def get_next_prerequisite_action(self, session_id: str) -> Optional[str]:
        """
        Get the next action needed to complete prerequisites
        
        Args:
            session_id: Session identifier
            
        Returns:
            Action string or None if all complete
        """
        check_result = self.check_prerequisites(session_id)
        
        if check_result["all_complete"]:
            return None
        
        missing = check_result["missing"]
        
        if "identity_verified" in missing:
            return "VERIFY_IDENTITY"
        elif "name_confirmed" in missing:
            return "CONFIRM_NAME"
        elif "customer_data_collected" in missing:
            return "COLLECT_USER_TYPE"
        
        return None
    
    def mark_prerequisite_complete(self, session_id: str, prerequisite: str) -> Dict[str, Any]:
        """
        Mark a specific prerequisite as complete
        
        Args:
            session_id: Session identifier
            prerequisite: Name of prerequisite to mark complete
            
        Returns:
            Updated prerequisites status
        """
        state = get_conversation_state(session_id)
        
        if not state:
            return {"success": False, "error": "No state found"}
        
        prerequisites = state.get("prerequisites", self.REQUIRED_PREREQUISITES.copy())
        
        if prerequisite in prerequisites:
            prerequisites[prerequisite] = True
            update_conversation_state(session_id, {"prerequisites": prerequisites}, merge=True)
        
        return {
            "success": True,
            "prerequisite": prerequisite,
            "all_complete": all(prerequisites.values())
        }


# Global instance
_prerequisite_checker: Optional[PrerequisiteChecker] = None


def get_prerequisite_checker() -> PrerequisiteChecker:
    """Get or create global prerequisite checker instance"""
    global _prerequisite_checker
    if _prerequisite_checker is None:
        _prerequisite_checker = PrerequisiteChecker()
    return _prerequisite_checker


@function_tool()
async def check_prerequisites_tool(context: RunContext) -> Dict[str, Any]:
    """
    Check if common prerequisites are completed before entering intent flow.
    
    Call this BEFORE loading any intent-specific instructions.
    Prerequisites include:
    - Identity verified (opus_id or phone collected)
    - Name confirmed
    - User type collected (PAINTER or CONTRACTOR)
    
    Returns:
        - all_complete: True if ready for intent flow
        - missing: List of missing prerequisites
        - next_action: What to do next if not complete
        
    If all_complete is False, you must complete prerequisites first
    before proceeding to intent-specific flow.
    """
    session_id = context.room.name if hasattr(context, 'room') else "default"
    checker = get_prerequisite_checker()
    
    result = checker.check_prerequisites(session_id)
    next_action = checker.get_next_prerequisite_action(session_id)
    
    # Add guidance based on missing prerequisites
    guidance = ""
    if not result["all_complete"]:
        if "identity_verified" in result["missing"]:
            guidance = "Ask: 'Kya aap apne registered mobile number se call kar rahe hain?' Then proceed with identity verification."
        elif "name_confirmed" in result["missing"]:
            guidance = f"Ask: 'Kya aapka naam {result['customer_data'].get('name', '[name from lookup]')} hai?' to confirm identity."
        elif "customer_data_collected" in result["missing"]:
            guidance = "Collect user_type from database lookup and update state with update_customer_data_tool()."
    else:
        guidance = "All prerequisites complete. Proceed with intent-specific flow."
    
    return {
        "all_complete": result["all_complete"],
        "missing": result["missing"],
        "next_action": next_action,
        "guidance": guidance,
        "prerequisites": result["prerequisites"]
    }


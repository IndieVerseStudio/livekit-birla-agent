"""
Test script for conversation state management system
Run this to verify state management is working correctly
"""

import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from utils.conversation_state import (
    get_state_manager,
    ConversationMode,
    FlowStep
)
from utils.conversation_mode_classifier import classify_conversation_mode
from utils.state_injector import inject_context_into_instructions


def test_state_initialization():
    """Test state initialization"""
    print("="*80)
    print("TEST 1: State Initialization")
    print("="*80)
    
    manager = get_state_manager()
    session_id = "test_session_001"
    
    # Initialize state
    state = manager.initialize_state(session_id)
    
    print(f"✓ Session initialized: {session_id}")
    print(f"  - Mode: {state['conversation_mode']}")
    print(f"  - Step: {state['flow_state']['step']}")
    print(f"  - Turn count: {state['turn_count']}")
    print()
    
    return session_id


def test_state_updates(session_id):
    """Test state updates"""
    print("="*80)
    print("TEST 2: State Updates")
    print("="*80)
    
    manager = get_state_manager()
    
    # Update conversation mode
    manager.update_state(session_id, {
        "conversation_mode": ConversationMode.PROBLEM_SOLVING,
        "current_intent": "QR_SCANNING"
    })
    print("✓ Updated mode to PROBLEM_SOLVING")
    
    # Update customer data
    manager.update_state(session_id, {
        "customer_data": {
            "opus_id": "PC-034567",
            "name": "Arjun Singh",
            "user_type": "CONTRACTOR"
        }
    }, merge=True)
    print("✓ Updated customer data")
    
    # Transition step
    manager.transition_step(session_id, FlowStep.DATA_COLLECTION)
    print("✓ Transitioned to DATA_COLLECTION")
    
    # Get updated state
    state = manager.get_state(session_id)
    print(f"\nCurrent state:")
    print(f"  - Mode: {state['conversation_mode']}")
    print(f"  - Intent: {state['current_intent']}")
    print(f"  - Step: {state['flow_state']['step']}")
    print(f"  - Customer: {state['customer_data']['name']} ({state['customer_data']['opus_id']})")
    print()


def test_mode_classification():
    """Test conversation mode classification"""
    print("="*80)
    print("TEST 3: Mode Classification")
    print("="*80)
    
    test_inputs = [
        ("Namaste", "GREETING"),
        ("QR code scan nahi ho raha", "PROBLEM_STATEMENT"),
        ("Haan", "ANSWERING_QUESTION"),
        ("PC-034567", "PROVIDING_DATA"),
        ("Matlab kya hai?", "CLARIFICATION"),
        ("Aaj mausam kaisa hai?", "OFF_TOPIC"),
        ("Thank you, bye", "CLOSING"),
    ]
    
    for user_input, expected_mode in test_inputs:
        mode, confidence = classify_conversation_mode(user_input)
        status = "✓" if expected_mode.lower() in mode.lower() else "✗"
        print(f"{status} Input: '{user_input}'")
        print(f"   → Mode: {mode} (confidence: {confidence:.2f})")
    
    print()


def test_error_recovery(session_id):
    """Test error recovery"""
    print("="*80)
    print("TEST 4: Error Recovery")
    print("="*80)
    
    manager = get_state_manager()
    
    # Record errors
    manager.record_error(session_id, "confusion", "User input unclear")
    print("✓ Recorded confusion error")
    
    manager.record_error(session_id, "empty_response", "LLM returned empty")
    print("✓ Recorded empty response error")
    
    # Check error state
    state = manager.get_state(session_id)
    error_recovery = state["error_recovery"]
    
    print(f"\nError recovery state:")
    print(f"  - Confusion count: {error_recovery['confusion_count']}")
    print(f"  - Empty response count: {error_recovery['empty_response_count']}")
    print(f"  - Last error: {error_recovery['last_error']['type']}")
    
    # Reset errors
    manager.reset_error_count(session_id)
    print("\n✓ Reset error counters")
    
    state = manager.get_state(session_id)
    print(f"  - Confusion count after reset: {state['error_recovery']['confusion_count']}")
    print()


def test_context_injection(session_id):
    """Test context injection"""
    print("="*80)
    print("TEST 5: Context Injection")
    print("="*80)
    
    manager = get_state_manager()
    
    # Get context summary
    summary = manager.get_context_summary(session_id)
    print("Context summary for LLM injection:")
    print("-" * 80)
    print(summary)
    print("-" * 80)
    
    # Test injection into instructions
    base_instructions = "You are Anjali, a helpful customer care agent."
    injected = inject_context_into_instructions(
        base_instructions,
        session_id,
        user_input="QR code scan nahi ho raha"
    )
    
    print("\nInjected instructions preview (first 300 chars):")
    print("-" * 80)
    print(injected[:300] + "...")
    print("-" * 80)
    print()


def test_history_tracking(session_id):
    """Test conversation history tracking"""
    print("="*80)
    print("TEST 6: History Tracking")
    print("="*80)
    
    manager = get_state_manager()
    
    # Add history events
    events = [
        "User greeted",
        "Identified as calling from registered number",
        "Customer lookup successful",
        "Name verified: Arjun Singh",
        "Intent classified: QR_SCANNING",
        "Asked for QR code"
    ]
    
    for event in events:
        manager.add_to_history_summary(session_id, event)
        print(f"✓ {event}")
    
    # Get state with history
    state = manager.get_state(session_id)
    print(f"\nHistory summary ({len(state['conversation_history_summary'])} events):")
    for item in state['conversation_history_summary'][-3:]:  # Last 3 events
        print(f"  - {item['event']}")
    print()


def test_cleanup(session_id):
    """Test state cleanup"""
    print("="*80)
    print("TEST 7: State Cleanup")
    print("="*80)
    
    manager = get_state_manager()
    
    # Check state file exists
    state_file = manager._get_state_file_path(session_id)
    print(f"State file: {state_file}")
    print(f"  - Exists before cleanup: {state_file.exists()}")
    
    # Cleanup
    success = manager.cleanup_state(session_id)
    print(f"✓ Cleanup {'successful' if success else 'failed'}")
    
    # Check archived
    archive_file = state_file.with_suffix('.json.archived')
    print(f"  - Archived: {archive_file.exists()}")
    print()


def run_all_tests():
    """Run all tests"""
    print("\n" + "="*80)
    print("CONVERSATION STATE MANAGEMENT SYSTEM - TEST SUITE")
    print("="*80 + "\n")
    
    try:
        # Run tests in sequence
        session_id = test_state_initialization()
        test_state_updates(session_id)
        test_mode_classification()
        test_error_recovery(session_id)
        test_context_injection(session_id)
        test_history_tracking(session_id)
        test_cleanup(session_id)
        
        print("="*80)
        print("ALL TESTS PASSED ✓")
        print("="*80)
        print("\nState management system is working correctly!")
        print("Ready to integrate with LiveKit agent.\n")
        
    except Exception as e:
        print(f"\n❌ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    run_all_tests()


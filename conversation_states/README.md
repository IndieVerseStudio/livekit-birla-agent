# Conversation States Directory

This directory stores conversation state files for the LiveKit agent.

## Structure

```
conversation_states/
├── state_<room_name>.json        # Active conversation state
└── state_<room_name>.json.archived  # Archived after conversation ends
```

## State File Example

```json
{
  "session_id": "room_abc123",
  "conversation_mode": "PROBLEM_SOLVING",
  "current_intent": "QR_SCANNING",
  "flow_state": {
    "step": "CODE_COLLECTION",
    "completed_steps": ["GREETING", "IDENTITY_VERIFICATION"]
  },
  "customer_data": {
    "opus_id": "PC-034567",
    "name": "Arjun Singh",
    "user_type": "CONTRACTOR"
  },
  "turn_count": 5
}
```

## Lifecycle

1. **Created:** When conversation starts (`init_conversation_state()`)
2. **Updated:** After each agent/user turn (`update_state()`)
3. **Archived:** When conversation ends (`cleanup_conversation_state()`)

## Debugging

To view active conversation state:
```bash
cat conversation_states/state_<room_name>.json | python -m json.tool
```

To view conversation history:
```bash
ls -lt conversation_states/*.archived
```

## Cleanup

Archived files can be safely deleted after debugging is complete:
```bash
rm conversation_states/*.archived
```

## Production

For production deployments with multiple instances, consider:
- Migrating to Redis for shared state
- Implementing state synchronization
- Adding state backup/recovery

For now, file-based storage works great for single-instance deployments.


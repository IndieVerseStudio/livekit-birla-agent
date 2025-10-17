import logging

from dotenv import load_dotenv
from livekit.agents import (
    Agent,
    AgentSession,
    JobContext,
    JobProcess,
    MetricsCollectedEvent,
    RoomInputOptions,
    WorkerOptions,
    cli,
    metrics,
    inference,
)
from livekit.plugins import (deepgram, silero, sarvam, google, cartesia)

from constants.root_instruction_v4 import root_instruction  # Using V4 ultra-lean (identity as separate flow)
from tools.hardcoded_context import hardcoded_context_tool, set_caller_context_tool
from tools.conversation_state_tools import (
    get_conversation_state_tool,
    update_conversation_mode_tool,
    transition_flow_step_tool,
    update_customer_data_tool,
    record_agent_action_tool,
    handle_confusion_tool,
    reset_error_recovery_tool
)
from tools.intent_switching_tool import (
    detect_intent_switch_tool,
    confirm_intent_switch_tool,
    offer_additional_help_tool
)
from utils.prerequisite_checker import check_prerequisites_tool
from utils.conversation_state import init_conversation_state, cleanup_conversation_state, get_context_summary
from utils.state_injector import inject_context_into_instructions
from tools.customer_lookup import customer_lookup_tool, customer_lookup_by_opus_id_tool
from tools.phone_verification import verify_phone_number
from tools.kyc_status_checker import kyc_status_checker_tool
from tools.complaint_manager import auto_create_complaint_tool, create_complaint_tool, create_enquiry_tool, create_record_from_code_history, create_record_from_account_block, ensure_record_creation_tool, check_existing_complaints_tool
from tools.intent_classifier_tool import classify_customer_intent_tool
from tools.instruction_loader import load_instructions_for_intent, get_available_instruction_flows
from tools.code_history_tool import code_history_tool
from tools.check_valid_code_tool import check_valid_code_tool
from tools.check_code_length_tool import check_code_length_tool
from tools.cash_transfer_tool import cash_transfer_history_tool
from tools.account_block_status import account_block_status_tool
from tools.tds_enquiry_tool import tds_enquiry_tool

logger = logging.getLogger("agent")

load_dotenv(".env.local")

class Assistant(Agent):
    def __init__(self, session_id: str = "default") -> None:
        # Store session ID for state management
        self.session_id = session_id
        
        # Inject conversation context into instructions
        contextualized_instructions = inject_context_into_instructions(
            root_instruction,
            session_id
        )
        
        super().__init__(
            instructions=contextualized_instructions,
            tools=[
                # Prerequisites & State management
                check_prerequisites_tool,
                get_conversation_state_tool,
                update_conversation_mode_tool,
                transition_flow_step_tool,
                update_customer_data_tool,
                record_agent_action_tool,
                handle_confusion_tool,
                reset_error_recovery_tool,
                # Intent switching (NEW V3)
                detect_intent_switch_tool,
                confirm_intent_switch_tool,
                offer_additional_help_tool,
                # Identity & customer tools
                hardcoded_context_tool,
                set_caller_context_tool,
                customer_lookup_tool,
                customer_lookup_by_opus_id_tool,
                verify_phone_number,
                kyc_status_checker_tool,
                check_existing_complaints_tool,
                auto_create_complaint_tool,
                create_complaint_tool,
                create_enquiry_tool,
                create_record_from_code_history,
                create_record_from_account_block,
                ensure_record_creation_tool,
                classify_customer_intent_tool,
                load_instructions_for_intent,
                get_available_instruction_flows,
                code_history_tool,
                check_valid_code_tool,
                check_code_length_tool,
                cash_transfer_history_tool,
                account_block_status_tool,
                tds_enquiry_tool
            ]
        )

def prewarm(proc: JobProcess):
    proc.userdata["vad"] = silero.VAD.load()


async def entrypoint(ctx: JobContext):
    ctx.log_context_fields = {
        "room": ctx.room.name,
    }
    
    # Initialize conversation state for this session
    session_id = ctx.room.name
    init_conversation_state(session_id)
    logger.info(f"Initialized conversation state for session: {session_id}")

    # Set up a voice AI pipeline using OpenAI, Cartesia, Deepgram, and the LiveKit turn detector

    # TTS Configuration - Switch between Gemini and Cartesia by commenting/uncommenting one line
    # GEMINI TTS (currently active):
    # tts_provider = google.beta.GeminiTTS(
    #     model="gemini-2.5-flash-preview-tts",
    #     voice_name="callirrhoe",
    #     instructions="Speak in a friendly and engaging tone. Use a warm, professional voice suitable for customer service in Hindi.",
    # )

    # CARTESIA TTS (uncomment this line and comment the above to switch):
    # tts_provider = cartesia.TTS(
    #     model="sonic-2-2025-06-11",
    #     voice="f8f5f1b2-f02d-4d8e-a40d-fd850a487b3d",
    #     language="hi",
    #     speed=-0.5
    # )

    # Sarvam TTS (uncomment this line and comment the above to switch):
    tts_provider = google.TTS(gender="female", voice_name="hi-IN-Chirp3-HD-Achernar", language="hi-IN", use_streaming=True)

    session = AgentSession(
        llm = google.LLM(
            model="gemini-2.5-flash",
            max_output_tokens=800,
            temperature=0.5,
        ),
        # stt=google.STT(model="telephony", spoken_punctuation=False, languages=["en-IN"], use_streaming=True),
        stt=deepgram.STT(
            model="nova-2", 
            language="hi",
            interim_results=True,  # Get partial results faster
        ),
        tts=tts_provider,
        vad=silero.VAD.load(),
        allow_interruptions=True,
        discard_audio_if_uninterruptible=False,
        max_tool_steps=15,  # Increased from default 3 to handle complex flows (identity+KYC+tools+records)
        
        # AGGRESSIVE EOU DETECTION (Vapi-style - responds in <0.5s after speech ends)
        min_interruption_duration=0.1,     # Reduced from 0.1s - faster interruption detection
        min_interruption_words=0,
        min_endpointing_delay=0.1,         # Reduced from 0.1s - start processing much faster!
        max_endpointing_delay=0.3,          # Reduced from 0.5s - confirm speech ended faster
        min_consecutive_speech_delay=0.0,
        
        resume_false_interruption=False,
        preemptive_generation=True,         # Already enabled - good!
        user_away_timeout=15.0,
        false_interruption_timeout=1.5,     # Reduced from 2.0s - faster false interruption recovery
        
        # STREAMING OPTIMIZATION - Sentence-by-sentence to TTS
        # NOTE: LiveKit AgentSession automatically streams LLM output sentence-by-sentence to TTS
        # This means TTS starts as soon as the first complete sentence is generated
        # No additional configuration needed - it's built into the pipeline!
    )

    usage_collector = metrics.UsageCollector()

    @session.on("metrics_collected")
    def _on_metrics_collected(ev: MetricsCollectedEvent):
        metrics.log_metrics(ev.metrics)
        usage_collector.collect(ev.metrics)

    async def log_usage():
        summary = usage_collector.get_summary()
        logger.info(f"Usage: {summary}")
    
    async def cleanup_state():
        # Cleanup conversation state when session ends
        cleanup_conversation_state(session_id)
        logger.info(f"Cleaned up conversation state for session: {session_id}")

    ctx.add_shutdown_callback(log_usage)
    ctx.add_shutdown_callback(cleanup_state)

    await session.start(
        agent=Assistant(session_id=session_id),
        room=ctx.room,
        room_input_options=RoomInputOptions(
            # LiveKit Cloud enhanced noise cancellation
            # - If self-hosting, omit this parameter
            # - For telephony applications, use `BVCTelephony` for best results
            # noise_cancellation=noise_cancellation.BVC(),
        ),
    )

    await session.generate_reply(
        instructions="Greet the user and offer your assistance."
    )

    await ctx.connect()


if __name__ == "__main__":
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint, prewarm_fnc=prewarm))

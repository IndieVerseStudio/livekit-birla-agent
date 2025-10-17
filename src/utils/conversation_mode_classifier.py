"""
Conversation Mode Classifier
Lightweight classifier to determine conversation mode before intent classification.
Helps handle off-topic conversations, clarifications, and natural dialogue flow.
"""

import re
from typing import Tuple
from utils.conversation_state import ConversationMode


class ConversationModeClassifier:
    """
    Classifies conversation mode to route agent behavior appropriately.
    Runs before intent classification to catch non-problem-solving interactions.
    """
    
    def __init__(self):
        # Greeting patterns
        self.greeting_patterns = [
            r'\b(hello|hi|hey|namaste|namaskar)\b',
            r'\b(good morning|good afternoon|good evening)\b',
            r'नमस्ते|नमस्कार|प्रणाम',
            r'हेलो|हाय|हाई',
        ]
        
        # Closing patterns
        self.closing_patterns = [
            r'\b(thank|thanks|thankyou|thank you|dhanyavad|shukriya)\b',
            r'\b(bye|goodbye|ok bye|okay bye|thik hai)\b',
            r'\b(that\'s all|bas|enough|done|hogaya|ho gaya)\b',
            r'धन्यवाद|शुक्रिया|बहुत धन्यवाद',
            r'बाय|बाई|ठीक है|हो गया|बस',
            r'और नहीं|aur nahi|nahi chahiye',
        ]
        
        # Clarification patterns (user asking for help/explanation)
        self.clarification_patterns = [
            r'\b(what|kya|kaise|how|why|kyon|samajh nahi)\b.*\?',
            r'\b(explain|batao|bataiye|samjhao|samjhaiye)\b',
            r'\b(matlab|means|meaning|arth)\b',
            r'क्या|कैसे|कैसा|क्यों|क्यूं',
            r'समझ नहीं|समझ में नहीं',
            r'मतलब|अर्थ|बताइए|बताओ|समझाइए',
        ]
        
        # Answering question patterns (short responses to agent's questions)
        self.answering_patterns = [
            r'^\s*(yes|no|haan|nahi|ha|na|ji|nhi|bilkul)\s*$',
            r'^\s*(हां|हाँ|नहीं|नहि|जी|बिल्कुल|ठीक है)\s*$',
            r'^\s*(ok|okay|thik|theek|achha|acha)\s*$',
            r'^\s*\d+\s*$',  # Just numbers (answering with data)
            r'^[A-Z]{2,3}[-\s]?\d+$',  # Opus ID format
        ]
        
        # Data providing patterns (giving opus id, phone, code, etc.)
        self.data_providing_patterns = [
            r'(opus|id|pc).{0,5}\d{5,6}',
            r'\b9\d{9}\b|^[6-9]\d{9}$',  # Phone numbers
            r'\b[A-Z]{3,4}[0-9A-Z]{8,13}\b',  # QR codes
            r'(mera|mere|my).{0,10}(number|naam|name)',
            r'मेरा|मेरे.*?(नंबर|नाम|आईडी)',
        ]
        
        # Off-topic patterns (random questions)
        self.off_topic_patterns = [
            r'\b(weather|mausam|rain|barish|temperature)\b',
            r'\b(cricket|match|movie|film|song|gana)\b',
            r'\b(market|bazaar|shop|dukaan|price|kimat)\b',
            r'\b(news|khabar|politics|rajneeti)\b',
            r'मौसम|बारिश|तापमान',
            r'क्रिकेट|मूवी|फिल्म|गाना',
            r'बाजार|दुकान|कीमत',
        ]
        
        # Problem statement patterns (describing an issue)
        self.problem_patterns = [
            r'\b(problem|issue|nahi ho raha|not working|error|fail)\b',
            r'\b(stuck|block|pending|reject|invalid)\b',
            r'\b(scan|code|qr|kyc|point|redeem|cash|account)\b',
            r'समस्या|प्रॉब्लम|दिक्कत|परेशानी',
            r'नहीं हो रहा|नहि हो रहा|काम नहीं',
            r'स्कैन|कोड|पॉइंट|रिडीम|अकाउंट',
        ]
    
    def classify_mode(self, user_input: str, current_mode: str = None, last_agent_action: str = None) -> Tuple[str, float]:
        """
        Classify conversation mode based on user input and context
        
        Args:
            user_input: User's message
            current_mode: Current conversation mode (for context)
            last_agent_action: Last action taken by agent (helps determine if answering)
            
        Returns:
            Tuple of (mode, confidence)
        """
        if not user_input or not user_input.strip():
            return ConversationMode.GREETING, 0.5
        
        input_lower = user_input.lower().strip()
        
        # Check patterns in priority order
        
        # 1. Closing (highest priority - respect user's goodbye)
        if self._matches_patterns(input_lower, self.closing_patterns):
            return ConversationMode.CLOSING, 0.9
        
        # 2. Greeting (at start or after closing)
        if current_mode in [None, ConversationMode.GREETING, ConversationMode.CLOSING]:
            if self._matches_patterns(input_lower, self.greeting_patterns):
                return ConversationMode.GREETING, 0.85
        
        # 3. Answering question (if agent just asked something)
        if last_agent_action and "ASKED" in last_agent_action:
            if self._matches_patterns(input_lower, self.answering_patterns):
                return ConversationMode.ANSWERING_QUESTION, 0.9
        
        # 4. Data providing (opus id, phone, code)
        if self._matches_patterns(input_lower, self.data_providing_patterns):
            return ConversationMode.PROVIDING_DATA, 0.85
        
        # 5. Clarification request
        if self._matches_patterns(input_lower, self.clarification_patterns):
            return ConversationMode.CLARIFICATION, 0.8
        
        # 6. Off-topic
        if self._matches_patterns(input_lower, self.off_topic_patterns):
            # Lower confidence - might be related to problem somehow
            return ConversationMode.OFF_TOPIC, 0.6
        
        # 7. Problem statement
        if self._matches_patterns(input_lower, self.problem_patterns):
            # If already in problem solving, stay there
            if current_mode == ConversationMode.PROBLEM_SOLVING:
                return ConversationMode.PROBLEM_SOLVING, 0.85
            else:
                return ConversationMode.PROBLEM_STATEMENT, 0.8
        
        # 8. Default based on current mode
        if current_mode == ConversationMode.PROBLEM_SOLVING:
            # Already solving, likely continuing
            return ConversationMode.PROBLEM_SOLVING, 0.6
        elif current_mode == ConversationMode.GREETING:
            # After greeting, likely stating problem
            return ConversationMode.PROBLEM_STATEMENT, 0.6
        
        # 9. Fallback
        return ConversationMode.PROBLEM_STATEMENT, 0.5
    
    def _matches_patterns(self, text: str, patterns: list) -> bool:
        """Check if text matches any pattern in list"""
        for pattern in patterns:
            if re.search(pattern, text, re.IGNORECASE | re.UNICODE):
                return True
        return False
    
    def should_classify_intent(self, mode: str) -> bool:
        """
        Determine if intent classification should be triggered
        
        Args:
            mode: Current conversation mode
            
        Returns:
            True if intent classification needed, False otherwise
        """
        # Only classify intent for problem-related modes
        return mode in [
            ConversationMode.PROBLEM_STATEMENT,
            ConversationMode.PROBLEM_SOLVING,
        ]
    
    def get_mode_guidance(self, mode: str) -> str:
        """
        Get behavioral guidance for agent based on mode
        
        Args:
            mode: Conversation mode
            
        Returns:
            Guidance text for agent
        """
        guidance = {
            ConversationMode.GREETING: (
                "User is greeting or making small talk. Respond warmly and naturally, "
                "then gently ask how you can help them today."
            ),
            ConversationMode.PROBLEM_STATEMENT: (
                "User is describing their problem. Listen carefully, acknowledge empathetically, "
                "and classify their intent to provide appropriate help."
            ),
            ConversationMode.PROBLEM_SOLVING: (
                "You're actively solving the user's problem. Follow the flow for their intent, "
                "collect necessary information, and provide solutions."
            ),
            ConversationMode.ANSWERING_QUESTION: (
                "User is answering your question. Process their response, confirm if needed, "
                "and proceed to the next step in the flow."
            ),
            ConversationMode.PROVIDING_DATA: (
                "User is providing data (opus id, phone, code). Confirm what you received, "
                "validate if needed, and proceed with lookup/verification."
            ),
            ConversationMode.CLARIFICATION: (
                "User needs help understanding something. Explain clearly in simple Hindi/English, "
                "then offer to continue where you left off."
            ),
            ConversationMode.OFF_TOPIC: (
                "User asked something unrelated. Acknowledge briefly but politely redirect to "
                "the customer service purpose. Stay helpful but focused."
            ),
            ConversationMode.CLOSING: (
                "User is saying goodbye or thanks. Express appreciation warmly, "
                "ask if anything else needed (once only), then close gracefully."
            ),
        }
        
        return guidance.get(mode, "Continue the conversation naturally.")


# Global instance
_mode_classifier: ConversationModeClassifier = None


def get_mode_classifier() -> ConversationModeClassifier:
    """Get or create global mode classifier instance"""
    global _mode_classifier
    if _mode_classifier is None:
        _mode_classifier = ConversationModeClassifier()
    return _mode_classifier


def classify_conversation_mode(user_input: str, current_mode: str = None, last_agent_action: str = None) -> Tuple[str, float]:
    """Classify conversation mode"""
    return get_mode_classifier().classify_mode(user_input, current_mode, last_agent_action)


def should_classify_intent(mode: str) -> bool:
    """Check if intent classification should run for this mode"""
    return get_mode_classifier().should_classify_intent(mode)


def get_mode_guidance(mode: str) -> str:
    """Get behavioral guidance for a mode"""
    return get_mode_classifier().get_mode_guidance(mode)


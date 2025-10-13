from constants.instruction_mapping import Instruction

intent_patterns = {
    Instruction.KYC_APPROVAL.NAME: [
        # English patterns
        r'\b(?:kyc|approval|approve|verification|verify|pending|account.*approv|30.*day|contractor.*approv)\b',
        # Hindi/Hinglish patterns
        r'\b(?:approval.*nahi|account.*approve.*nahi|kyc.*pending|verification.*pending)\b',
        # Common phrases
        r'\b(?:id.*verify.*nahi|account.*active.*nahi|contractor.*ban.*nahi)\b',
        r'\b(?:kyc.*problem|kyc.*issue|kyc.*pending)\b',
        # Devanagari (Hindi) patterns
        r'(?:के\s*वाई\s*सी|केवाईसी)',
        r'(?:वेरिफिकेशन|सत्यापन).*?(?:नहीं|नहि|पेंडिंग|लंबित)',
        r'(?:अप्रूव|स्वीकृत|स्वीकृति).*?(?:नहीं|नहि|पेंडिंग|लंबित)',
        r'(?:खाता|अकाउंट|एकाउंट).*?(?:अप्रूव|स्वीकृत).*?(?:नहीं|नहि)',
        r'(?:के\s*वाई\s*सी|केवाईसी).*?(?:नहीं|नहि).*(?:हुआ|approve)'
    ],
    Instruction.POINT_REDEMPTION.NAME: [
        # English patterns
        r'\b(?:point|redeem|cash|redemption|5000.*point|500.*point|paise.*nahi)\b',
        # Hindi/Hinglish patterns
        r'\b(?:point.*redeem.*nahi|cash.*nahi.*mil|paise.*withdraw.*nahi|redeem.*kar.*nahi)\b',
        # Common phrases
        r'\b(?:point.*problem|cash.*issue|withdrawal.*issue)\b',
        # Devanagari (Hindi) patterns
        r'(?:पॉइंट|पॉइंट्स|अंक).*?(?:रिडीम|रिडीम\s*कर|निकाल).*?(?:नहीं|नहि|नहीं हो)',
        r'(?:कैश|नकद).*?(?:नहीं|नहि).*?(?:मिल|निकाल)',
        r'पॉइंट.*समस्या',
        r'रिडीम.*न(?:हीं|हि).*हो',
        r'पैसे.*न(?:हीं|हि).*मिल'
    ],
    Instruction.QR_SCANNING.NAME: [
        # English patterns
        r'\b(?:qr.*code|scan|barcode|already.*scan|invalid.*code|code.*scan.*nahi)\b',
        # Hindi/Hinglish patterns
        r'\b(?:qr.*scan.*nahi|code.*work.*nahi|already.*scan|scan.*problem)\b',
        r'\b(?:code.*chal.*nahi|code.*kaam.*nahi|scan.*nahi.*ho)\b',
        # Common phrases
        r'\b(?:code.*invalid|barcode.*issue|scanning.*error)\b',
        # Devanagari (Hindi) patterns
        r'(?:क्यू\s*आर|क्यूआर|क्यू आर).*स्कैन',
        r'कोड.*स्कैन',
        r'बारकोड',
        r'स्कैन\s*नहीं',
        r'(?:अमान्य|इनवैलिड)\s*कोड',
        r'पहले\s*से\s*स्कैन',
        r'स्कैनिंग\s*समस्या',
        r'कोड.*(?:चल|काम).*?(?:नहीं|नहि)',
        r'(?:एरर|त्रुटि|फेल).*?(?:स्कैन|कोड)',
        r'(?:स्कैन|कोड).*?(?:एरर|त्रुटि|फेल)',
        r'(?:स्कैन|कोड).*?(?:नहीं|नहि).*?हो\s*रहा'
    ],
    Instruction.ACCOUNT_BLOCKED.NAME: [
        # English patterns
        r'\b(?:account.*block|login.*nahi|access.*nahi|blocked|app.*open.*nahi)\b',
        # Hindi/Hinglish patterns
        r'\b(?:account.*band|login.*problem|app.*nahi.*khul|access.*deny)\b',
        # Common phrases
        r'\b(?:account.*suspend|id.*block|login.*error)\b',
        # Devanagari (Hindi) patterns
        r'(?:अकाउंट|एकाउंट|खाता).*?(?:ब्लॉक|बंद)',
        r'लॉगिन.*?(?:नहीं|नहि).*?(?:हो रहा|हो रही)',
        r'ऐप.*?(?:नहीं|नहि).*?(?:खुल|ओपन)',
        r'लॉगिन.*समस्या',
        r'(?:अकाउंट|एकाउंट|खाता).*?(?:लॉक|अवरुद्ध)'
    ],
    Instruction.TDS_ENQUIRY.NAME: [
        # English patterns
        r'\b(?:tds|tax.*deduct|less.*amount|deduction|tax.*cut|amount.*less)\b',
        r'\b(?:full.*amount.*not|complete.*amount.*not|partial.*amount|incomplete.*amount)\b',
        # Hindi/Hinglish patterns - mixed script
        r'\b(?:tds.*problem|tax.*kat|amount.*kam|paise.*kam|deduction.*issue)\b',
        r'\b(?:pure.*paise.*nahi|poore.*paise.*nahi|full.*paise.*nahi|complete.*paise.*nahi)\b',
        r'(?:paise|paisa).*?(?:cut|kat)',
        r'(?:account|अकाउंट).*?(?:paise|paisa|पैसे).*?(?:cut|kat|कट)',
        # Common phrases
        r'\b(?:why.*less.*money|less.*received|tax.*deducted|amount.*deducted)\b',
        r'\b(?:full.*amount.*not|complete.*amount.*not|partial.*amount|incomplete.*amount)\b',
        r'\b(?:pure.*paise.*nahi|poore.*paise.*nahi|full.*paise.*nahi|complete.*paise.*nahi)\b',
        # Paise cut kr aaye hain.
        r'\b(?:paise.*cut.*kr.*aaye.*hain|paise.*kat.*kr.*aaye.*hain)\b',
        # Paise cut kr aaye hain.
        r'\b(?:paise.*cut.*kr.*aaye.*hain|paise.*kat.*kr.*aaye.*hain)\b',
        # Devanagari (Hindi) patterns
        r'(?:टी\s*डी\s*एस|टीडीएस)',
        r'(?:टैक्स|कर).*?(?:कट|कटा|कटे)',
        r'(?:पैसे|रुपए|रुपये).*?(?:कम|कमी)',
        r'(?:राशि|अमाउंट).*?(?:कम|कमी)',
        r'(?:पूरे|पुरे).*?(?:पैसे|रुपए|रुपये).*?(?:नहीं|नहि)',
        r'(?:पैसे|रुपए|रुपये).*?(?:नहीं|नहि).*?(?:आ|मिल)',
        r'(?:पैसे|रुपए|रुपये).*?(?:cut|कट)',
        r'account.*?(?:पूरे|पुरे).*?(?:पैसे|रुपए)',
        r'(?:कटौती|डिडक्शन)',
        r'(?:क्यों|क्यूं).*?(?:कम|कमी).*?(?:पैसे|रुपए)',
        r'(?:कम|कमी).*?(?:पैसे|रुपए|राशि).*?(?:मिल|मिले)',
        r'(?:टैक्स|कर).*?(?:समस्या|प्रॉब्लम)',
        r'(?:पैन|आधार).*?(?:अपडेट|अपडेटेड).*?(?:नहीं|नहि)'
    ]
}


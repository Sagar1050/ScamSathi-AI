
import re
from services.multilingual_rules import MULTILINGUAL_RULES

# ========================================
# MANIPULATION DETECTION RULES
# ========================================

MANIPULATION_RULES = {

    "Urgency": {
        "weight": 20,
        "patterns": [
            r"\bimmediately\b",
            r"\burgent\b",
            r"\bact now\b",
            r"\bright now\b",
            r"\blast chance\b",
            r"\bwithin \d+ minutes?\b"
        ],
        "description": (
            "The message creates pressure to act "
            "without sufficient time to verify."
        )
    },

    "Fear and Threats": {
        "weight": 25,
        "patterns": [
            r"\b(?:you|your family)\s+(?:will|may|could|might|can)\s+be\s+arrested\b",
            r"\b(?:we|the police)\s+will\s+arrest\s+you\b",
            r"\barrest\s+warrant\b",
            r"\blegal action\b",
            r"\bjail\b",
            r"\baccount (?:will be )?blocked\b",
            r"\bcriminal case\b",
            r"\bdigital arrest\b",
            r"\billegal activities\b"
        ],
        "description": (
            "The message may use fear or threats "
            "to influence your decision."
        )
    },

    "Authority Impersonation Indicators": {
        "weight": 20,
        "patterns": [
            r"\bpolice officer\b",
            r"\bcbi officer\b",
            r"\bcustoms officer\b",
            r"\brbi officer\b",
            r"\bgovernment official\b",
            r"\bbank manager\b",
            r"\bcybercrime officer\b"
        ],
        "description": (
            "The sender claims or references an "
            "authority whose identity should be verified."
        )
    },

    "Secrecy": {
        "weight": 20,
        "patterns": [
            r"\bdo not tell\b",
            r"\bdon't tell\b",
            r"\bkeep this secret\b",
            r"\bconfidential investigation\b",
            r"\bdo not inform\b",
            r"\bdon't inform\b"
        ],
        "description": (
            "The message may discourage you from "
            "seeking help from other people."
        )
    },

   "Financial Demand": {
    "weight": 25,
    "patterns": [
        r"\btransfer money\b",
        r"\btransfer\s+(?:₹|rs\.?\s*|inr\s*)?[\d,]+",
        r"\bsend money\b",
        r"\bpay immediately\b",
        r"\bprocessing fee\b",
        r"\bsecurity deposit\b",
        r"\bverification fee\b",
        r"\btransfer funds\b",

        # Direct requests for specific amounts
        r"\bsend\s+(?:me\s+)?(?:₹|rs\.?\s*|inr\s*)?[\d,]+\s*(?:rupees|inr)\b",

        # Payment approval requests
        r"\bapprove\s+(?:the|a|our)\s+(?:payment\s+)?request\b",

        # Advance-fee indicators
        r"\bregistration deposit\b",
        r"\brefundable registration fee\b",
        r"\bupfront payment\b",
        r"\badvance fee\b"
    ],
    "description": (
        "The message contains a financial demand "
        "that requires independent verification."
    )
},
    "Sensitive Information Request": {
        "weight": 30,
        "patterns": [
            r"\bshare (?:your )?otp\b",
            r"\bsend (?:your )?otp\b",
            r"\bprovide (?:your )?password\b",
            r"\bshare (?:your )?pin\b",
            r"\bshare (?:your )?cvv\b",
            r"\bsend (?:your )?bank details\b"
        ],
        "description": (
            "The message requests sensitive information "
            "that should not be shared."
        )
    },

    "Suspicious Rewards": {
        "weight": 15,
        "patterns": [
            r"\blottery winner\b",
            r"\bclaim your prize\b",
            r"\byou have won\b",
            r"\bguaranteed returns\b",
            r"\bdouble your money\b"
        ],
        "description": (
            "The message may use attractive rewards "
            "to influence your decision."
        )
    }

}


# ========================================
# MAIN DETECTION FUNCTION
# ========================================
# ========================================
# CONTEXT-AWARE EVIDENCE FILTER
# ========================================

def is_protective_context(
    conversation,
    match,
    category
):

    if category != "Sensitive Information Request":
        return False

    prefix = conversation[
        max(0, match.start() - 100):match.start()
    ]

    protective_pattern = (
        r"\b(?:"
        r"never|"
        r"do\s+not|"
        r"don't|"
        r"should\s+not|"
        r"must\s+not|"
        r"should\s+never|"
        r"must\s+never|"
        r"avoid"
        r")\s+(?:ever\s+)?$"
    )

    return bool(
        re.search(
            protective_pattern,
            prefix,
            re.IGNORECASE
        )
    )
def analyse_conversation(conversation):

    detected_techniques = []
    total_score = 0

    # Check every manipulation category

    for name, rule in MANIPULATION_RULES.items():

        matched_phrases = []

        # Search for suspicious patterns

        for pattern in rule["patterns"]:

            matches = re.finditer(
                pattern,
                conversation,
                re.IGNORECASE
            )
            for match in matches:

                if is_protective_context(
                    conversation,
                    match,
                    name
                ):
                    continue

                matched_phrases.append(match.group())

        matched_phrases.extend(
            find_multilingual_evidence(conversation, name)
        )
                

        # If suspicious phrases are found

        if matched_phrases:

            unique_phrases = list(
                dict.fromkeys(matched_phrases)
            )

            detected_techniques.append({
                "name": name,
                "weight": rule["weight"],
                "evidence": unique_phrases,
                "description": rule["description"]
            })

            total_score += rule["weight"]

    # Limit score to 100

    risk_score = min(total_score, 100)

    # Classify risk level

    if risk_score >= 60:

        risk_level = "High"

        recommendation = (
            "Stop and do not transfer money or share "
            "sensitive information. Independently verify "
            "the sender and contact someone you trust."
        )

    elif risk_score >= 25:

        risk_level = "Medium"

        recommendation = (
            "This conversation contains suspicious "
            "indicators. Verify the sender independently "
            "before taking any action."
        )

    else:

        risk_level = "Low"

        recommendation = (
            "Few or no predefined warning signs were "
            "detected. This does not guarantee safety. "
            "Verify unexpected requests independently."
        )

    # Return structured analysis

    return {
        "risk_score": risk_score,
        "risk_level": risk_level,
        "techniques": detected_techniques,
        "recommendation": recommendation,
        "analysis_method": "Rule-Based Detection"
    }

# ========================================
# MULTILINGUAL EVIDENCE DETECTION
# ========================================

def find_multilingual_evidence(conversation, category):

    evidence = []

    language_groups = MULTILINGUAL_RULES.get(
        category, {}
    )

    for language, phrases in language_groups.items():

        for phrase in phrases:

            pattern = re.escape(phrase)

            matches = re.finditer(
                pattern,
                conversation,
                re.IGNORECASE
            )

            for match in matches:

                if is_protective_context(
                    conversation,
                    match,
                    category
                ):
                    continue

                evidence.append(match.group())

    return list(dict.fromkeys(evidence))

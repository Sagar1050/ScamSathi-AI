
from services.detection import analyse_conversation
from services.ai_service import analyse_with_ai
from services.translations import get_recommendation


# ========================================
# NORMALIZE MANIPULATION CATEGORY NAMES
# ========================================

CATEGORY_ALIASES = {
    "urgency and time pressure": "urgency",
    "fear and threats": "fear and threats",
    "authority impersonation": "authority impersonation indicators",
    "authority impersonation indicators": "authority impersonation indicators",
    "secrecy and isolation": "secrecy",
    "financial demands": "financial demand",
    "sensitive information requests": "sensitive information request",
    "suspicious rewards": "suspicious rewards"
}


def normalize_category(name):

    name = name.strip().casefold()

    return CATEGORY_ALIASES.get(name, name)


# ========================================
# MERGE DETECTED TECHNIQUES
# ========================================

def merge_techniques(rule_techniques, ai_techniques):

    merged = {}

    for source, techniques in [
        ("Python Rules", rule_techniques),
        ("Gemini AI", ai_techniques)
    ]:

        for technique in techniques:

            name = technique["name"]

            category = normalize_category(name)

            if category not in merged:

                merged[category] = {
                    "name": name,
                    "evidence": [],
                    "description": technique.get(
                        "description", ""
                    ),
                    "sources": []
                }

            current = merged[category]

            current["evidence"].extend(
                technique.get("evidence", [])
            )

            current["evidence"] = list(
                dict.fromkeys(current["evidence"])
            )

            if source not in current["sources"]:

                current["sources"].append(source)

            # Prefer contextual AI explanations

            if source == "Gemini AI":

                current["name"] = name

                current["description"] = technique.get(
                    "description",
                    current["description"]
                )

    return list(merged.values())


# ========================================
# HYBRID ANALYSIS FUNCTION
# ========================================


def analyse_hybrid(
    conversation,
    language="en",
    allow_ai=False
):

    # Step 1: Perform local Python analysis

    rule_result = analyse_conversation(conversation)

    rule_result["language"] = language

    rule_result["rule_score"] = rule_result["risk_score"]

    rule_result["ai_score"] = None

    rule_result["ai_used"] = False


    # Step 2: Generate multilingual safety recommendation

    rule_result["recommendation"] = get_recommendation(
        rule_result["risk_level"],
        language
    )

    rule_result["language_note"] = (
        "Local detection supports predefined English, "
        "Hindi, Kannada and code-mixed phrases. "
        "Technique descriptions may appear in English."
    )


    # Step 3: Privacy mode

    if allow_ai is not True:

        rule_result["analysis_method"] = (
            "Rule-Based Detection (AI not enabled)"
        )

        return rule_result


    # Step 4: Perform Gemini AI analysis

    ai_result = analyse_with_ai(
        conversation,
        language
    )


    # Step 5: Automatic fallback mode

    if ai_result is None:

        rule_result["analysis_method"] = (
            "Rule-Based Detection (AI Fallback)"
        )

        rule_result["ai_note"] = (
            "AI analysis is unavailable. "
            "Only local detection was performed."
        )

        return rule_result


    # Step 6: Combine risk scores

    rule_score = rule_result["risk_score"]

    ai_score = ai_result["risk_score"]

    final_score = max(
        rule_score,
        ai_score
    )


    # Step 7: Determine final risk level

    if final_score >= 60:

        risk_level = "High"

    elif final_score >= 25:

        risk_level = "Medium"

    else:

        risk_level = "Low"


    # Step 8: Merge detected manipulation techniques

    techniques = merge_techniques(
        rule_result["techniques"],
        ai_result["techniques"]
    )


    # Step 9: Generate consistent safety recommendation

    recommendation = get_recommendation(
        risk_level,
        language
    )


    # Step 10: Return final hybrid analysis

    return {

        "risk_score": final_score,

        "risk_level": risk_level,

        "techniques": techniques,

        "recommendation": recommendation,

        "analysis_method": (
            "Hybrid AI + Rule-Based Detection"
        ),

        "rule_score": rule_score,

        "ai_score": ai_score,

        "ai_used": True,

        "model": ai_result.get("model"),

        "language": language,

        "language_note": (
            "AI explanations use the requested language. "
            "Some local technique descriptions may "
            "appear in English."
        )
    }

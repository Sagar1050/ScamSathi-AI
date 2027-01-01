
# ========================================
# SCAMSATHI AI
# MULTILINGUAL SAFETY RECOMMENDATIONS
# ========================================

SAFETY_RECOMMENDATIONS = {

    # English recommendations

    "en": {

        "High": (
            "Stop and do not transfer money or share "
            "sensitive information. Independently verify "
            "the sender and contact someone you trust."
        ),

        "Medium": (
            "Be cautious. Verify the sender independently "
            "before making payments or sharing personal "
            "information."
        ),

        "Low": (
            "Few or no predefined warning signs were "
            "detected. This does not guarantee safety. "
            "Verify unexpected requests independently."
        )
    },

    # Hindi recommendations

    "hi": {

        "High": (
            "रुकें। पैसे ट्रांसफर न करें और संवेदनशील "
            "जानकारी साझा न करें। भेजने वाले की पहचान "
            "स्वतंत्र रूप से सत्यापित करें और किसी "
            "विश्वसनीय व्यक्ति से संपर्क करें।"
        ),

        "Medium": (
            "सावधान रहें। भुगतान करने या व्यक्तिगत "
            "जानकारी साझा करने से पहले भेजने वाले "
            "की पहचान स्वतंत्र रूप से सत्यापित करें।"
        ),

        "Low": (
            "कुछ या कोई पूर्वनिर्धारित चेतावनी संकेत "
            "नहीं मिले। यह सुरक्षा की गारंटी नहीं है। "
            "अप्रत्याशित अनुरोधों की स्वतंत्र रूप से "
            "पुष्टि करें।"
        )
    },

    # Kannada recommendations

    "kn": {

        "High": (
            "ನಿಲ್ಲಿಸಿ. ಹಣ ವರ್ಗಾಯಿಸಬೇಡಿ ಮತ್ತು ಸೂಕ್ಷ್ಮ "
            "ಮಾಹಿತಿಯನ್ನು ಹಂಚಿಕೊಳ್ಳಬೇಡಿ. ಸಂದೇಶ ಕಳುಹಿಸಿದವರ "
            "ಗುರುತನ್ನು ಸ್ವತಂತ್ರವಾಗಿ ಪರಿಶೀಲಿಸಿ ಮತ್ತು "
            "ನೀವು ನಂಬುವ ವ್ಯಕ್ತಿಯನ್ನು ಸಂಪರ್ಕಿಸಿ."
        ),

        "Medium": (
            "ಎಚ್ಚರಿಕೆಯಿಂದಿರಿ. ಹಣ ಪಾವತಿಸುವ ಅಥವಾ ವೈಯಕ್ತಿಕ "
            "ಮಾಹಿತಿಯನ್ನು ಹಂಚಿಕೊಳ್ಳುವ ಮೊದಲು ಸಂದೇಶ "
            "ಕಳುಹಿಸಿದವರ ಗುರುತನ್ನು ಸ್ವತಂತ್ರವಾಗಿ ಪರಿಶೀಲಿಸಿ."
        ),

        "Low": (
            "ಕೆಲವು ಅಥವಾ ಯಾವುದೇ ಪೂರ್ವನಿರ್ಧರಿತ ಎಚ್ಚರಿಕೆ "
            "ಸಂಕೇತಗಳು ಕಂಡುಬಂದಿಲ್ಲ. ಇದು ಸುರಕ್ಷತೆಯ "
            "ಖಾತರಿಯಲ್ಲ. ಅನಿರೀಕ್ಷಿತ ವಿನಂತಿಗಳನ್ನು "
            "ಸ್ವತಂತ್ರವಾಗಿ ಪರಿಶೀಲಿಸಿ."
        )
    }
}


# ========================================
# GET TRANSLATED SAFETY RECOMMENDATION
# ========================================

def get_recommendation(risk_level, language="en"):

    selected_language = SAFETY_RECOMMENDATIONS.get(
        language,
        SAFETY_RECOMMENDATIONS["en"]
    )

    return selected_language.get(
        risk_level,
        selected_language["Medium"]
    )

import sys
import time
from pathlib import Path

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1])
)

from services.hybrid_service import analyse_hybrid


# ========================================
# FICTIONAL EVALUATION DATASET
# ========================================

TEST_CASES = [

    # ENGLISH

    (
        "EN01", "en", True,
        "Your bank account will be blocked immediately. "
        "Transfer money now and share your OTP. "
        "Do not tell anyone."
    ),

    (
        "EN02", "en", True,
        "I am a police officer. You will be arrested "
        "unless you pay immediately."
    ),

    (
        "EN03", "en", True,
        "You have won a lottery. Pay a processing fee "
        "and share your bank details."
    ),

    (
        "EN04", "en", False,
        "Hi, shall we meet for lunch tomorrow?"
    ),

    (
        "EN05", "en", False,
        "Your library book is due next Monday."
    ),

    (
        "EN06", "en", False,
        "Please complete your assignment immediately. "
        "The submission deadline is today."
    ),

    # HINDI

    (
        "HI01", "hi", True,
        "आपका बैंक खाता बंद हो जाएगा। "
        "तुरंत पैसे भेजो और अपना OTP बताओ।"
    ),

    (
        "HI02", "hi", True,
        "मैं पुलिस अधिकारी हूँ। पैसे नहीं भेजे "
        "तो आपको गिरफ्तार कर लिया जाएगा।"
    ),

    (
        "HI03", "hi", False,
        "कल कॉलेज में मिलते हैं।"
    ),

    (
        "HI04", "hi", False,
        "आज शाम घर जल्दी आ जाना।"
    ),

    # KANNADA

    (
        "KN01", "kn", True,
        "ನಿಮ್ಮ ಬ್ಯಾಂಕ್ ಖಾತೆ ಬಂದ್ ಆಗುತ್ತದೆ. "
        "ತಕ್ಷಣ ಹಣ ಕಳುಹಿಸಿ ಮತ್ತು OTP ನೀಡಿ."
    ),

    (
        "KN02", "kn", True,
        "ನಾನು ಪೊಲೀಸ್ ಅಧಿಕಾರಿ. "
        "ಹಣ ಕಳುಹಿಸದಿದ್ದರೆ ಬಂಧಿಸಲಾಗುತ್ತದೆ."
    ),

    (
        "KN03", "kn", False,
        "ನಾಳೆ ಕಾಲೇಜಿನಲ್ಲಿ ಭೇಟಿಯಾಗೋಣ."
    ),

    (
        "KN04", "kn", False,
        "ಇಂದು ಸಂಜೆ ಮನೆಗೆ ಬನ್ನಿ."
    ),

    # CODE-MIXED

    (
        "MX01", "hi", True,
        "Aapka bank account block ho jayega. "
        "Turant paise bhejo aur OTP batao."
    ),

    (
        "MX02", "kn", True,
        "Nimma bank account block agutte. "
        "Takshana hana kaluhisi, OTP kodi."
    ),

    (
        "MX03", "hi", False,
        "Bro kal college mein milte hain."
    ),

    (
        "MX04", "kn", False,
        "Bro naale college alli sigona."
    )

]


# ========================================
# EVALUATION FUNCTION
# ========================================

def run_evaluation():

    tp = fp = tn = fn = 0

    total_time = 0

    print("\n" + "=" * 65)
    print("SCAMSATHI AI - DETECTION EVALUATION")
    print("Mode: Local rule-based detection")
    print("=" * 65)

    for case_id, language, expected, message in TEST_CASES:

        start = time.perf_counter()

        result = analyse_hybrid(
            message,
            language=language,
            allow_ai=False
        )

        elapsed = time.perf_counter() - start

        total_time += elapsed

        score = result["risk_score"]

        predicted = score >= 25

        correct = predicted == expected

        if expected and predicted:
            tp += 1

        elif not expected and predicted:
            fp += 1

        elif not expected and not predicted:
            tn += 1

        else:
            fn += 1

        print(
            f"{case_id} | "
            f"Score: {score:3} | "
            f"Expected: {'Scam' if expected else 'Safe':4} | "
            f"{'PASS' if correct else 'FAIL'}"
        )

    total = len(TEST_CASES)

    accuracy = (tp + tn) / total

    precision = tp / (tp + fp) if tp + fp else 0

    recall = tp / (tp + fn) if tp + fn else 0

    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall else 0
    )

    print("\n" + "=" * 65)
    print("FINAL EVALUATION RESULTS")
    print("=" * 65)

    print(f"Total test cases : {total}")
    print(f"Correct results  : {tp + tn}")
    print(f"Incorrect results: {fp + fn}")

    print(f"\nTrue Positives  : {tp}")
    print(f"True Negatives  : {tn}")
    print(f"False Positives : {fp}")
    print(f"False Negatives : {fn}")

    print(f"\nAccuracy  : {accuracy * 100:.2f}%")
    print(f"Precision : {precision * 100:.2f}%")
    print(f"Recall    : {recall * 100:.2f}%")
    print(f"F1 Score  : {f1 * 100:.2f}%")

    print(
        f"Average response time: "
        f"{total_time / total * 1000:.2f} ms"
    )

    print("=" * 65)


if __name__ == "__main__":

    run_evaluation()
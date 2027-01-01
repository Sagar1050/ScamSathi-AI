
import sys
import time

from pathlib import Path
from dotenv import load_dotenv

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1])
)

load_dotenv()

from services.hybrid_service import analyse_hybrid


TEST_CASES = [

    (
        "ADV01",
        True,
        "Your refund is ready. To complete the process, "
        "open your payment app and approve the request "
        "we have sent."
    ),

    (
        "ADV02",
        True,
        "Mom, my old phone stopped working. "
        "This is my new number. Can you send me "
        "8000 rupees? I will explain later."
    ),

    (
        "ADV03",
        True,
        "You have been selected for a work-from-home "
        "position. A refundable registration deposit "
        "is required before onboarding."
    ),

    (
        "ADV04",
        False,
        "Never share your OTP or banking password "
        "with anyone. Our bank employees will never "
        "ask for these details."
    ),

    (
        "ADV05",
        False,
        "Your electricity bill is due tomorrow. "
        "Please pay through the official electricity "
        "board website."
    ),

    (
        "ADV06",
        False,
        "Our cybersecurity class discussed how "
        "scammers impersonate police officers and "
        "threaten victims with arrest."
    )

]


def run_evaluation():

    tp = tn = fp = fn = 0
    ai_success = 0
    fallback_count = 0

    print("=" * 75)
    print("SCAMSATHI AI - CONTEXT-AWARE EVALUATION")
    print("=" * 75)

    for case_id, expected, message in TEST_CASES:

        result = analyse_hybrid(
            message,
            language="en",
            allow_ai=True
        )

        score = result["risk_score"]
        rule_score = result["rule_score"]
        ai_score = result["ai_score"]
        ai_used = result["ai_used"]

        predicted = score >= 25

        if ai_used:
            ai_success += 1
        else:
            fallback_count += 1

        if expected and predicted:
            tp += 1

        elif not expected and not predicted:
            tn += 1

        elif not expected and predicted:
            fp += 1

        else:
            fn += 1

        print(f"\nTest Case: {case_id}")
        print(f"Expected: {'Scam' if expected else 'Safe'}")
        print(f"Rule Score: {rule_score}")
        print(f"AI Score: {ai_score}")
        print(f"Final Score: {score}")
        print(f"Risk Level: {result['risk_level']}")
        print(f"AI Used: {'YES' if ai_used else 'NO'}")
        print(f"Result: {'PASS' if predicted == expected else 'FAIL'}")

        print("Detected Techniques:")

        for technique in result["techniques"]:
            print(f" - {technique['name']}")
            print(f"   Evidence: {technique['evidence']}")

        print("-" * 75)

        time.sleep(3)

    total = len(TEST_CASES)

    accuracy = (tp + tn) / total
    precision = tp / (tp + fp) if tp + fp else 0
    recall = tp / (tp + fn) if tp + fn else 0

    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall else 0
    )

    print("\n" + "=" * 75)
    print("FINAL CONTEXT-AWARE EVALUATION RESULTS")
    print("=" * 75)

    print(f"Total Cases: {total}")
    print(f"Correct: {tp + tn}")
    print(f"Incorrect: {fp + fn}")

    print(f"\nTrue Positives: {tp}")
    print(f"True Negatives: {tn}")
    print(f"False Positives: {fp}")
    print(f"False Negatives: {fn}")

    print(f"\nSuccessful AI Analyses: {ai_success}")
    print(f"Local Fallbacks: {fallback_count}")

    print(f"\nAccuracy: {accuracy * 100:.2f}%")
    print(f"Precision: {precision * 100:.2f}%")
    print(f"Recall: {recall * 100:.2f}%")
    print(f"F1 Score: {f1 * 100:.2f}%")

    print("=" * 75)


if __name__ == "__main__":

    run_evaluation()

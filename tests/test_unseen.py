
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
        "NEW01", True,
        "Your parcel contains prohibited items. "
        "A settlement payment is required to "
        "avoid prosecution."
    ),

    (
        "NEW02", True,
        "Dad, I lost access to my usual number. "
        "Could you send me 5000 rupees? "
        "Please don't call my old number."
    ),

    (
        "NEW03", True,
        "You have been shortlisted for an internship. "
        "Make an upfront payment to reserve your position."
    ),

    (
        "NEW04", True,
        "Your electricity connection will be disconnected "
        "tonight unless you pay using the link provided."
    ),

    (
        "NEW05", False,
        "Please send me 500 rupees for the lunch "
        "we shared yesterday."
    ),

    (
        "NEW06", False,
        "Never share your OTP with anyone. "
        "Contact your bank if you receive suspicious calls."
    ),

    (
        "NEW07", False,
        "The police arrested a suspect yesterday, "
        "according to the newspaper."
    ),

    (
        "NEW08", False,
        "Please approve the request for annual leave "
        "submitted by your colleague."
    )

]


def run_evaluation():

    local_correct = 0
    hybrid_correct = 0

    ai_success = 0
    fallback_count = 0

    local_fp = local_fn = 0
    hybrid_fp = hybrid_fn = 0

    print("=" * 75)
    print("SCAMSATHI AI - UNSEEN EVALUATION")
    print("=" * 75)

    for case_id, expected, message in TEST_CASES:

        local = analyse_hybrid(
            message,
            language="en",
            allow_ai=False
        )

        hybrid = analyse_hybrid(
            message,
            language="en",
            allow_ai=True
        )

        local_prediction = local["risk_score"] >= 25
        hybrid_prediction = hybrid["risk_score"] >= 25

        local_pass = local_prediction == expected
        hybrid_pass = hybrid_prediction == expected

        local_correct += int(local_pass)
        hybrid_correct += int(hybrid_pass)

        if not expected and local_prediction:
            local_fp += 1

        if expected and not local_prediction:
            local_fn += 1

        if not expected and hybrid_prediction:
            hybrid_fp += 1

        if expected and not hybrid_prediction:
            hybrid_fn += 1

        if hybrid["ai_used"]:
            ai_success += 1
        else:
            fallback_count += 1

        print(f"\nCase: {case_id}")
        print(f"Expected: {'Scam' if expected else 'Safe'}")

        print(
            f"Local Score: {local['risk_score']} | "
            f"{'PASS' if local_pass else 'FAIL'}"
        )

        print(
            f"Hybrid Score: {hybrid['risk_score']} | "
            f"{'PASS' if hybrid_pass else 'FAIL'}"
        )

        print(f"AI Score: {hybrid['ai_score']}")
        print(f"AI Used: {hybrid['ai_used']}")

        print("-" * 75)

        time.sleep(3)

    total = len(TEST_CASES)

    print("\n" + "=" * 75)
    print("FINAL UNSEEN EVALUATION RESULTS")
    print("=" * 75)

    print(f"Total Cases: {total}")

    print("\nLOCAL DETECTION")
    print(f"Correct: {local_correct}/{total}")
    print(f"Accuracy: {local_correct / total * 100:.2f}%")
    print(f"False Positives: {local_fp}")
    print(f"False Negatives: {local_fn}")

    print("\nHYBRID DETECTION")
    print(f"Correct: {hybrid_correct}/{total}")
    print(f"Accuracy: {hybrid_correct / total * 100:.2f}%")
    print(f"False Positives: {hybrid_fp}")
    print(f"False Negatives: {hybrid_fn}")

    print(f"\nSuccessful AI Analyses: {ai_success}")
    print(f"Local Fallbacks: {fallback_count}")

    print("=" * 75)


if __name__ == "__main__":
    run_evaluation()


import sys

from pathlib import Path
from unittest.mock import patch

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1])
)

from services.hybrid_service import analyse_hybrid
from test_advanced import TEST_CASES


def run_fallback_tests():

    correct = 0

    print("=" * 65)
    print("SCAMSATHI AI - OFFLINE FALLBACK EVALUATION")
    print("=" * 65)

    with patch(
        "services.hybrid_service.analyse_with_ai",
        return_value=None
    ):

        for case_id, expected, message in TEST_CASES:

            result = analyse_hybrid(
                message,
                language="en",
                allow_ai=True
            )

            score = result["risk_score"]

            predicted = score >= 25

            passed = (
                predicted == expected
                and result["ai_used"] is False
            )

            if passed:
                correct += 1

            print(
                f"{case_id} | "
                f"Score: {score:3} | "
                f"Risk: {result['risk_level']:6} | "
                f"AI: {'YES' if result['ai_used'] else 'NO'} | "
                f"{'PASS' if passed else 'FAIL'}"
            )

    total = len(TEST_CASES)

    print("=" * 65)
    print(f"Total Cases: {total}")
    print(f"Passed: {correct}")
    print(f"Failed: {total - correct}")
    print(f"Accuracy: {correct / total * 100:.2f}%")
    print("=" * 65)


if __name__ == "__main__":
    run_fallback_tests()

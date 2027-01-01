import sys
import time

from pathlib import Path
from dotenv import load_dotenv

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1])
)

load_dotenv(
    Path(__file__).resolve().parents[1] / ".env"
)

from services.hybrid_service import analyse_hybrid
from test_detection import TEST_CASES


def run_hybrid_evaluation():

    tp = tn = fp = fn = 0

    ai_success = 0
    fallback_count = 0

    total_time = 0

    print("\n" + "=" * 70)
    print("SCAMSATHI AI - HYBRID EVALUATION")
    print("Mode: Python Rules + Gemini AI")
    print("=" * 70)

    for case_id, language, expected, message in TEST_CASES:

        start = time.perf_counter()

        result = analyse_hybrid(
            message,
            language=language,
            allow_ai=True
        )

        elapsed = time.perf_counter() - start

        total_time += elapsed

        score = result["risk_score"]

        predicted = score >= 25

        ai_used = result.get("ai_used", False)

        if ai_used:
            ai_success += 1
        else:
            fallback_count += 1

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
            f"AI: {'YES' if ai_used else 'NO'} | "
            f"{'PASS' if predicted == expected else 'FAIL'} | "
            f"{elapsed:.2f}s",
            flush=True
        )

        time.sleep(3)

    total = len(TEST_CASES)

    accuracy = (tp + tn) / total

    precision = tp / (tp + fp) if tp + fp else 0

    recall = tp / (tp + fn) if tp + fn else 0

    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall else 0
    )

    print("\n" + "=" * 70)
    print("FINAL HYBRID EVALUATION RESULTS")
    print("=" * 70)

    print(f"Total test cases : {total}")
    print(f"Correct results  : {tp + tn}")
    print(f"Incorrect results: {fp + fn}")

    print(f"\nTrue Positives  : {tp}")
    print(f"True Negatives  : {tn}")
    print(f"False Positives : {fp}")
    print(f"False Negatives : {fn}")

    print(f"\nSuccessful AI analyses : {ai_success}")
    print(f"Local fallback analyses: {fallback_count}")

    print(f"\nAccuracy  : {accuracy * 100:.2f}%")
    print(f"Precision : {precision * 100:.2f}%")
    print(f"Recall    : {recall * 100:.2f}%")
    print(f"F1 Score  : {f1 * 100:.2f}%")

    print(
        f"\nAverage response time: "
        f"{total_time / total:.2f} seconds"
    )

    print("=" * 70)


if __name__ == "__main__":

    run_hybrid_evaluation()
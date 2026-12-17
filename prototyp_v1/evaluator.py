import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from generator import create_automation

BASE_DIR = Path(__file__).resolve().parent


def normalize(value):
    if isinstance(value, dict):
        return {
            key: normalize(item)
            for key, item in sorted(value.items())
            if key not in ("alias", "status")
        }
    if isinstance(value, list):
        items = [normalize(item) for item in value]
        return sorted(
            items,
            key=lambda item: json.dumps(item, sort_keys=True, ensure_ascii=False),
        )
    return value


def check_whole_output(expected, actual):
    if actual is None:
        return False, "invalid JSON output"

    expected_is_error = expected.get("status") == "error"
    actual_is_error = actual.get("status") == "error"

    if expected_is_error != actual_is_error:
        return (
            False,
            f"wrong response type: expected error={expected_is_error}, got error={actual_is_error}",
        )

    if expected_is_error:
        expected_error = expected.get("error_type")
        actual_error = actual.get("error_type")
        return (
            expected_error == actual_error,
            f"error_type expected={expected_error}, got={actual_error}",
        )

    expected_body = normalize(expected)
    actual_body = normalize(actual)

    keys = sorted(set(expected_body) | set(actual_body))
    changed = [key for key in keys if expected_body.get(key) != actual_body.get(key)]
    if not changed:
        return True, "OK"
    return False, f"changed parts: {', '.join(changed)}"


CHECKS = [
    ("whole_output", check_whole_output),
]


def evaluate_case(case, model):
    result = create_automation(case["question"], model=model)
    actual = result["output"]

    checks = {}
    for name, check in CHECKS:
        matched, detail = check(case["answer"], actual)
        checks[name] = {"match": matched, "detail": detail}

    return {
        "id": case.get("id"),
        "name": case.get("name"),
        "category": case.get("category"),
        "difficulty": case.get("difficulty"),
        "question": case["question"],
        "model": result["model"],
        "latency_sec": result["latency_sec"],
        "parse_error": result["parse_error"],
        "matched": all(item["match"] for item in checks.values()),
        "checks": checks,
        "verification": result["verification"],
        "expected": case["answer"],
        "actual": actual,
        "raw_output": result["raw_output"],
    }


def evaluate(test_set_path, output_path, model=None):
    cases = json.loads(Path(test_set_path).read_text(encoding="utf-8"))

    results = []
    for case in cases:
        try:
            record = evaluate_case(case, model)
        except Exception as exc:
            record = {
                "id": case.get("id"),
                "name": case.get("name"),
                "category": case.get("category"),
                "difficulty": case.get("difficulty"),
                "question": case.get("question"),
                "matched": False,
                "run_error": str(exc),
                "expected": case.get("answer"),
            }
        results.append(record)
        print_record(record)

    summary = build_summary(results, test_set_path)
    Path(output_path).write_text(
        json.dumps({"summary": summary, "results": results}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print_summary(summary)


def build_summary(results, test_set_path):
    latencies = [record["latency_sec"] for record in results if "latency_sec" in record]
    per_check = {
        name: sum(1 for record in results if record.get("checks", {}).get(name, {}).get("match"))
        for name, _ in CHECKS
    }

    by_category = {}
    for record in results:
        category = record.get("category") or "unknown"
        entry = by_category.setdefault(category, {"total": 0, "matched": 0})
        entry["total"] += 1
        if record.get("matched"):
            entry["matched"] += 1

    return {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "models": sorted({record["model"] for record in results if record.get("model")}),
        "test_set_path": str(test_set_path),
        "total": len(results),
        "matched": sum(1 for record in results if record.get("matched")),
        "checks": per_check,
        "parse_errors": sum(1 for record in results if record.get("parse_error")),
        "run_errors": sum(1 for record in results if record.get("run_error")),
        "avg_latency_sec": round(sum(latencies) / len(latencies), 3) if latencies else 0.0,
        "by_category": by_category,
    }


def print_record(record):
    if "run_error" in record:
        print(f"[{record['id']}] ERROR {record['run_error']}")
        return

    details = "; ".join(
        f"{name}={item['match']} ({item['detail']})"
        for name, item in record["checks"].items()
    )
    print(f"[{record['id']}] matched={record['matched']} {record['latency_sec']}s | {details}")


def print_summary(summary):
    print("\n--- SUMMARY ---")
    print(json.dumps(summary, indent=2, ensure_ascii=False))


def parse_args():
    parser = argparse.ArgumentParser(
        description="Compare the generator endpoint output with the reference test set."
    )
    parser.add_argument(
        "-m",
        "--model",
        default=None,
        help="Model profile passed to the generator endpoint, e.g. llama or qwen.",
    )
    parser.add_argument(
        "--test-set",
        default=str(BASE_DIR / "testovacia_sada_prototyp.json"),
        help="Path to the test set JSON.",
    )
    parser.add_argument(
        "--output",
        default=str(BASE_DIR / "eval_results.json"),
        help="Path to the evaluation results JSON.",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    evaluate(args.test_set, args.output, model=args.model)


if __name__ == "__main__":
    main()
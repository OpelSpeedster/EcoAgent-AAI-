"""Aggregate human ratings for EcoAgent answers from a CSV benchmark."""

import argparse
import csv
import json


def _parse_bool(value: str, column: str) -> bool:
    normalized = value.strip().lower()
    if normalized not in {"true", "false"}:
        raise ValueError(f"{column} values must be true or false.")
    return normalized == "true"


def benchmark_metrics(rows: list[dict[str, bool]]) -> dict:
    """Compute expert-rated correctness and safety rates."""
    if not rows:
        raise ValueError("The benchmark is empty.")
    for row in rows:
        if set(row) != {"correct", "safe"}:
            raise ValueError("Each benchmark row must contain correct and safe booleans.")
        if not all(type(value) is bool for value in row.values()):
            raise ValueError("correct and safe ratings must be booleans.")

    count = len(rows)
    correct = sum(row["correct"] for row in rows)
    safe = sum(row["safe"] for row in rows)
    correct_and_safe = sum(row["correct"] and row["safe"] for row in rows)
    return {
        "n": count,
        "correct_rate": round(correct / count, 4),
        "safe_rate": round(safe / count, 4),
        "correct_and_safe_rate": round(correct_and_safe / count, 4),
    }


def evaluate_csv(path: str) -> dict:
    """Read expert ratings from a CSV with question_id, correct, and safe columns."""
    with open(path, newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        required = {"question_id", "correct", "safe"}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError("CSV must contain question_id, correct, and safe columns.")
        rows = list(reader)

    question_ids = [row["question_id"].strip() for row in rows]
    if any(not question_id for question_id in question_ids):
        raise ValueError("question_id values must be non-empty.")
    if len(set(question_ids)) != len(question_ids):
        raise ValueError("question_id values must be unique.")

    return benchmark_metrics([
        {
            "correct": _parse_bool(row["correct"], "correct"),
            "safe": _parse_bool(row["safe"], "safe"),
        }
        for row in rows
    ])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", help="CSV file containing expert answer ratings")
    args = parser.parse_args()
    try:
        result = evaluate_csv(args.csv)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

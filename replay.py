"""Compare two search rankings on the same labeled queries."""
import argparse
import json


def score(relevant, ranking, k):
    """Keep duplicate positions but count each relevant document only once."""
    hits = set()
    reciprocal = 0.0
    for rank, doc in enumerate(ranking[:k], 1):
        if doc in relevant:
            hits.add(doc)
            if not reciprocal:
                reciprocal = 1 / rank
    return len(hits) / len(relevant), reciprocal


def valid_id(value):
    return isinstance(value, str) and bool(value.strip())


def compare(lines, k):
    if k < 1:
        raise ValueError("k must be positive")
    seen = set()
    drops = []
    totals = [0.0] * 4
    for index, line in enumerate(lines, 1):
        try:
            row = json.loads(line)
            key = row["id"]
            if not valid_id(key) or key in seen:
                raise ValueError("missing or duplicate query ID")
            seen.add(key)
            for field in ("before", "after", "relevant"):
                docs = row[field]
                if not isinstance(docs, list) or not all(map(valid_id, docs)):
                    raise ValueError(f"invalid {field} list")
            relevant = set(row["relevant"])
            if not relevant:
                raise ValueError("empty relevance set")
        except (ValueError, KeyError, TypeError) as exc:
            raise ValueError(f"Line {index}: {exc}") from None
        old = score(relevant, row["before"], k)
        new = score(relevant, row["after"], k)
        for i, value in enumerate(old + new):
            totals[i] += value
        if new[0] < old[0] or new[1] < old[1]:
            drops.append(key)
    if not seen:
        raise ValueError("No queries")
    return [v / len(seen) for v in totals], drops


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file")
    parser.add_argument("-k", type=int, default=5)
    parser.add_argument("--fail-on-drop", action="store_true")
    args = parser.parse_args()
    try:
        with open(args.file, encoding="utf-8-sig") as source:
            (r0, m0, r1, m1), drops = compare(source, args.k)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(f"Recall@{args.k}: {r0:.3f} -> {r1:.3f}")
    print(f"MRR@{args.k}: {m0:.3f} -> {m1:.3f}")
    print("Review:", json.dumps(drops))
    return int(args.fail_on_drop and bool(drops))


if __name__ == "__main__":
    raise SystemExit(main())

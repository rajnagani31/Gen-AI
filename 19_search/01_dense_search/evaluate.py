import json
import time
from pathlib import Path

from retrivel import dense_search


DATA_PATH = Path(__file__).resolve().parent.parent / "17_december_ai" / "practice.json"



def evaluate():

    with DATA_PATH.open(encoding="utf-8") as file:
        content = file.read()

        print("First 200 characters:", repr(content[:200]))

        data = json.loads(content)
        queries = data["search_queries"]

    records = []

    for case in queries:

        start = time.perf_counter()

        results = dense_search(
            query=case["query"],
            repo=case["repo"],
            top_k=3,
        )

        latency = (time.perf_counter() - start) * 1000

        retrieved_ids = [
            result.payload["id"]
            for result in results
        ]

        expected_id = case["expected_id"]

        rank = (
            retrieved_ids.index(expected_id) + 1
            if expected_id in retrieved_ids
            else None
        )

        wrong_repo_ids = [
            result.payload["id"]
            for result in results
            if result.payload["repo"] != case["repo"]
        ]

        record = {
            "query_id": case["id"],
            "type": case["type"],
            "query": case["query"],
            "expected_id": expected_id,
            "retrieved_ids": retrieved_ids,
            "rank": rank,
            "latency_ms": round(latency, 2),
            "wrong_repo_ids": wrong_repo_ids,
        }

        records.append(record)

        print(json.dumps(record, indent=2))

    results_path = Path(__file__).resolve().with_name("dense_results.json")
    with results_path.open("w", encoding="utf-8") as file:
        json.dump(records, file, indent=2)


if __name__ == "__main__":
    evaluate()  
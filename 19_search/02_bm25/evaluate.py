import json
from time import perf_counter

from bm25_retrive import BM25Retriever
from load_data import documents,query

q= query

def evaluate(split_symbols: bool):

    evaluation_results = []
    retrievers = {}

    for data in q:

        repo = data["repo"]
        query = data["query"]
        expected_id = data["expected_id"]

        # Build the index only once per repository
        if repo not in retrievers:
            retrievers[repo] = BM25Retriever(
                documents=documents,
                repo=repo,
                split_symbols=split_symbols,
            )

        retriever = retrievers[repo]

        # Measure retrieval latency
        start = perf_counter()

        results = retriever.search(
            query=query,
            limit=3,
        )

        latency_ms = (perf_counter() - start) * 1000

        # Extract retrieved IDs
        retrieved_ids = [
            result["id"] for result in results
        ]

        # Calculate expected document rank
        rank = (
            retrieved_ids.index(expected_id) + 1
            if expected_id in retrieved_ids
            else None
        )

        # Repository isolation check
        wrong_repo_ids = [
            result["id"]
            for result in results
            if result["repo"] != repo
        ]

        evaluation_results.append({
            "query_id": data["id"],
            "type": data["type"],
            "query": query,
            "expected_id": expected_id,
            "retrieved_ids": retrieved_ids,
            "rank": rank,
            "latency_ms": round(latency_ms, 2),
            "wrong_repo_ids": wrong_repo_ids,
        })

    return evaluation_results


def save_results(filename, results):

    with open(filename, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=2)

    print(f"Results saved: {filename}")


raw_results = evaluate(split_symbols=False)
split_results = evaluate(split_symbols=True)

save_results("bm25_raw_results.json", raw_results)
save_results("bm25_split_results.json", split_results)
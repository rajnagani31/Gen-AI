from qdrant_client import models

from config import (
    client,
    embedding_model,
    COLLECTION_NAME,
    generate_embedding
)


def dense_search(
    query: str,
    repo: str,
    top_k: int = 3,
):

    query_vector = generate_embedding(query)

    repo_filter = models.Filter(
        must=[
            models.FieldCondition(
                key="repo",
                match=models.MatchValue(value=repo),
            )
        ]
    )

    response = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector,
        query_filter=repo_filter,
        limit=top_k,
        with_payload=True,
    )

    return response.points


if __name__ == "__main__":

    results = dense_search(
        # query="quote_shipping",
        # query = "When is delivery free?" ,
        # query = "reserve_stock",
        query = "A cancelled purchase should restore the number of units on hand. Where is that rule?",
        repo="shop",
    )
    print(f"Found {len(results)} results")
    print(results)
    for result in results:
        print(result.payload)
        print("Score:", result.score)
        print("-" * 50)
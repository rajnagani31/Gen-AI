import json
from pathlib import Path
from qdrant_client import models

from config import COLLECTION_NAME, client, embedding_model, generate_embedding


DATA_PATH = Path(__file__).resolve().parent.parent / "17_december_ai" / "practice.json"

print("File path:", DATA_PATH)
print("File exists:", DATA_PATH.exists())
print("File size:", DATA_PATH.stat().st_size)

with DATA_PATH.open(encoding="utf-8") as file:
    content = file.read()

    print("First 200 characters:", repr(content[:200]))


def create_collection():

    if not client.collection_exists(COLLECTION_NAME):

        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=models.VectorParams(
                size=384,
                distance=models.Distance.COSINE,
            ),
        )

    client.create_payload_index(
        collection_name=COLLECTION_NAME,
        field_name="repo",
        field_schema=models.PayloadSchemaType.KEYWORD,
    )


def index_documents():

    with DATA_PATH.open(encoding="utf-8") as file:
        content = file.read()

        print("First 200 characters:", repr(content[:200]))

        data = json.loads(content)
        documents = data["search_documents"]

    points = []

    for index, doc in enumerate(documents):

        content = f"{doc['symbol']}\n{doc['text']}"
        print("[content]", content)

        vector = generate_embedding(content)

        points.append(
            models.PointStruct(
                id=index,
                vector=vector,
                payload=doc,
            )
        )

    client.upsert(
        collection_name=COLLECTION_NAME,
        points=points,
        wait=True,
    )

    print(f"Indexed {len(points)} documents")

if __name__ == "__main__":
    create_collection()
    index_documents()
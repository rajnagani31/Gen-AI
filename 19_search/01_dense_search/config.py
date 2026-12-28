from qdrant_client import QdrantClient
from fastembed import TextEmbedding

COLLECTION_NAME = "neroai_search"

client = QdrantClient(
    url="http://localhost:6333"
)

embedding_model = TextEmbedding(
    model_name="BAAI/bge-small-en-v1.5"
)

EMBEDDING_DIMENSION = 384


def generate_embedding(text: str) -> list[float]:
    return next(embedding_model.embed([text])).tolist()
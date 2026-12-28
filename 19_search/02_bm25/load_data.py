import json

from bm25_retrive import BM25Retriever


with open(r"E:\raj\Gan-AI\17_december_ai\practice.json", encoding="utf-8") as file:
    data = json.load(file)

documents = data["search_documents"]
query = data["search_queries"]

retriever = BM25Retriever(
    documents=documents,
    repo="shop",
    split_symbols=False,
)

results = retriever.search(
    # query="merge_cart",
    query = query[11]["query"],
    limit=3,
)

for result in results:
    print(result)
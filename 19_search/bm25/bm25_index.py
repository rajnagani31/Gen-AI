# from rank_bm25 import BM25Okapi

# documents = [
#     ["reserve", "stock"],
#     ["release", "stock"],
#     ["merge", "cart"],
# ]

# bm25 = BM25Okapi(documents)

# print(bm25.__dict__)

from rank_bm25 import BM25Okapi
import re


def tokenize(text: str, split_symbols: bool = False):
    text = text.lower()

    if split_symbols:
        text = text.replace("_", " ")

    return re.findall(r"\b\w+\b", text)

print(tokenize("reserve_stock", ))
print(tokenize("merge_cart", split_symbols=True))


from rank_bm25 import BM25Okapi

# documents = [
#     "reserve_stock reserve items before checkout",
#     "release_stock restore reserved inventory",
#     "merge_cart combine guest and saved baskets",
#     "refund_order reject excessive refunds",
# ]

documents = [
    "stock stock stock stock ",
    "stock refund",
    "stock checkout",
]
tokenized_documents = [
    tokenize(doc, split_symbols=True)
    for doc in documents
]

bm25 = BM25Okapi(tokenized_documents)

query = "stock refund"

scores = bm25.get_scores(
    tokenize(query, split_symbols=True)
)

for doc, score in zip(documents, scores):
    print("\n[data] ", doc, "\n[score]:", score,'\n')
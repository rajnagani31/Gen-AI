import re

from rank_bm25 import BM25Okapi


def tokenize(text: str, split_symbols: bool = False):
    text = text.lower()

    if split_symbols:
        text = text.replace("_", " ")

    return re.findall(r"\b\w+\b", text)


class BM25Retriever:

    def __init__(
        self,
        documents: list[dict],
        repo: str,
        split_symbols: bool = False,
    ):
        self.split_symbols = split_symbols

        # Repository isolation
        self.documents = [
            doc for doc in documents
            if doc["repo"] == repo
        ]

        self.index = None

        if self.documents:
            corpus = [
                tokenize(
                    f'{doc["symbol"]} {doc["text"]}',
                    split_symbols=self.split_symbols,
                )
                for doc in self.documents
            ]

            self.index = BM25Okapi(corpus)

    def search(self, query: str, limit: int = 3):
        if self.index is None:
            return []

        tokens = tokenize(
            query,
            split_symbols=self.split_symbols,
        )

        if not tokens:
            return []

        scores = self.index.get_scores(tokens)

        ranked_indices = sorted(
            range(len(scores)),
            key=lambda i: scores[i],
            reverse=True,
        )

        return [
            {
                "id": self.documents[i]["id"],
                "repo": self.documents[i]["repo"],
                "symbol": self.documents[i]["symbol"],
                "score": float(scores[i]),
            }
            for i in ranked_indices[:limit]
        ]
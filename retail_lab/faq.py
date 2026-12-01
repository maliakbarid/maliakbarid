import argparse
import json
import math
import re
from collections import Counter
from pathlib import Path

FAQ_PATH = Path(__file__).resolve().parents[1] / "data" / "faq.json"
STOP_WORDS = set(
    "apa apakah bagaimana berapa bisa cara dan di dari ke kapan saya untuk yang "
    "barang produk pesanan toko waktu lama".split()
)
MIN_SIMILARITY = 0.20
MIN_SCORE_GAP = 0.06


def tokenize(text: str) -> list[str]:
    return [word for word in re.findall(r"[^\W\d_]+", text.casefold()) if word not in STOP_WORDS]


def normalized_weights(tokens: list[str], idf: dict[str, float]) -> dict[str, float]:
    counts = Counter(word for word in tokens if word in idf)
    weights = {word: count * idf[word] for word, count in counts.items()}
    norm = math.sqrt(sum(weight * weight for weight in weights.values()))
    return {word: weight / norm for word, weight in weights.items()}


def answer_question(question: str) -> str:
    articles = json.loads(FAQ_PATH.read_text(encoding="utf-8"))
    tokenized_articles = [tokenize(" ".join(article["kata_kunci"])) for article in articles]
    document_frequency = Counter(word for tokens in tokenized_articles for word in set(tokens))
    idf = {
        word: 1 + math.log((1 + len(articles)) / (1 + frequency))
        for word, frequency in document_frequency.items()
    }
    query_weights = normalized_weights(tokenize(question), idf)
    matches = []
    for article, tokens in zip(articles, tokenized_articles):
        article_weights = normalized_weights(tokens, idf)
        score = sum(weight * article_weights.get(word, 0) for word, weight in query_weights.items())
        matches.append((score, article))

    matches.sort(key=lambda match: match[0], reverse=True)
    if matches and matches[0][0] >= MIN_SIMILARITY:
        score, article = matches[0]
        if len(matches) == 1 or score - matches[1][0] >= MIN_SCORE_GAP:
            return f"{article['jawaban']}\nSumber {article['id']} — {article['judul']}"

    return "Topik belum teridentifikasi. Coba sebutkan pengiriman, retur, pembayaran, faktur, atau stok."


def main() -> None:
    parser = argparse.ArgumentParser(description="Cari jawaban dalam basis pengetahuan toko demo.")
    parser.add_argument("pertanyaan", help="Pertanyaan dalam bahasa Indonesia, dalam tanda petik.")
    args = parser.parse_args()
    print(answer_question(args.pertanyaan))


if __name__ == "__main__":
    main()

"""Rank local text and Markdown notes by paragraph using BM25."""
import argparse
from collections import Counter
import math
from pathlib import Path
import re


def tokenize(text):
    return re.findall(r"\w+(?:\+\+|#)?", text.casefold())


def paragraphs(root):
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root)
        if any(part.startswith(".") for part in relative.parts):
            continue
        if path.is_symlink() or not path.is_file() or path.suffix.lower() not in {".md", ".txt"}:
            continue
        for block in re.split(r"\n\s*\n", path.read_text(encoding="utf-8-sig")):
            if block.strip():
                yield str(relative), " ".join(block.split())


def search(documents, query, limit=5):
    terms = set(tokenize(query))
    records = []
    frequency = Counter()
    for path, text in documents:
        counts = Counter(tokenize(text))
        if counts:
            records.append((path, text, counts, sum(counts.values())))
            frequency.update(counts.keys())
    n = len(records)
    if not n:
        return []
    mean_length = sum(row[3] for row in records) / n
    results = []
    for path, text, counts, length in records:
        score = 0
        # BM25 with k1 = 1.2 and b = 0.75
        scale = 1.2 * (0.25 + 0.75 * length / mean_length)
        for term in sorted(terms.intersection(counts)):
            weight = math.log1p((n - frequency[term] + 0.5) / (frequency[term] + 0.5))
            score += weight * counts[term] * 2.2 / (counts[term] + scale)
        if score:
            results.append((score, path, text))
    return sorted(results, key=lambda item: -item[0])[:limit]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("query")
    parser.add_argument("-k", type=int, default=5)
    args = parser.parse_args()
    if not args.folder.is_dir() or args.k < 1 or not tokenize(args.query):
        parser.error("Choose an existing directory, a word query and a positive result count")
    try:
        hits = search(paragraphs(args.folder), args.query, args.k)
    except (OSError, UnicodeError) as error:
        parser.error(str(error))
    if not hits:
        print("No matching paragraphs.")
    for rank, (score, path, text) in enumerate(hits, 1):
        print(f"{rank}. {path}  [{score:.3f}]\n   {text}\n")


if __name__ == "__main__":
    main()

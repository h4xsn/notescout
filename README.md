# NoteScout

Search a folder of study notes from the terminal. Results show the matching paragraph, source file and BM25 relevance score. All processing happens locally with Python 3.10+ and its standard library.

## Try it

~~~sh
python notescout.py notes "stack push" -k 3
python notescout.py notes "C++"
python -m unittest
~~~

The first query finds the stack definition in `structures.md`. Replace `notes` with a path to your own UTF-8 Markdown or text folder.

## How ranking works

Blank lines separate paragraphs. The tokenizer folds case and keeps C++ and C# intact. Each matching word contributes to the score, with more weight for words that appear in fewer paragraphs. BM25 adjusts for paragraph length and diminishing returns from repeated words.

Scores are relative to the query and corpus. Matching is lexical, so synonyms can be missed. Each run rebuilds the index in memory, which works best for small collections. Hidden paths and symlink files are skipped.

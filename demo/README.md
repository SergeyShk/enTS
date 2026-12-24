---
title: enTS
emoji: 📊
colorFrom: green
colorTo: green
sdk: gradio
sdk_version: 6.33.0
python_version: "3.12"
app_file: app.py
pinned: false
license: mit
short_description: Statistics of English texts and highlighting of fragments
---

# enTS

A demo of the [enTS](https://github.com/SergeyShk/enTS) library: paste a text in English and get
its readability with the school stage and the age of the reader, lexical diversity, the
morphological profile by enMorph and the syntactic profile by enSyntax, cohesion, word frequency by
the dictionary of Google Books Ngram, the SEO metrics of style, phonostatistics, the meter and
rhyme of verse, keywords and collocations, the plots of Zipf's law and of sentence lengths, and the
highlighting of the fragments these numbers come from: long sentences, complex words, passive
voice, chains of `of`, strings of nouns, split predicates, phrasal verbs, clichés and
alliterations.

The documentation of the library: <https://sergeyshk.github.io/enTS/>. The code of the demo lives
in the [`demo`](https://github.com/SergeyShk/enTS/tree/master/demo) folder of the repository and is
updated with every release.

To run it locally from the repository - `make demo`, to upload it to the Space - `make demo-login`
and `make demo-upload`. From a clone of the Space:

```bash
pip install -r requirements.txt
python app.py
```

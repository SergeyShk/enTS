# Resources

## cmudict.dict.gz

The CMU Pronouncing Dictionary: 135,166 pronunciations of 126,052 English words in the American pronunciation, written in ARPAbet phones with the stress of every vowel; used by `ents.syllables`.

The file `cmudict.dict` of https://github.com/cmusphinx/cmudict, commit 74790861f652b15e4ac49015a90074ad62a27690 of 24 October 2025, compressed with gzip and otherwise unchanged. It is distributed under the following licence:

```
Copyright (C) 1993-2015 Carnegie Mellon University. All rights reserved.

Redistribution and use in source and binary forms, with or without
modification, are permitted provided that the following conditions
are met:

1. Redistributions of source code must retain the above copyright
   notice, this list of conditions and the following disclaimer.
   The contents of this file are deemed to be source code.

2. Redistributions in binary form must reproduce the above copyright
   notice, this list of conditions and the following disclaimer in
   the documentation and/or other materials provided with the
   distribution.

This work was supported in part by funding from the Defense Advanced
Research Projects Agency, the Office of Naval Research and the National
Science Foundation of the United States of America, and by member
companies of the Carnegie Mellon Sphinx Speech Consortium. We acknowledge
the contributions of many volunteers to the expansion and improvement of
this dictionary.

THIS SOFTWARE IS PROVIDED BY CARNEGIE MELLON UNIVERSITY ``AS IS'' AND
ANY EXPRESSED OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO,
THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR
PURPOSE ARE DISCLAIMED.  IN NO EVENT SHALL CARNEGIE MELLON UNIVERSITY
NOR ITS EMPLOYEES BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL,
SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT
LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE,
DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY
THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT
(INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
```

## letter_sounds.tsv.gz

The sounds of the letters of English words by their neighbours, 17,986 lines; used by `ents.letter_sounds` to read the words missing from the dictionary and to align the letters of a word with its sounds.

Derived from `cmudict.dict.gz` by `scripts/build_letter_sounds.py` and distributed under the same licence.

## connectors.tsv

293 English connectors with their class and kind, compiled for the library; used by `ents.cohesion_stats`. The classes are the causal, adversative, temporal and additive connectives of Coh-Metrix with the concessive, conditional and reformulative ones added.

## dale_3000.txt, dale_769.txt

The lists of familiar words of Edgar Dale; used by `ents.familiar_words`.

- `dale_3000.txt` - the Dale list of 3000 familiar words: Dale, E., Chall, J. S. A formula for predicting readability: Instructions. *Educational Research Bulletin* 27(2), 1948, pp. 45-54. The endings in parentheses are written out (`own (er)` - `own`, `owner`), and the name `United States` is entered as `united`, next to `state`: 2,943 words.
- `dale_769.txt` - the 769 words common to the list of the International Kindergarten Union and the first thousand of Thorndike's: Dale, E. A comparison of two word lists. *Educational Research Bulletin* 10(18), 1931, pp. 484-487. `tire (d)` is written out, and the name `New York` is left out.

Both were transcribed from the scans of the articles, which are in the public domain in the United States: published there without a renewal of the copyright.

## google_books_top10000.txt

The 10,000 most frequent English lemmas, one per line in the order of decreasing frequency; used by `ents.lexical_stats` for the frequency bands.

Derived from the American English corpus of Google Books Ngram, version 20200217, 1-grams (https://storage.googleapis.com/books/ngrams/books/datasetsv3.html), licensed under the Creative Commons Attribution 3.0 Unported License (https://creativecommons.org/licenses/by/3.0/); this file is distributed under the same licence.

Changes: the forms tagged with a part of speech of the years 1980-2019 were lower-cased, lemmatized by enMorph 0.1.1 (https://github.com/SergeyShk/enMorph) with their part of speech and summed by lemma over the parts of speech. Left out are the proper nouns (nouns written with a capital letter in 90% of their occurrences, but for the usual nouns and acronyms listed in the script), the lemmas where they outweigh the other parts of speech, but for the adjectives (`national`), `god` and `march`, the lemmas of one and two letters that are no words, the Roman numerals and the lemmas unknown to enMorph. The list is built by `scripts/build_freq_dict.py` together with the frequency dictionary `FreqDict`.

Source: Michel J.-B. et al. Quantitative analysis of culture using millions of digitized books. Science 331 (6014), 2011.

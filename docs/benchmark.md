# Comparison with other libraries

The readability formulas of enTS, [textstat](https://github.com/textstat/textstat) 0.7.13, [textacy](https://textacy.readthedocs.io/) 0.13 (spaCy model `en_core_web_sm` 3.8) and [py-readability-metrics](https://github.com/cdimascio/py-readability-metrics) 1.6 on the same texts, and the lexical diversity of [LexicalRichness](https://github.com/LSYS/LexicalRichness) 0.5.1. The coefficients of the formulas are the same but for rounding, so the comparison checks how the libraries count sentences, words and syllables and which words they take for familiar. On verse, the scansion of enTS is compared with that of prosodic [on its page](stats/verse_stats.md#algorithm).

## Agreement with teachers

Spearman's ρ with the ease of the 4,724 excerpts of the CLEAR corpus ([Crossley et al. 2022](https://doi.org/10.3758/s13428-022-01802-x)), which teachers compared in pairs. The error of a difference between two libraries is up to 0.015 (95%, bootstrap over the excerpts).

| Formula | enTS | textstat | textacy | py-readability-metrics |
| :------ | :--- | :------- | :------ | :--------------------- |
| Flesch reading ease | 0.56 | 0.55 | 0.57 | 0.57 |
| Flesch-Kincaid | 0.55 | 0.53 | 0.54 | 0.55 |
| Gunning fog | 0.56 | 0.55 | 0.54 | 0.56 |
| SMOG | 0.57 | 0.56 | 0.57 | 0.59 |
| Coleman-Liau | 0.49 | 0.49 | 0.49 | 0.49 |
| ARI | 0.52 | 0.51 | 0.52 | 0.52 |
| LIX | 0.57 | 0.56 | 0.57 | 0.57 |
| Linsear Write | 0.51 | 0.46 | - | 0.50 |
| Dale-Chall | 0.59 | 0.54 | - | 0.58 |
| Spache | 0.57 | 0.56 | - | 0.60 |
| Consensus grade | 0.55 | 0.51 | - | - |

- textstat ends a sentence at every period, that of `Mr.` or of `3.5` too, leaves out the sentences of one or two words, and takes the inflected forms of the words of the Dale list for unfamiliar. Its Linsear Write reads the first 100 words of a text.
- py-readability-metrics is ahead in SMOG and in Spache, for which it has a longer list of easy words.
- Both add the constant of Dale-Chall only above 5% of unfamiliar words, enTS always, as in the [formula of 1948](stats/readability_stats.md#dale_chall).
- The consensus grade is another rule, not another count: the median of the grades in enTS, the most frequent one in textstat.

The three versions of an article of [`OneStopEnglish`](datasets/onestopenglish.md) - elementary, intermediate, advanced - stand in this order by every formula of every library in 90-100% of the 186 articles, except Linsear Write of textstat, 63%, and the consensus grade, 73% in enTS and 47% in textstat.

The values are close as well: the median difference from enTS is below one grade for most formulas. By the syllables of textacy a text is 12 points easier on the scale of Flesch and 1.2-1.7 grades lower by Flesch-Kincaid, fog and SMOG; the score of Dale-Chall is 1.6 higher in textstat and 0.8 higher in py-readability-metrics.

## Syllables

The share of words with the right number of syllables, by the American transcriptions of Wiktionary that [WikiPron](https://github.com/CUNY-CL/wikipron) collects. They cover 19,872 distinct words of the excerpts of CLEAR; a number is right if one of the transcriptions of the word has it.

| Library | Words of CMUdict (18,412) | Other words (1,460) | All, by their frequency in the texts |
| :------ | :------------------------ | :------------------ | :----------------------------------- |
| enTS | 99.1% | 91.9% | 99.8% |
| textstat | 98.6% | 58.1% | 99.7% |
| textacy | 68.8% | 51.8% | 88.9% |
| py-readability-metrics | 85.7% | 78.8% | 95.0% |

enTS and textstat read the syllables of a word in the CMU Pronouncing Dictionary, textstat in an older edition; the other words are in neither. A word missing from its dictionary textstat divides with the hyphenation dictionary [pyphen](https://pyphen.org/), made for line breaks (`dusky` - 1, `papyrus` - 2), enTS by its parts and by [rules](syllables.md#count_syllables). textacy hyphenates every word, by the British dictionary (`very`, `about`, `people` - 1). py-readability-metrics counts groups of vowel letters (`used`, `looked` - 2), and a word of up to three letters has one syllable (`any`).

## Lexical diversity

On the 558 texts of `OneStopEnglish`, given the words of enTS, LexicalRichness returns the same TTR, MATTR and HD-D as [`DiversityStats`](stats/diversity_stats.md), and the same MTLD as with `mtld_min_len=1`: enTS closes a factor after ten words or more, LexicalRichness after any number. Its own words differ, ρ with enTS is 0.94-0.97: it drops hyphens and dashes (`man—he` is `manhe`), leaves typographic quotes in a word (`“hello”`) and cuts a contraction in two (`it's` - `it`, `s`).

## Speed

Thousands of characters per second on an Apple M3 Pro with Python 3.11, the median of four runs of the script; a run takes the median of three passes, each over 787 or 788 excerpts of CLEAR of its own (0.8 million characters). The runs lie within 10% of the median, but for one with 18% less for enTS and 27% less for textacy with the sentencizer. The common formulas are the first seven of the table above.

| Library | Common formulas | With Dale-Chall and Spache |
| :------ | :-------------- | :------------------------- |
| enTS | 2020 | 450 |
| textstat | 2420 | 2080 |
| textacy | 50 | - |
| textacy, sentencizer | 990 | - |
| py-readability-metrics | 320 | 330 |

For Dale-Chall and Spache enTS analyzes the text with enMorph to find the lemma of a word in the list; textstat looks up the form. textacy takes the sentences from the parser of the spaCy model, and in the second row from the rules of `sentencizer` in a blank pipeline.

## Reproduction

The script [`scripts/benchmark.py`](https://github.com/SergeyShk/enTS/blob/master/scripts/benchmark.py) runs in a clone of the repository for about five minutes and on the first run downloads the corpora, the transcriptions and the data of NLTK (12 MB) into the given folder:

``` bash
uv run --with textstat==0.7.13 --with textacy==0.13.0 --with py-readability-metrics==1.6.0 \
    --with lexicalrichness==0.5.1 --with openpyxl \
    --with "en_core_web_sm @ https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl" \
    python scripts/benchmark.py benchmark_data
```

# Command line

The command `ents` counts the statistics of texts without Python code: it prints them as a table, JSON or CSV, for the whole text or its parts, and writes an HTML report. It is installed with the library; `python -m ents` is the same.

``` bash
ents stats text.txt
ents stats -f json chapter1.txt chapter2.txt
ents stats -s basic,readability -p sentences -f csv -o sentences.csv text.txt
cat text.txt | ents stats -f json
ents report text.txt -t "My text" -o report.html
```

## Command { #Command }

--8<-- "cli.md:Command"

In enTS a text is split into sentences and tokens by anySeg once for all the classes, analyzed by enMorph when `familiar_words`, `style` or `morph` is among them and parsed by enSyntax when `syntax` or `cohesion` is. The classes of `-s` are:

| Name | Class |
| :--- | :---- |
| `basic` | [`BasicStats`](stats/basic_stats.md) |
| `readability` | [`ReadabilityStats`](stats/readability_stats.md) |
| `familiar_words` | [`FamiliarWordsStats`](stats/familiar_words_stats.md) |
| `unadapted_readability` | [`UnadaptedReadabilityStats`](stats/unadapted_readability_stats.md) |
| `diversity` | [`DiversityStats`](stats/diversity_stats.md) |
| `style` | [`StyleStats`](stats/style_stats.md) |
| `morph` | [`MorphStats`](stats/morph_stats.md) |
| `syntax` | [`SyntaxStats`](stats/syntax_stats.md) |
| `cohesion` | [`CohesionStats`](stats/cohesion_stats.md) |

Without `-s` all nine are counted; with `-p` all but `diversity`, which counts a whole text, and `cohesion` by sentences.

`ents report` writes the [HTML report](https://sergeyshk.github.io/anyTS/report/) of the core with these classes.

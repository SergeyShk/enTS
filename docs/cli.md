# Command line

The command `ents` counts the statistics of texts without Python code: it prints them as a table, JSON or CSV, for the whole text or its parts, writes an HTML report and downloads the frequency dictionary. It is installed with the library; `python -m ents` is the same.

``` bash
ents download
ents stats text.txt
ents stats -f json chapter1.txt chapter2.txt
ents stats -s basic,readability -p sentences -f csv -o sentences.csv text.txt
cat text.txt | ents stats -f json
ents report text.txt -t "My text" -o report.html
```

![The ents command in a terminal](img/cli.gif)

## Command { #Command }

--8<-- "cli.md:Command"

In enTS a text is split into sentences and tokens by anySeg once for all the classes, analyzed by enMorph when `readability`, `style`, `morph` or `lexical` is among them and parsed by enSyntax when `syntax` or `cohesion` is; `ents report` always parses it, for the highlighted text. The classes of `-s` are:

| Name | Class |
| :--- | :---- |
| `basic` | [`BasicStats`](stats/basic_stats.md) |
| `readability` | [`ReadabilityStats`](stats/readability_stats.md) |
| `unadapted_readability` | [`UnadaptedReadabilityStats`](stats/unadapted_readability_stats.md) |
| `diversity` | [`DiversityStats`](stats/diversity_stats.md) |
| `morph` | [`MorphStats`](stats/morph_stats.md) |
| `lexical` | [`LexicalStats`](stats/lexical_stats.md) |
| `style` | [`StyleStats`](stats/style_stats.md) |
| `phon` | [`PhonStats`](stats/phon_stats.md) |
| `cohesion` | [`CohesionStats`](stats/cohesion_stats.md) |
| `syntax` | [`SyntaxStats`](stats/syntax_stats.md) |
| `verse` | [`VerseStats`](stats/verse_stats.md), only by its name in `-s` |

Without `-s` all but `verse` are counted; with `-p` all but `diversity`, which counts a whole text, and `cohesion` by sentences.

`ents download` downloads the [frequency dictionary](datasets/freqdict.md) `freq_dict` for `lexical`; without it the class is not counted, its error names this command, and `ents stats` and `ents report` exit with 1.

## Report { #Report }

--8<-- "report.md:Report"

In enTS `Report` is in `ents.report`: its classes are those of the command but `verse`; the columns of the sentences are the characters, the words, the syllables, the Flesch reading ease and the water; the highlighting is [`HighlightedText`](visualizers/highlight.md) with its default layers, a complex word from three syllables as in the tables.

=== "Code"

    ``` python
    from ents.report import Report

    report = Report(
        "The cat sleeps on the windowsill. The dog barks in the yard.",
        title="Two sentences",
        skip_errors=True,
    )
    report.save("report.html")
    report.stats["basic"].n_words, len(report.document.sentences)
    ```

=== "Result"

    ```
    (12, 2)
    ```

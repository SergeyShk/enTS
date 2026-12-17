# Sentence extraction

``` {.python .signature}
SentsExtractor(*, tokenizer=None, min_len=0, max_len=0)
```

--8<-- "extractors/sentences.md:SentsExtractor"

The class extends the `SentsExtractor` of the [anyTS](https://sergeyshk.github.io/anyTS/extractors/sentences/) core with the hook of English: its default tokenizer, the method `sentenize(text)`, is the segmenter [anySeg](https://github.com/SergeyShk/anySeg) (`ents.utils.iter_text_sents`). It knows the abbreviations of English: a period after `Dr.` or `e.g.` does not end a sentence, one after `p.m.` or `etc.` does before a word in upper case.

=== "Code"

    ``` python
    from ents import SentsExtractor

    text = "Don't have a hundred dollars? Have a hundred friends! Dr. Smith said so at 5 p.m. And he left."
    SentsExtractor().extract(text)
    ```

=== "Result"

    ```
    ("Don't have a hundred dollars?", 'Have a hundred friends!', 'Dr. Smith said so at 5 p.m.', 'And he left.')
    ```

## Parameters

--8<-- "extractors/sentences.md:SentsExtractor-parameters"

## Methods

--8<-- "extractors/sentences.md:SentsExtractor-extract"

=== "Code"

    ``` python
    import re

    SentsExtractor().extract("What's new\n\nFaster import\nand fewer errors\n\nThanks!")
    SentsExtractor(tokenizer=re.compile(r", ")).extract("Don't have 100 dollars, have 100 friends")
    ```

=== "Result"

    ```
    ("What's new", 'Faster import\nand fewer errors', 'Thanks!')
    ("Don't have 100 dollars", 'have 100 friends')
    ```

## Paragraphs { #split_paragraphs }

--8<-- "extractors/sentences.md:split_paragraphs"

In enTS the function is imported from `ents.extractors`.

=== "Code"

    ``` python
    from ents.extractors import split_paragraphs

    split_paragraphs("Chapter I\n\nIt was a dark night.\nIt rained.\n\n* * *\n\nMorning came.")
    ```

=== "Result"

    ```
    ['Chapter I', 'It was a dark night.\nIt rained.', '* * *', 'Morning came.']
    ```

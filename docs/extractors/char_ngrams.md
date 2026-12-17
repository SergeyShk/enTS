# Character N-gram extraction

``` {.python .signature}
CharNgramsExtractor(*, n=2, lowercase=False, within_words=False, tokenizer=None)
```

--8<-- "extractors/char_ngrams.md:CharNgramsExtractor"

The class extends the `CharNgramsExtractor` of the [anyTS](https://sergeyshk.github.io/anyTS/extractors/char_ngrams/) core with the hook of English: its default word tokenizer for `within_words`, the method `tokenize(text)`, is the default tokenizer of [`WordsExtractor`](words.md), the tokens of the segmenter [anySeg](https://github.com/SergeyShk/anySeg) (`ents.utils.iter_tokens`).

=== "Code"

    ``` python
    from ents import CharNgramsExtractor

    text = "The cat slept  on the sill, and the dog - on the floor."

    ce = CharNgramsExtractor(n=3, lowercase=True)
    ce.extract(text)[:6]
    CharNgramsExtractor().extract(text)[:8]
    CharNgramsExtractor(n=4, lowercase=True, within_words=True).extract(text)
    ```

=== "Result"

    ```
    ('the', 'he ', 'e c', ' ca', 'cat', 'at ')
    ('Th', 'he', 'e ', ' c', 'ca', 'at', 't ', ' s')
    ('slep', 'lept', 'sill', 'floo', 'loor')
    ```

## Parameters

--8<-- "extractors/char_ngrams.md:CharNgramsExtractor-parameters"

## Methods

--8<-- "extractors/char_ngrams.md:CharNgramsExtractor-extract"

--8<-- "extractors/char_ngrams.md:CharNgramsExtractor-get_most_common"

=== "Code"

    ``` python
    ce.get_most_common(top_n=2)
    ```

=== "Result"

    ```
    [('the', 4), ('he ', 4)]
    ```

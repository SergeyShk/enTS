# Sentence lengths

``` {.python .signature}
sentence_lengths_plot(source, *, window=10, inset=True, ax=None, labels=None, sents_extractor=None, words_extractor=None)
```

--8<-- "visualizers/sentences.md:sentence_lengths_plot"

The functions are those of the [anyTS](https://sergeyshk.github.io/anyTS/visualizers/sentences/) core; the lengths are those of [`sentence_lengths`](#sentence_lengths). The default labels are those of `VISUALIZER_LABELS` in `anyts.constants`; `labels` replaces any of them.

The first 2000 words of *A Tale of Two Cities* by Dickens from the [collection of literature](../datasets/englishliterature.md):

``` python
from ents.corpus import split_windows
from ents.datasets import EnglishLiterature
from ents.visualizers import sentence_lengths_plot

el = EnglishLiterature()
el.download()
text = next(el.get_texts(title="A Tale of Two Cities"))
sentence_lengths_plot(split_windows(text, window=2000)[0])
```

![Sentence lengths](../img/sentences.png){: .center }

After the four lines of the headings comes the opening sentence of 119 words, *It was the best of times, it was the worst of times*; the longest, of 223 words, lists the crimes of the year. The average falls with the talk on the Dover road in the second chapter.

## Parameters

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `source` | `str` / `Document` / `Iterable[int]` | - | Text or Document object or lengths of the sentences (a list, a numpy array, a Series) |
| `window` | `int` | `10` | Window of the moving average in sentences |
| `inset` | `bool` | `True` | Show the inset with the histogram |
| `ax` | `Axes` | `None` | Axes for the plot |
| `labels` | `dict[str, str]` | `None` | Labels over the defaults: `title`, `xlabel`, `ylabel`, `length` (the curve), `average` (a format string with `window`), `distribution` (the inset) |
| `sents_extractor` | `SentsExtractor` | `None` | Extractor of the sentences of a string, used in place of those of the document |
| `words_extractor` | `WordsExtractor` | `None` | Extractor of the words of a sentence of a string, used in place of those of the document |

The source and the extractors raise the errors of `sentence_lengths`, and no sentences raise `SourceError`; a `window` that is not an integer of at least one, labels that `merge_labels` refuses and an `ax` that is not a matplotlib `Axes` raise `ParameterError`.

## Lengths of the sentences { #sentence_lengths }

``` {.python .signature}
sentence_lengths(source, *, sents_extractor=None, words_extractor=None)
```

The lengths of the sentences in words, in order: the sentences of the document of a string or a `Document` (the segmenter [anySeg](https://github.com/SergeyShk/anySeg)) and their words with a letter or a digit; with `sents_extractor` or `words_extractor` a string is split by the extractors, the English [`SentsExtractor`](../extractors/sentences.md) and [`WordsExtractor`](../extractors/words.md) for the one not given, while a `Document` keeps its own. Sentences without words are skipped. Ready lengths (non-negative integers in a sequence or an iterator) are used as they are. The arguments are those of `sentence_lengths_plot`.

Raises:

- `SourceTypeError` - an object that is not a string, a `Document`, a sequence or an iterator, a table, a set, a mapping, bytes, a length that is not an integer, an extractor of another type;
- `SourceError` - a negative length.

=== "Code"

    ``` python
    from ents.visualizers import sentence_lengths

    text = (
        "The cat was at the window. It watched the birds, but the birds flew away. "
        "Asleep? Tomorrow it will be at the window again, and it will watch the birds "
        "until they fly away. Dr. Smith says that cats sleep for about fifteen hours a day."
    )
    sentence_lengths(text)
    sentence_lengths('"Are you coming?" she asked. "Yes."')
    ```

=== "Result"

    ```
    [6, 9, 1, 18, 12]
    [5, 1]
    ```

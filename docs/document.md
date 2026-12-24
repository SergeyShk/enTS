# Document parse

The classes read a text through a document of [anySeg](https://sergeyshk.github.io/anySeg/document/): its tokens, the words of the tokens, the sentences and the paragraphs. `parse_document` gives the words of a document their morphology and syntax, `lemmatize` gives the lemma of a word apart from a text.

## Parsing a document { #parse_document }

``` {.python .signature}
parse_document(source)
```

The document of a text with the lemmas, the parts of speech and the features of [enMorph](https://sergeyshk.github.io/enMorph/) in the context of the sentence and the dependency tree of [enSyntax](https://sergeyshk.github.io/enSyntax/), in the annotation of [Universal Dependencies](https://universaldependencies.org/). A contraction is one token of several words (`didn't` - `did`, `n't`), and every word has an analysis of its own. A `Document` with a dependency parse, such as one of a treebank read by `anyseg.read_conllu`, is returned as it is; one without it is parsed as a copy, whose lemmas, parts of speech and features are those of enMorph too, and the copy of the last such `Document` is kept, so that one document is parsed once.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `source` | `str` / `Document` | - | Data source |

Raises:

- `SourceTypeError` - a source that is neither a string nor a `Document`.

=== "Code"

    ``` python
    from ents import parse_document

    document = parse_document("She didn't sleep.")
    [(word.form, word.lemma, word.upos, word.head, word.deprel) for word in document.words]
    [token.text for token in document.tokens]
    ```

=== "Result"

    ```
    [('She', 'she', 'PRON', 4, 'nsubj'),
     ('did', 'do', 'AUX', 4, 'aux'),
     ("n't", 'not', 'PART', 4, 'advmod'),
     ('sleep', 'sleep', 'VERB', 0, 'root'),
     ('.', '.', 'PUNCT', 4, 'punct')]
    ['She', "didn't", 'sleep', '.']
    ```

## Dependency tree { #get_tree }

``` {.python .signature}
get_tree(document)
```

The dependency tree of a parsed document, such as one of `parse_document`: its words, linked by their heads, and its sentences, a `Tree` of the [anyTS core](https://sergeyshk.github.io/anyTS/document/#get_tree). An empty document has an empty tree.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `document` | `Document` | - | Document with a dependency parse |

Raises:

- `SourceTypeError` - a value that is not a `Document`;
- `SourceError` - a document with words but without a dependency parse.

=== "Code"

    ``` python
    from ents.utils import get_tree

    tree = get_tree(document)
    [(word.form, word.head and word.head.form, len(word.children)) for word in tree.words]
    ```

=== "Result"

    ```
    [('She', 'sleep', 0),
     ('did', 'sleep', 0),
     ("n't", 'sleep', 0),
     ('sleep', None, 4),
     ('.', 'sleep', 0)]
    ```

## Lemma of a word { #lemmatize }

``` {.python .signature}
lemmatize(word, *, pos='')
```

The lemma of a word taken apart from its sentence, by the first analysis of enMorph with the given part of speech, or by the first one of all without the part of speech or such an analysis; a noun in -s that enMorph reads as a plural and as a lemma alike takes the singular (`roads` - `road`). A contraction and a possessive have the lemma of their first word: `don't` - `do`, `I'm` - `I`, `Mary's` - `Mary`. A proper noun keeps its capital, and a word without analyses is its own lemma. The function is imported from `ents.utils`.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `word` | `str` | - | Word form |
| `pos` | `str` | `""` | Part of speech of Universal Dependencies |

Raises:

- `SourceTypeError` - a word that is not a string.

=== "Code"

    ``` python
    from ents.utils import lemmatize

    lemmatize("children"), lemmatize("don't"), lemmatize("London")
    lemmatize("leaves"), lemmatize("leaves", pos="NOUN")
    ```

=== "Result"

    ```
    ('child', 'do', 'London')
    ('leave', 'leaf')
    ```

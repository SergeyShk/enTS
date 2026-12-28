# Exceptions and logging

## Exceptions

enTS raises the exceptions of the [anyTS](https://sergeyshk.github.io/anyTS/exceptions/) core, available from `ents` and from `ents.exceptions` under the same names; its base class `EntsError` is the `AnyTSError` of the core, and a traceback shows the class of the core, such as `anyts.exceptions.SourceTypeError`.

--8<-- "exceptions.md:exceptions"

=== "Code"

    ``` python
    from ents import EntsError, ParameterError, WordsExtractor

    try:
        WordsExtractor(ngram_range=(2, 1))
    except ParameterError as e:
        print(e)

    try:
        WordsExtractor(tokenizer=42).extract("The cat sleeps.")
    except EntsError as e:
        print(type(e).__name__)
    ```

=== "Result"

    ```
    The lower N-gram bound is greater than the upper
    SourceTypeError
    ```

## Logging

The anyTS core writes messages about downloading and extracting the datasets (`download()`) to the `anyts` logger at the `INFO` level. They are silent by default; to see them, configure logging in the application:

``` {.python .fragment}
import logging

from ents.datasets import OneStopEnglish

logging.basicConfig(level=logging.INFO, format="%(name)s: %(message)s")
OneStopEnglish(data_dir="/tmp/ents_data").download()
```

# The Space runs on the ZeroGPU hardware, which starts with a GPU function of the package spaces
try:
    import spaces
except ImportError:
    spaces = None

import threading
from collections import Counter
from collections.abc import Callable
from functools import lru_cache
from importlib.metadata import version
from io import BytesIO
from math import isfinite

import gradio as gr
import matplotlib
import matplotlib.pyplot as plt
import pandas as pd
from anyseg import Document
from anyts.constants import COMPLEX_SYL_FACTOR
from PIL import Image

from ents import (
    BasicStats,
    CohesionStats,
    DiversityStats,
    LexicalStats,
    MorphStats,
    PhonStats,
    ReadabilityStats,
    StyleStats,
    SyntaxStats,
    VerseStats,
    WordsExtractor,
    parse_document,
)
from ents.constants import (
    COHESION_STATS_DESC,
    HIGHLIGHT_DEFAULT_LAYERS,
    HIGHLIGHT_LAYER_GROUPS,
    HIGHLIGHT_LAYERS_DESC,
    LEXICAL_STATS_DESC,
    MORPHOLOGY_MARKERS_DESC,
    MORPHOLOGY_STATS_DESC,
    READABILITY_STATS_DESC,
    STYLE_STATS_DESC,
    SYNTAX_STATS_DESC,
    VERSE_STATS_DESC,
)
from ents.corpus import collocations, keyness
from ents.datasets import FreqDict
from ents.exceptions import SourceError
from ents.style_stats import is_stopword
from ents.visualizers import highlight, sentence_lengths_plot, zipf

matplotlib.use("Agg")

MAX_CHARS = 20_000
ZIPF_WORDS = 100
SENTENCES_MIN = 5
SENTENCES_WINDOW = 3
ZIPF_MIN_WORDS = 100
KEYWORDS_TOP_N = 15
COLLOCATION_WINDOW = 3
VERSE_MAX_LINES = 40
VERSE_PATTERN_WIDTH = 24
VERSE_NOTE = (
    "The stresses come from the CMU Pronouncing Dictionary and are fitted to the meter; the "
    "pattern of a line is `-` for an unstressed syllable and `+` for a stressed one, the letter "
    "is its rhyme group, a hyphen an unrhymed line. Paste a poem line by line: a single line or a "
    "short phrase has no meter."
)
NO_WORDS_NOTE = "*The text has no English words.*"
KEYWORDS_NOTE = (
    "Keywords are the words noticeably more frequent in the text than in the frequency "
    "dictionary of Google Books Ngram, as lemmas without the stopwords (G² - significance, "
    "Log Ratio - the binary logarithm of how many times more frequent). Collocations are pairs "
    "of content lemmas within three words of each other met at least twice, by logDice; a short "
    "text may have none."
)
POS_NAMES = MORPHOLOGY_STATS_DESC["pos"]["values"]
EXAMPLES = {
    "Tale": (
        "Once upon a time there was a farmer who had a very special goose. Every morning the "
        "goose laid a golden egg. The farmer sold the eggs at the village market and little by "
        "little he grew rich. But one day he thought, “If this goose lays golden eggs, there must "
        "be a treasure inside her.” He took a knife, killed the goose and cut her open. There was "
        "nothing inside. So the farmer lost his goose and all her golden eggs, because he wanted "
        "to have everything at once."
    ),
    "Sonnet": (
        "Shall I compare thee to a summer’s day?\n"
        "Thou art more lovely and more temperate:\n"
        "Rough winds do shake the darling buds of May,\n"
        "And summer’s lease hath all too short a date:\n\n"
        "Sometime too hot the eye of heaven shines,\n"
        "And often is his gold complexion dimm’d;\n"
        "And every fair from fair sometime declines,\n"
        "By chance or nature’s changing course untrimm’d;\n\n"
        "But thy eternal summer shall not fade\n"
        "Nor lose possession of that fair thou owest;\n"
        "Nor shall Death brag thou wander’st in his shade,\n"
        "When in eternal lines to time thou growest:\n\n"
        "So long as men can breathe or eyes can see,\n"
        "So long lives this and this gives life to thee."
    ),
    "News": (
        "The city council approved a plan yesterday to renovate the courtyards of the old "
        "districts next year. According to the document, the entrances and the playgrounds of the "
        "neighborhoods built before 1980 will be repaired first, and the applications that "
        "residents send through the council’s website will be reviewed within a month. The cost is "
        "put at two hundred million dollars, and the contractors will be chosen by public tender "
        "in March.\n\n"
        "The plan will run for three years. Forty courtyards will be repaired in the first year, "
        "sixty in the second and all the others in the third. Residents will be able to follow "
        "the work on a map that will appear on the city’s website in the spring, with the "
        "addresses, the deadlines and the contractors. The press office said that the courtyards "
        "were picked by the age of the buildings, the state of the pavement and the number of "
        "complaints. The councilors backed the plan unanimously, but they asked for a report "
        "every quarter and not once a year, as the mayor’s office had proposed."
    ),
    "Science": (
        "Thesauri are a special class of lexicographic resources with two distinctive features: "
        "they cover all the meanings of the vocabulary of a language or of one of its domains, "
        "and they arrange these meanings by subject. Unlike formal ontologies, thesauri describe "
        "lexical meaning: they establish relations not only between the meanings and the words "
        "that express them, but also between the meanings themselves, recording a variety of "
        "semantic relations within the dictionary.\n\n"
        "Constructing a thesaurus involves delimiting the concepts of a domain, establishing "
        "relations of synonymy, hyponymy and association between them, and assigning to each "
        "concept a set of textual entries, that is, the words and the expressions that denote it "
        "in texts. The resulting structure is used to expand queries in information retrieval and to "
        "classify documents automatically. It also helps to resolve lexical ambiguity, since it "
        "relates different formulations to the same meaning."
    ),
    "Officialese": (
        "The draft policy was approved by the committee without discussion. An analysis of the "
        "efficiency of the use of public resources was carried out in accordance with the "
        "provisions of the regulation. With regard to the allocation of responsibilities, the "
        "representatives of the regional offices were unable to reach an agreement, due to the "
        "fact that each of them gave preference to its own interpretation of the terms of the "
        "agreement. At this point in time the decision has been postponed until further notice."
        "\n\n"
        "As a result of the meeting, a decision was made to conduct additional consultations with "
        "the participation of all relevant stakeholders for the purpose of the development of a "
        "common position on the issue of the distribution of powers. Responsibility for the "
        "organization of the consultations and for the preparation of the final report was "
        "assigned to the secretariat, which shall give consideration to the comments received in "
        "the course of the discussion prior to the submission of the document for approval."
    ),
}

DEFAULT_LAYERS = list(HIGHLIGHT_DEFAULT_LAYERS)
DEFAULT_GROUP_LAYERS = [
    [layer for layer in group if layer in HIGHLIGHT_DEFAULT_LAYERS]
    for group in HIGHLIGHT_LAYER_GROUPS.values()
]
freq_dict = FreqDict()
if not freq_dict.filepath:
    try:
        freq_dict.download()
    except (RuntimeError, OSError) as error:
        print(f"The frequency dictionary is not available: {error}")
plot_lock = threading.Lock()

if spaces is not None:

    @spaces.GPU
    def gpu_placeholder() -> None:
        """ZeroGPU starts a Space only with a GPU function; the demo computes on the CPU"""


@lru_cache(maxsize=32)
def parse(text: str) -> Document:
    return parse_document(text)


def format_value(value: float | int | str | None) -> str:
    if value is None:
        return "-"
    if isinstance(value, float):
        return f"{value:.2f}" if isfinite(value) else "-"
    return str(value)


def stats_table(
    stats: dict[str, float],
    desc: dict[str, str],
    describe: Callable[[str], str | None] | None = None,
) -> pd.DataFrame:
    keys = [key for key in desc if key in stats]
    if describe is None:
        rows = [(desc[key], format_value(stats[key])) for key in keys]
        return pd.DataFrame(rows, columns=["Metric", "Value"])
    rows_read = [(desc[key], format_value(stats[key]), describe(key) or "-") for key in keys]
    return pd.DataFrame(rows_read, columns=["Metric", "Value", "Reading"])


def format_reading_time(minutes: float) -> str:
    if minutes < 1:
        return "less than a minute"
    total = round(minutes)
    if total < 60:
        return f"{total} min"
    return f"{total // 60} h {total % 60} min"


def readability_summary(rs: ReadabilityStats) -> str:
    grade = rs.describe_grade()
    return (
        f"### {grade[:1].upper()}{grade[1:]}\n\n"
        f"Consensus grade - **{rs.consensus_grade:.1f}**, "
        f"Flesch reading ease - **{rs.flesch_reading_ease:.0f}** "
        f"({rs.describe('flesch_reading_ease')}), "
        f"reading time - **{format_reading_time(rs.reading_time)}**."
    )


def lexical_table(ls: LexicalStats) -> pd.DataFrame:
    if freq_dict.filepath:
        return stats_table(ls.get_stats(), LEXICAL_STATS_DESC)
    own = {
        key: getattr(ls, key)
        for key in LEXICAL_STATS_DESC
        if key.startswith("p_") or key == "lexical_density"
    }
    return stats_table(own, LEXICAL_STATS_DESC)


def keywords_table(forms: tuple[str, ...]) -> pd.DataFrame:
    columns = [
        "Lemma",
        "In the text",
        "ipm in the text",
        "ipm in the dictionary",
        "G²",
        "Log Ratio",
    ]
    if not freq_dict.filepath or not forms:
        return pd.DataFrame(columns=columns)
    try:
        found = keyness(forms, freq_dict, min_freq=2)
    except SourceError:
        # No word of the text is made of the letters of the dictionary
        return pd.DataFrame(columns=columns)
    keywords = [keyword for keyword in found if not is_stopword(keyword.word)][:KEYWORDS_TOP_N]
    return pd.DataFrame(
        [
            (
                keyword.word,
                keyword.freq_target,
                round(keyword.ipm_target),
                round(keyword.ipm_reference, 1),
                round(keyword.g2, 1),
                round(keyword.log_ratio, 2),
            )
            for keyword in keywords
        ],
        columns=columns,
    )


def collocations_table(lemmas: tuple[str, ...]) -> pd.DataFrame:
    found = [
        collocation
        for collocation in collocations(lemmas, window=COLLOCATION_WINDOW, min_freq=2)
        if not is_stopword(collocation.left) and not is_stopword(collocation.right)
    ]
    return pd.DataFrame(
        [
            (
                f"{collocation.left} … {collocation.right}",
                collocation.freq_pair,
                round(collocation.score, 2),
            )
            for collocation in found[:KEYWORDS_TOP_N]
        ],
        columns=["Pair", "Together", "logDice"],
    )


def verse_tables(doc: Document) -> tuple[pd.DataFrame, str]:
    vs = VerseStats(doc)
    if not vs.n_lines:
        return stats_table(vs.get_stats(), VERSE_STATS_DESC), NO_WORDS_NOTE
    accented = [line for stanza in vs.accentuate().split("\n\n") for line in stanza.split("\n")]
    letters = [letter for scheme in vs.rhyme_schemes for letter in scheme]
    rows = []
    for pattern, letter, line in zip(vs.patterns, letters, accented, strict=True):
        if len(pattern) > VERSE_PATTERN_WIDTH:
            pattern = pattern[: VERSE_PATTERN_WIDTH - 1] + "…"
        rows.append(f"{pattern:<{VERSE_PATTERN_WIDTH}} {letter} {line}")
    if len(rows) > VERSE_MAX_LINES:
        rows = [*rows[:VERSE_MAX_LINES], f"… {len(rows) - VERSE_MAX_LINES} more lines"]
    return stats_table(vs.get_stats(), VERSE_STATS_DESC), "```\n" + "\n".join(rows) + "\n```"


def morph_tables(ms: MorphStats) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    stats = ms.get_stats(filter_none=True)
    pos = sorted(stats["pos"].items(), key=lambda item: -item[1])
    pos_table = pd.DataFrame(
        [(POS_NAMES.get(tag, tag), count) for tag, count in pos],
        columns=["Part of speech", "Words"],
    )
    rows = []
    for category, counts in stats.items():
        if category == "pos":
            continue
        desc = MORPHOLOGY_STATS_DESC[category]
        for value, count in sorted(counts.items(), key=lambda item: -item[1]):
            rows.append((desc["name"], desc["values"].get(value, value), count))
    features = pd.DataFrame(rows, columns=["Feature", "Value", "Words"])
    return pos_table, features, stats_table(ms.get_markers(), MORPHOLOGY_MARKERS_DESC)


def figure_image(fig: plt.Figure) -> Image.Image:
    buffer = BytesIO()
    fig.tight_layout()
    fig.savefig(buffer, format="png", dpi=150)
    plt.close(fig)
    buffer.seek(0)
    return Image.open(buffer)


def zipf_image(lemmas: tuple[str, ...]) -> Image.Image:
    counter = Counter(lemma for lemma in lemmas if not is_stopword(lemma))
    with plot_lock:
        fig, ax = plt.subplots(figsize=(7, 4.5))
        zipf(
            counter,
            top_n=min(ZIPF_WORDS, len(counter)),
            n_labels=6,
            show_theory=True,
            alpha=1.1,
            show_fit=True,
            ax=ax,
        )
        return figure_image(fig)


def sentences_image(doc: Document) -> Image.Image:
    with plot_lock:
        fig, ax = plt.subplots(figsize=(7, 3.5))
        sentence_lengths_plot(doc, window=SENTENCES_WINDOW, ax=ax)
        return figure_image(fig)


def render_highlight(doc: Document, layers: list[str]) -> str:
    # The complex words of the tables, not those of the highlight by default
    return highlight(doc, layers=layers, complex_syl_factor=COMPLEX_SYL_FACTOR).to_html()


def compute(text: str, layers: list[str]) -> dict:
    text = text.strip()[:MAX_CHARS]
    if not text:
        raise ValueError("Paste a text to analyze")
    doc = parse(text)
    bs = BasicStats(doc)
    rs = ReadabilityStats(doc)
    ds = DiversityStats(doc)
    ms = MorphStats(doc)
    ss = StyleStats(doc)
    ps = PhonStats(doc)
    xs = SyntaxStats(doc)
    cs = CohesionStats(doc)
    ls = LexicalStats(doc, freq_dict=freq_dict)
    forms = WordsExtractor(filter_nums=True).extract(text)
    lemmas = WordsExtractor(use_lexemes=True, lowercase=True, filter_nums=True).extract(text)
    pos_table, morph_table, markers_table = morph_tables(ms)
    verse_table, verse_lines = verse_tables(doc)
    basic = {key: value for key, value in bs.get_stats().items() if key in BasicStats.stats_desc}
    enough_words = bs.n_words >= ZIPF_MIN_WORDS
    enough_sents = bs.n_sents >= SENTENCES_MIN
    return {
        "text": text,
        "highlight": render_highlight(doc, layers),
        # Without syllables (another alphabet) the formulas give a grade of empty words
        "summary": readability_summary(rs) if bs.n_syllables else NO_WORDS_NOTE,
        "readability": stats_table(rs.get_stats(), READABILITY_STATS_DESC, rs.describe),
        "readable": bool(bs.n_syllables),
        "diversity": stats_table(ds.get_stats(), DiversityStats.stats_desc),
        "pos": pos_table,
        "morph": morph_table,
        "markers": markers_table,
        "syntax": stats_table(xs.get_stats(), SYNTAX_STATS_DESC, xs.describe),
        "cohesion": stats_table(cs.get_stats(), COHESION_STATS_DESC),
        "lexical": lexical_table(ls),
        "style": stats_table(ss.get_stats(), STYLE_STATS_DESC, ss.describe),
        "phon": stats_table(ps.get_stats(), PhonStats.stats_desc),
        "verse": verse_table,
        "verse_lines": verse_lines,
        "basic": stats_table(basic, BasicStats.stats_desc),
        "keywords": keywords_table(forms),
        "collocations": collocations_table(lemmas),
        "zipf": zipf_image(lemmas) if enough_words else None,
        "enough_words": enough_words,
        "sentences": sentences_image(doc) if enough_sents else None,
        "enough_sents": enough_sents,
    }


def analyze(text: str, *groups: list[str]):
    try:
        result = compute(text, [layer for group in groups for layer in group])
    except ValueError as error:
        raise gr.Error(str(error)) from error
    return (
        result["text"],
        result["highlight"],
        result["summary"],
        gr.Dataframe(value=result["readability"], visible=result["readable"]),
        gr.Markdown(visible=not result["readable"]),
        result["diversity"],
        result["pos"],
        result["morph"],
        result["markers"],
        result["syntax"],
        result["cohesion"],
        result["lexical"],
        result["style"],
        result["phon"],
        result["verse"],
        result["verse_lines"],
        result["basic"],
        result["keywords"],
        result["collocations"],
        gr.Image(value=result["zipf"], visible=result["enough_words"]),
        gr.Markdown(visible=not result["enough_words"]),
        gr.Image(value=result["sentences"], visible=result["enough_sents"]),
    )


def rerender(text: str | None, *groups: list[str]) -> str:
    if not text:
        return ""
    return render_highlight(parse(text), [layer for group in groups for layer in group])


HEADER = """
# enTS - statistics of English texts

Paste a text in English and get its readability with the school stage and the age of the reader,
lexical diversity, the morphological and syntactic profile, cohesion, word frequency, the SEO
metrics of style, phonostatistics, the meter and rhyme of verse, keywords and collocations, and the
highlighting of the fragments these numbers come from.
[GitHub](https://github.com/SergeyShk/enTS) · [Documentation](https://sergeyshk.github.io/enTS/) ·
[PyPI](https://pypi.org/project/pyents/)
"""
FOOTER = (
    f"enTS {version('pyents')} · anyTS {version('anyts')} · anySeg {version('anyseg')} · "
    f"enMorph {version('enmorph')} · enSyntax {version('ensyntax')}"
)
CSS = """
.ents-highlight { font-size: 1.05em; }
.stats { --font-mono: var(--font); }
#text-input, #text-input > label { display: flex; flex-direction: column; }
#text-input > label, #text-input .input-container { flex: 1 1 auto; }
#text-input .input-container { align-items: stretch; }
"""

INITIAL = compute(EXAMPLES["News"], DEFAULT_LAYERS)

with gr.Blocks(title="enTS") as demo:
    gr.Markdown(HEADER)
    text_state = gr.State(INITIAL["text"])
    highlight_output = gr.HTML(
        INITIAL["highlight"], label="Highlighting", container=True, padding=True, render=False
    )
    summary_output = gr.Markdown(INITIAL["summary"], render=False)
    readability_note = gr.Markdown(NO_WORDS_NOTE, visible=not INITIAL["readable"], render=False)
    tables = {
        name: gr.Dataframe(INITIAL[name], interactive=False, elem_classes="stats", render=False)
        for name in (
            "readability",
            "diversity",
            "morph",
            "markers",
            "syntax",
            "cohesion",
            "lexical",
            "style",
            "phon",
            "verse",
            "basic",
            "keywords",
            "collocations",
        )
    }
    verse_lines_output = gr.Markdown(INITIAL["verse_lines"], render=False)
    pos_output = gr.BarPlot(
        INITIAL["pos"],
        x="Part of speech",
        y="Words",
        sort="-y",
        x_label_angle=-30,
        height=300,
        container=False,
        render=False,
    )
    zipf_output = gr.Image(
        INITIAL["zipf"],
        label="Zipf's law",
        show_label=False,
        interactive=False,
        visible=INITIAL["enough_words"],
        render=False,
    )
    zipf_note = gr.Markdown(
        f"*The plot of Zipf's law is drawn for texts of {ZIPF_MIN_WORDS} words and more.*",
        visible=not INITIAL["enough_words"],
        render=False,
    )
    sentences_output = gr.Image(
        INITIAL["sentences"],
        label="Sentence lengths",
        show_label=False,
        interactive=False,
        visible=INITIAL["enough_sents"],
        render=False,
    )
    outputs = [
        text_state,
        highlight_output,
        summary_output,
        tables["readability"],
        readability_note,
        tables["diversity"],
        pos_output,
        tables["morph"],
        tables["markers"],
        tables["syntax"],
        tables["cohesion"],
        tables["lexical"],
        tables["style"],
        tables["phon"],
        tables["verse"],
        verse_lines_output,
        tables["basic"],
        tables["keywords"],
        tables["collocations"],
        zipf_output,
        zipf_note,
        sentences_output,
    ]

    with gr.Row(equal_height=True):
        with gr.Column(scale=1):
            text_input = gr.Textbox(
                INITIAL["text"],
                lines=9,
                max_lines=9,
                max_length=MAX_CHARS,
                label=f"Text in English, up to {MAX_CHARS:,} characters",
                elem_id="text-input",
                placeholder="Paste a text",
            )
        with gr.Column(scale=1):
            layer_inputs = [
                gr.CheckboxGroup(
                    choices=[(HIGHLIGHT_LAYERS_DESC[layer], layer) for layer in group],
                    value=[layer for layer in group if layer in HIGHLIGHT_DEFAULT_LAYERS],
                    label=f"Highlighting: {name.lower()}",
                )
                for name, group in HIGHLIGHT_LAYER_GROUPS.items()
            ]
            analyze_button = gr.Button("Analyze", variant="primary")
    gr.Examples(
        examples=[[text, *DEFAULT_GROUP_LAYERS] for text in EXAMPLES.values()],
        example_labels=list(EXAMPLES),
        inputs=[text_input, *layer_inputs],
        outputs=outputs,
        fn=analyze,
        run_on_click=True,
        cache_examples=False,
        label="Examples",
    )
    with gr.Row():
        with gr.Column():
            highlight_output.render()
            zipf_output.render()
            zipf_note.render()
            sentences_output.render()
        with gr.Column():
            summary_output.render()
            with gr.Tabs():
                with gr.Tab("Readability"):
                    tables["readability"].render()
                    readability_note.render()
                with gr.Tab("Diversity"):
                    tables["diversity"].render()
                with gr.Tab("Morphology"):
                    pos_output.render()
                    tables["morph"].render()
                    tables["markers"].render()
                with gr.Tab("Syntax"):
                    tables["syntax"].render()
                with gr.Tab("Cohesion"):
                    tables["cohesion"].render()
                with gr.Tab("Frequency"):
                    tables["lexical"].render()
                with gr.Tab("Style"):
                    tables["style"].render()
                with gr.Tab("Phonics"):
                    tables["phon"].render()
                with gr.Tab("Verse"):
                    gr.Markdown(VERSE_NOTE)
                    tables["verse"].render()
                    verse_lines_output.render()
                with gr.Tab("Basic"):
                    tables["basic"].render()
                with gr.Tab("Keywords"):
                    gr.Markdown(KEYWORDS_NOTE)
                    tables["keywords"].render()
                    tables["collocations"].render()
    gr.Markdown(FOOTER)

    for event in (analyze_button.click, text_input.submit):
        # Drawn again for the layers switched during the analysis
        event(analyze, inputs=[text_input, *layer_inputs], outputs=outputs).success(
            rerender, inputs=[text_state, *layer_inputs], outputs=[highlight_output]
        )
    for layer_input in layer_inputs:
        layer_input.change(
            rerender, inputs=[text_state, *layer_inputs], outputs=[highlight_output]
        )

if __name__ == "__main__":
    demo.launch(css=CSS)

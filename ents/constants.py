import os
from math import inf, nextafter
from pathlib import Path

import anyts.constants

# Default directory of the datasets: ENTS_DATA_DIR or ents_data next to the package
DEFAULT_DATA_DIR = (
    Path(os.environ["ENTS_DATA_DIR"]).expanduser().resolve()
    if os.environ.get("ENTS_DATA_DIR")
    else Path(__file__).parent.parent.resolve() / "ents_data"
)

# User-Agent header of the downloads of the datasets
USER_AGENT = "enTS"

# Word forms that carry no content: the closed classes of the grammar with their contracted
# forms, the adverbs that point, ask, negate, affirm or focus and the interjections
_STOPWORDS = {
    # Articles and the other determiners
    "a", "an", "the", "this", "that", "these", "those",
    "my", "your", "his", "her", "its", "our", "their", "whose",
    "some", "any", "no", "every", "each", "either", "neither", "all", "both", "half",
    "several", "many", "much", "more", "most", "few", "fewer", "fewest", "little", "less",
    "least", "other", "another", "such", "enough", "own", "same",
    # Pronouns: personal, reflexive, possessive, relative, interrogative and indefinite
    "i", "me", "myself", "mine", "you", "yourself", "yourselves", "yours",
    "he", "him", "himself", "she", "herself", "hers", "it", "itself",
    "we", "us", "ourselves", "ours", "they", "them", "themselves", "theirs",
    "one", "oneself", "who", "whom", "which", "what", "whoever", "whomever", "whichever",
    "whatever", "something", "anything", "nothing", "everything", "someone", "anyone",
    "everyone", "somebody", "anybody", "nobody", "everybody", "none",
    # Prepositions
    "about", "above", "across", "after", "against", "along", "amid", "among", "around",
    "as", "at", "before", "behind", "below", "beneath", "beside", "besides", "between",
    "beyond", "by", "despite", "down", "during", "except", "for", "from", "in", "inside",
    "into", "like", "near", "of", "off", "on", "onto", "out", "outside", "over",
    "per", "since", "through", "throughout", "till", "to", "toward", "towards", "under",
    "underneath", "until", "unto", "up", "upon", "via", "with", "within", "without",
    # Conjunctions
    "and", "but", "or", "nor", "so", "yet", "if", "unless", "because", "although", "though",
    "while", "whereas", "whether", "than", "once", "lest", "whenever", "wherever",
    # Auxiliary and modal verbs
    "be", "am", "is", "are", "was", "were", "been", "being",
    "have", "has", "had", "having", "do", "does", "did", "doing",
    "will", "would", "shall", "should", "can", "could", "may", "might", "must", "ought",
    # Adverbs that point, ask, negate, affirm or focus
    "here", "there", "where", "when", "why", "how", "then", "now", "thus", "hence",
    "not", "never", "yes", "indeed", "only", "just", "even", "also", "too", "very", "quite",
    "rather", "else", "ever", "somewhere", "anywhere", "everywhere", "elsewhere", "nowhere",
    # Interjections
    "ah", "aha", "alas", "bye", "eh", "goodbye", "hello", "hey", "hi", "hmm", "huh", "oh",
    "ooh", "oops", "ouch", "please", "uh", "um", "wow", "yeah", "yep",
    # Contracted forms
    "don't", "doesn't", "didn't", "isn't", "aren't", "wasn't", "weren't",
    "hasn't", "haven't", "hadn't", "won't", "wouldn't", "shan't", "shouldn't",
    "can't", "cannot", "couldn't", "mightn't", "mustn't", "needn't", "oughtn't",
    "i'm", "i've", "i'll", "i'd", "you're", "you've", "you'll", "you'd",
    "he's", "he'll", "he'd", "she's", "she'll", "she'd", "it's", "it'll", "it'd",
    "we're", "we've", "we'll", "we'd", "they're", "they've", "they'll", "they'd",
    "that's", "that'll", "there's", "here's", "what's", "who's", "where's", "when's",
    "why's", "how's", "let's", "ain't", "would've", "could've", "should've", "might've",
    "must've", "who'd", "who'll", "who've", "what'd", "what'll", "what're", "that'd", "there'd",
    "there'll", "one's", "someone's", "somebody's", "anyone's", "anybody's", "everyone's",
    "everybody's", "nobody's",
}  # fmt: skip
STOPWORDS = frozenset(_STOPWORDS | {word.replace("'", "’") for word in _STOPWORDS})


# The formulas of the core without Legibilidad µ and the English ones of its unadapted formulas
_READABILITY_FORMULAS = (
    "flesch_reading_ease",
    "flesch_kincaid_grade",
    "coleman_liau_index",
    "automated_readability_index",
    "smog_index",
    "gunning_fog_index",
    "forcast",
    "linsear_write",
    "powers_sumner_kearl",
    "eflaw",
    "strain_index",
    "elf",
    "wheeler_smith",
    "dale_chall",
    "spache",
    "p_unfamiliar_3000",
    "p_unfamiliar_769",
    "lix",
    "rix",
)
_FORMULAS_DESC = {
    **anyts.constants.READABILITY_STATS_DESC,
    **anyts.constants.UNADAPTED_READABILITY_STATS_DESC,
    "dale_chall": "Dale-Chall score",
    "spache": "Spache grade",
    "p_unfamiliar_3000": "Unfamiliar words (Dale 3000)",
    "p_unfamiliar_769": "Unfamiliar words (Dale 769)",
}
READABILITY_STATS_DESC = {
    stat: _FORMULAS_DESC[stat]
    for stat in (*_READABILITY_FORMULAS, "consensus_grade", "reading_time")
}
READABILITY_GRADE_STATS = (*anyts.constants.READABILITY_GRADE_STATS, "linsear_write")
UNADAPTED_READABILITY_STATS_DESC = {
    stat: desc
    for stat, desc in anyts.constants.UNADAPTED_READABILITY_STATS_DESC.items()
    if stat not in _READABILITY_FORMULAS
}

# The original coefficients and scales of the formulas, the school stages and the reading speeds
# are those of the core
READABILITY_PRESETS = anyts.constants.READABILITY_PRESETS
READING_EASE_GRADES = anyts.constants.READING_EASE_GRADES
READING_EASE_LEVELS = anyts.constants.READING_EASE_LEVELS
LIX_LEVELS = anyts.constants.LIX_LEVELS
RIX_LEVELS = anyts.constants.RIX_LEVELS
GRADE_AGE_LEVELS = anyts.constants.GRADE_AGE_LEVELS
POSTGRADUATE_LEVEL = anyts.constants.POSTGRADUATE_LEVEL
READING_SPEED_WPM = anyts.constants.READING_SPEED_WPM
READING_SPEED_NORMS = anyts.constants.READING_SPEED_NORMS

# Norms of the features of level_features by the genre and the first grade of a stage of
# GRADE_AGE_LEVELS: the quartiles (q1, q3) in the prose of 100 words and more that Appendix B of
# the Common Core State Standards (2010) gives to the readers of the grades, for the stages with
# 10 such texts and more
LEVEL_NORMS: dict[str, dict[int, dict[str, tuple[float, float]]]] = {
    "fiction": {
        1: {
            "words_per_sent": (8.5, 15.0),
            "letters_per_word": (3.82, 4.28),
            "p_smog_complex_words": (0.021, 0.05),
            "mtld": (55, 86),
            "consensus_grade": (4.0, 7.0),
        },
        9: {
            "words_per_sent": (14.2, 26.2),
            "letters_per_word": (4.2, 4.4),
            "p_smog_complex_words": (0.051, 0.105),
            "mtld": (79, 108),
            "consensus_grade": (6.0, 11.0),
        },
    },
    "informational": {
        1: {
            "words_per_sent": (8.8, 14.2),
            "letters_per_word": (3.99, 4.38),
            "p_smog_complex_words": (0.031, 0.094),
            "mtld": (51, 80),
            "consensus_grade": (4.5, 7.0),
        },
        6: {
            "words_per_sent": (16.9, 19.8),
            "letters_per_word": (4.28, 4.91),
            "p_smog_complex_words": (0.089, 0.153),
            "mtld": (57, 94),
            "consensus_grade": (8.8, 11.5),
        },
        9: {
            "words_per_sent": (18.3, 25.6),
            "letters_per_word": (4.39, 4.84),
            "p_smog_complex_words": (0.094, 0.168),
            "mtld": (59, 92),
            "consensus_grade": (9.0, 14.0),
        },
    },
}
LEVEL_NORMS_DESC = {
    "words_per_sent": "Words per sentence",
    "letters_per_word": "Letters per word",
    "p_smog_complex_words": "Share of words of three or more syllables",
    "mtld": "Lexical diversity MTLD",
    "consensus_grade": "Consensus grade",
}
LEVEL_NORM_BANDS = (
    "below the norm of the stage",
    "within the norm of the stage",
    "above the norm of the stage",
)

# Morphological features of the statistics, by the name of the statistic: the features of the
# core that the UD treebanks of English annotate
MORPHOLOGY_FEATURES = {
    stat: feature
    for stat, feature in anyts.constants.MORPH_FEATURES.items()
    if stat not in ("animacy", "aspect", "polite")
}
MORPHOLOGY_STATS_DESC: dict[str, dict[str, object]] = {
    stat: {"name": name, "values": anyts.constants.MORPH_VALUES_DESC[stat]}
    for stat, name in anyts.constants.MORPH_STATS_DESC.items()
    if stat == "pos" or stat in MORPHOLOGY_FEATURES
}
# English markers computed on top of the features, each a share of its own base
MORPHOLOGY_MARKERS_DESC = {
    "p_indicative": "Indicative among the finite forms",
    "p_imperative": "Imperative among the finite forms",
    "p_modal": "Modal verbs among the finite forms",
    "p_infinitive": "Infinitive among the verb forms",
    "p_gerund": "Gerund among the verb forms",
    "p_participle": "Participle among the verb forms",
    "p_passive_participles": "Passive participles among the verb forms",
    "p_be": "Forms of be among the verb forms",
    "p_contracted": "Contracted forms among the verb forms",
    "p_ly_adverbs": "Adverbs in -ly among the adverbs",
}
# Base of the share of every marker, the key of the words it is counted among
MORPHOLOGY_MARKERS_BASE = {
    "p_indicative": "finite_forms",
    "p_imperative": "finite_forms",
    "p_modal": "finite_forms",
    "p_infinitive": "verb_forms",
    "p_gerund": "verb_forms",
    "p_participle": "verb_forms",
    "p_passive_participles": "verb_forms",
    "p_be": "verb_forms",
    "p_contracted": "verb_forms",
    "p_ly_adverbs": "adverbs",
}
# The modal verbs, by lemma
MODAL_VERBS = frozenset(
    {"can", "could", "may", "might", "must", "ought", "shall", "should", "will", "would"}
)
# Adverbs in -ly that have the form of their adjective
FLAT_LY_ADVERBS = frozenset(
    {
        "only", "early", "likely", "unlikely", "hourly", "daily", "nightly", "weekly",
        "fortnightly", "monthly", "quarterly", "yearly",
    }
)  # fmt: skip

# Parts of speech of the function words: adpositions, conjunctions, particles, pronouns,
# determiners and interjections
FUNCTION_UD_POS = ("ADP", "CCONJ", "SCONJ", "PART", "PRON", "DET", "INTJ")

# Words of negation besides not (Polarity=Neg), recognized by their form
NEGATION_WORDS = frozenset(
    {"no", "never", "nobody", "nothing", "none", "noone", "nowhere", "neither"}
)
# Subordinating conjunctions that make a clause a parser attaches as coordinate a subordinate one
SUBORDINATING_MARKS = frozenset(
    {
        "after", "although", "as", "as if", "as though", "because", "before", "if", "in case",
        "in order that", "lest", "once", "since", "so that", "such that", "that", "though",
        "till", "unless", "until", "whereas", "whether", "while", "whilst",
    }
)  # fmt: skip
# Conjunctions before a participle: a form with -ing after another mark is a gerund
PARTICIPLE_MARKS = frozenset(
    {
        "although", "as if", "as though", "even if", "even though", "if", "once", "though",
        "unless", "until", "when", "whenever", "where", "whether", "while", "whilst",
    }
)  # fmt: skip
# Words that make one predicate with a to-infinitive, by lemma: the marginal modals, the
# semi-auxiliaries and the catenative verbs of Quirk et al. (1985), the verbs of a phase
INFINITIVE_PERIPHRASES = frozenset(
    {
        "dare", "have", "need", "ought", "use",
        "able", "about", "apt", "bound", "due", "go", "likely", "mean", "oblige", "suppose",
        "unable", "unlikely", "willing",
        "appear", "fail", "get", "happen", "manage", "seem", "tend", "turn out",
        "begin", "cease", "continue", "start",
    }
)  # fmt: skip
# Those of them that do so only in the passive (is meant to work)
PASSIVE_PERIPHRASES = frozenset({"mean", "oblige", "suppose"})
# Verbs of a phase, which make one predicate with a gerund (keep working)
GERUND_PERIPHRASIS_VERBS = frozenset(
    {"begin", "cease", "continue", "finish", "go", "keep", "quit", "resume", "start", "stop"}
)
# Verbs with little meaning of their own before a noun derived from a verb, by lemma, a phrasal
# verb with its particle (carry out an inspection)
LIGHT_VERBS = frozenset(
    {
        "carry out", "conduct", "do", "effect", "give", "make", "perform", "provide", "reach",
        "take", "undertake",
    }
)  # fmt: skip
# Nouns of the fixed expressions with their verbs (take place)
SPLIT_PREDICATE_NOUNS = {
    "account": ("take",),
    "advantage": ("take",),
    "agreement": ("come",),
    "attention": ("draw", "pay"),
    "birth": ("give",),
    "care": ("take",),
    "conclusion": ("come", "draw"),
    "consideration": ("take",),
    "conversation": ("have", "hold"),
    "decision": ("come",),
    "discussion": ("have", "hold"),
    "doubt": ("have",),
    "effect": ("have", "take"),
    "effort": ("make",),
    "emphasis": ("place", "put"),
    "end": ("put",),
    "impact": ("have",),
    "influence": ("exert", "have"),
    "knowledge": ("have",),
    "look": ("have",),
    "meeting": ("have", "hold"),
    "need": ("have",),
    "note": ("take",),
    "notice": ("take",),
    "part": ("take",),
    "place": ("take",),
    "preference": ("have",),
    "rise": ("give",),
    "talk": ("have",),
    "tendency": ("have",),
    "visit": ("pay",),
}
# Those of them that also follow their verb after a preposition (take into account)
SPLIT_PREDICATE_PREPOSITIONS = {
    "account": "into",
    "agreement": "to",
    "conclusion": "to",
    "consideration": "into",
    "decision": "to",
}
# Suffixes of the nouns derived from a verb
VERBAL_NOUN_SUFFIXES = ("tion", "sion", "ment", "ance", "ence")
# Nouns derived from a verb with another suffix or without one
VERBAL_NOUN_LEMMAS = frozenset(
    {
        "advice", "analysis", "answer", "appraisal", "approval", "arrival", "attack", "attempt",
        "belief", "betrayal", "call", "change", "check", "choice", "claim", "closure",
        "comparison", "complaint", "control", "copy", "damage", "delivery", "denial", "departure",
        "disclosure", "discovery", "dismissal", "disposal", "entry", "estimate", "failure",
        "growth", "guess", "harm", "help", "inquiry", "interview", "look", "loss", "meeting",
        "notice", "offer", "plan", "progress", "promise", "proof", "proposal", "purchase",
        "recovery", "referral", "refusal", "removal", "renewal", "reply", "request", "research",
        "response", "reversal", "review", "sale", "search", "seizure", "study", "summary",
        "support", "survey", "survival", "talk", "test", "transfer", "trial", "try",
        "understanding", "update", "use", "visit", "vote", "walk", "warning", "withdrawal", "work",
    }
)  # fmt: skip
# Frequent nouns with those suffixes that name no action
VERBAL_NOUN_EXCLUDED = frozenset(
    {
        "affection", "ambition", "ammunition", "auction", "aviation", "caution", "civilization",
        "coalition", "compassion", "federation", "insurrection", "procession",
        "commission", "education", "intersection", "organization", "profession",
        "condition", "constitution", "convention", "corporation", "destination", "discretion",
        "duration", "edition", "emotion", "equation", "exception", "faction", "fiction",
        "fraction", "function", "institution", "intuition", "jurisdiction", "lotion",
        "medication", "motion", "nation", "nutrition", "notion", "option", "petition",
        "population", "portion", "position", "potion", "proportion", "question", "reputation",
        "revolution", "section", "sensation", "situation", "station", "tradition", "vacation",
        "addition", "attention", "cognition", "generation", "information", "junction", "location",
        "vegetation", "vision",
        "dimension", "mansion", "mission", "occasion", "passion", "pension", "session",
        "television", "tension", "version",
        "apartment", "basement", "cement", "department", "document", "element", "environment",
        "equipment", "fragment", "garment", "government", "instrument", "ligament", "moment",
        "monument", "ornament", "parliament", "pavement", "regiment", "sediment", "segment",
        "sentiment", "supplement", "testament", "tournament", "unemployment",
        "abundance", "accordance", "ambulance", "appliance", "arrogance", "balance", "chance",
        "circumstance", "countenance", "dance",
        "distance", "elegance", "finance", "fragrance", "ignorance", "importance", "instance",
        "insurance", "relevance", "romance", "significance", "substance", "vengeance",
        "absence", "audience", "coincidence", "conference", "confidence", "conscience",
        "consequence", "convenience", "credence", "difference", "essence", "evidence", "excellence",
        "experience", "fence", "impatience", "independence", "indifference", "innocence", "intelligence", "patience",
        "negligence", "presence", "prevalence", "prominence", "residence", "science", "sentence", "sequence", "silence",
        "turbulence", "violence",
    }
)  # fmt: skip

_SYNTAX_STATS_DESC = anyts.constants.SYNTAX_STATS_DESC
# The statistics of the core with those of the English constructions after the related ones
_ENGLISH_SYNTAX_STATS_DESC = {
    "max_prep_chain_len": {
        "of_chains_per_sent": "Chains of of per sentence",
        "max_of_chain_len": "Maximum length of a chain of of",
        "noun_strings_per_sent": "Noun strings per sentence",
        "max_noun_string_len": "Maximum length of a noun string (nouns)",
    },
    "mean_participle_clause_len": {
        "gerund_clauses_per_sent": "Gerund clauses per sentence",
        "mean_gerund_clause_len": "Mean length of a gerund clause (words)",
    },
    "p_agentless_passive": {"get_passives_per_sent": "Passives with get per sentence"},
    "infinitives_per_sent": {
        "to_infinitives_per_sent": "Infinitives with to per sentence",
        "phrasal_verbs_per_sent": "Phrasal verbs per sentence",
    },
}
SYNTAX_STATS_DESC = {
    key: name
    for stat, desc in _SYNTAX_STATS_DESC.items()
    for key, name in ({stat: desc} | _ENGLISH_SYNTAX_STATS_DESC.get(stat, {})).items()
}

# Lists of familiar words by their size
DALE_LISTS = (3000, 769)
# British spellings of the words of the lists
BRITISH_FAMILIAR_WORDS = {
    "aeroplane": "airplane", "axe": "ax", "centre": "center", "colour": "color",
    "coloured": "colored", "cosy": "cozy", "defence": "defense", "favour": "favor",
    "favourite": "favorite", "grey": "gray", "harbour": "harbor", "honour": "honor",
    "neighbour": "neighbor", "neighbourhood": "neighborhood", "plough": "plow",
    "theatre": "theater", "tyre": "tire", "waggon": "wagon", "woollen": "woolen",
}  # fmt: skip
# Grades of the school by the score of the Dale-Chall formula
DALE_CHALL_LEVELS = (
    (10, "grade 16 and above, college graduate"),
    (9, "grades 13-15, college"),
    (8, "grades 11-12"),
    (7, "grades 9-10"),
    (6, "grades 7-8"),
    (5, "grades 5-6"),
    (0, "grade 4 and below"),
)
# Abbreviations of familiar words, without their periods: U.S., p.m., St. John
FAMILIAR_ABBREVIATIONS = frozenset({"am", "pm", "st", "uk", "us", "usa"})
# Common words of the names of organizations, documents and offices, no names by themselves,
# that enMorph knows best with a capital: Security Council, President, Central
TITLE_WORDS = frozenset(
    {
        "academy", "administrator", "admiral", "agency", "alliance", "assembly", "bishop", "bureau",
        "cardinal", "caucus", "census", "central", "chamber", "championship", "chancellor",
        "charter", "chronicle", "circuit", "civic", "coalition", "colonel", "commander",
        "commissioner", "commons", "confederation", "conference", "congress", "congressional",
        "congressman", "congressmen", "conservative", "constable", "constitution", "continental",
        "corp", "corporation", "corps", "council", "democratic", "emperor", "enterprise",
        "federation", "force", "gazette", "governor", "guardian", "guild", "herald", "imperial",
        "inc", "independence", "institute", "international", "justice", "league", "legion",
        "liberal", "lieutenant", "ltd", "marine", "metropolitan", "museum", "nation", "pope",
        "presidential", "president", "press", "prime", "professor", "progressive", "prophet",
        "register", "regiment", "renaissance", "revolution", "secretary", "senate", "senator",
        "sergeant", "sheriff", "sultan", "superior", "treasury", "tribune", "union", "urban",
        "vice",
    }
)  # fmt: skip

# Lexical sophistication: the statistics by the frequency dictionary and by the list of the most
# frequent lemmas, in the manner of TAALES
LEXICAL_STATS_DESC = {
    "coverage": "Share of words found in the frequency dictionary",
    "mean_ipm": "Mean frequency (ipm)",
    "mean_ipm_content": "Mean frequency of content words (ipm)",
    "mean_log_ipm": "Mean log frequency (lg ipm)",
    "mean_log_ipm_content": "Mean log frequency of content words",
    "mean_range": "Mean range (years out of 40)",
    "mean_dispersion": "Mean dispersion (D)",
    "surprisal": "Mean surprisal (bits)",
    "perplexity": "Unigram perplexity",
    "p_top1000": "Share of words in the top 1000",
    "p_top2000": "Share of words in the top 2000",
    "p_top5000": "Share of words in the top 5000",
    "p_top10000": "Share of words in the top 10000",
    "p_beyond_top10000": "Share of words beyond the top 10000",
    "lexical_density": "Lexical density",
    "p_proper_nouns": "Share of proper nouns",
    "p_abbreviations": "Share of abbreviations",
}

# Norms of plain English by the statistic, in the scales of describe: the average length of a
# sentence of 15-20 words and 80-90% of the verbs in the active, by the Plain English Campaign
STYLE_NORMS: dict[str, tuple[tuple[float, str], ...]] = {
    "mean_sentence_len": (
        (nextafter(20, inf), "longer than plain English advises"),
        (0, "plain English"),
    ),
    "p_passive": (
        (nextafter(0.2, inf), "more than plain English advises"),
        (0, "plain English"),
    ),
}
STYLE_STATS_DESC = {
    **anyts.constants.STYLE_STATS_DESC,
    "cliches": "Officialese clichés (per 100 words)",
    "mean_sentence_len": "Mean sentence length (words)",
}
# Compound prepositions of the administrative style, flagged by the guides to plain English: the
# Federal Plain Language Guidelines (2011), Drafting Legal Documents of the Office of the
# Federal Register and The A to Z of alternative words of the Plain English Campaign (2001)
COMPOUND_PREPOSITIONS = (
    "adjacent to",
    "as a consequence of",
    "as a means of",
    "as of the date of",
    "as prescribed by",
    "as regards",
    "by means of",
    "contiguous to",
    "during the course of",
    "for a period of",
    "for the duration of",
    "for the purpose of",
    "for the purposes of",
    "in accordance with",
    "in an effort to",
    "in case of",
    "in conjunction with",
    "in connection with",
    "in excess of",
    "in lieu of",
    "in order to",
    "in receipt of",
    "in regard to",
    "in relation to",
    "in respect of",
    "in the absence of",
    "in the amount of",
    "in the course of",
    "in the event of",
    "in the interest of",
    "in the interests of",
    "in the process of",
    "in view of",
    "on behalf of",
    "on receipt of",
    "on the part of",
    "pertaining to",
    "prior to",
    "pursuant to",
    "relating to",
    "relative to",
    "subsequent to",
    "subsequent upon",
    "under the provisions of",
    "with a view to",
    "with effect from",
    "with reference to",
    "with regard to",
    "with respect to",
    "with the exception of",
)
# Clichés and bookish words of the administrative style, by the same guides; one that starts
# with a verb stands for all its forms (enters into a contract with, utilized)
OFFICIALESE_CLICHES = (
    "above mentioned",
    "addressees are requested",
    "adequate number of",
    "afford an opportunity",
    "aforementioned",
    "aforesaid",
    "ascertain",
    "at an early date",
    "at the present time",
    "at this moment in time",
    "at this point in time",
    "be applicable to",
    "be authorised to",
    "be authorized to",
    "be binding upon",
    "be empowered to",
    "be in consonance with",
    "be of the opinion",
    "begin and commence",
    "cease and desist",
    "close proximity",
    "commence",
    "despite the fact that",
    "due and payable",
    "due to the fact of",
    "due to the fact that",
    "during such time as",
    "each and every",
    "effect modifications",
    "effectuate",
    "enter into a contract with",
    "excessive number of",
    "expedite",
    "for the reason that",
    "forthwith",
    "give consideration to",
    "have a requirement for",
    "henceforth",
    "henceforward",
    "hereafter",
    "hereby",
    "herein",
    "hereinafter",
    "hereinbefore",
    "hereof",
    "hereto",
    "heretofore",
    "hereunder",
    "hereunto",
    "herewith",
    "in a number of cases",
    "in a timely manner",
    "in cases in which",
    "in due course",
    "in order that",
    "in the alternative",
    "in the event that",
    "in the final analysis",
    "in the majority of instances",
    "in the near future",
    "in this connection",
    "in view of the above",
    "in view of the fact that",
    "incumbent upon",
    "inter alia",
    "interpose no objection",
    "it is requested",
    "it shall be lawful",
    "it should be understood",
    "knowledge and information",
    "necessitate",
    "notwithstanding",
    "of a technical nature",
    "on a daily basis",
    "on a monthly basis",
    "on a regular basis",
    "on a weekly basis",
    "on an annual basis",
    "on numerous occasions",
    "on the ground that",
    "on the grounds that",
    "on the occasion that",
    "party of the first part",
    "party of the second part",
    "per annum",
    "per centum",
    "period of time",
    "please be advised",
    "please find enclosed",
    "procure",
    "promulgate",
    "provision of law",
    "remuneration",
    "set forth in",
    "should you wish",
    "successfully complete",
    "sufficient number of",
    "take action to",
    "take this opportunity to",
    "the fact of the matter is",
    "the manner in which",
    "the month of",
    "the question as to whether",
    "the undersigned",
    "thenceforth",
    "therein",
    "thereof",
    "thereto",
    "thereunto",
    "therewith",
    "to all intents and purposes",
    "to the effect that",
    "to the extent that",
    "to wit",
    "until such time",
    "utilisation",
    "utilise",
    "utilization",
    "utilize",
    "whensoever",
    "whereof",
    "wheresoever",
    "with the minimum of delay",
    "witnesseth",
)
# Parenthetical expressions, set off by commas or standing at the edge of a sentence
PARENTHETICALS = (
    "above all",
    "accordingly",
    "actually",
    "additionally",
    "admittedly",
    "after all",
    "all in all",
    "all things considered",
    "alternatively",
    "anyhow",
    "anyway",
    "as a matter of fact",
    "as a result",
    "as a rule",
    "as it happens",
    "as it were",
    "as such",
    "as we know",
    "as you know",
    "at any rate",
    "at the end of the day",
    "basically",
    "besides",
    "broadly speaking",
    "by contrast",
    "by the way",
    "clearly",
    "consequently",
    "conversely",
    "essentially",
    "finally",
    "first",
    "first of all",
    "firstly",
    "for example",
    "for instance",
    "for this reason",
    "fortunately",
    "frankly",
    "frankly speaking",
    "furthermore",
    "generally speaking",
    "hence",
    "honestly",
    "hopefully",
    "however",
    "i mean",
    "if you will",
    "in a nutshell",
    "in a word",
    "in addition",
    "in any case",
    "in any event",
    "in brief",
    "in conclusion",
    "in contrast",
    "in essence",
    "in fact",
    "in general",
    "in my opinion",
    "in my view",
    "in other words",
    "in particular",
    "in reality",
    "in short",
    "in sum",
    "in summary",
    "in the end",
    "in the first place",
    "in the meantime",
    "in theory",
    "in turn",
    "incidentally",
    "indeed",
    "interestingly",
    "ironically",
    "last but not least",
    "lastly",
    "likewise",
    "luckily",
    "meanwhile",
    "mind you",
    "moreover",
    "naturally",
    "needless to say",
    "nevertheless",
    "nonetheless",
    "obviously",
    "of course",
    "on balance",
    "on the contrary",
    "on the one hand",
    "on the other hand",
    "on the whole",
    "overall",
    "personally",
    "regrettably",
    "roughly speaking",
    "second",
    "secondly",
    "similarly",
    "simply put",
    "so to speak",
    "specifically",
    "strictly speaking",
    "sure enough",
    "surprisingly",
    "that is",
    "that is to say",
    "that said",
    "then again",
    "therefore",
    "third",
    "thirdly",
    "thus",
    "to be exact",
    "to be fair",
    "to be frank",
    "to be honest",
    "to be precise",
    "to be sure",
    "to begin with",
    "to conclude",
    "to start with",
    "to sum up",
    "to summarise",
    "to summarize",
    "to tell the truth",
    "truth be told",
    "unfortunately",
    "what is more",
    "what's more",
    "you know",
    "you see",
)
# Those of them with another use inside a clause (after all these years, he finally came): they
# count between marks or edges of the sentence alone
SET_OFF_PARENTHETICALS = frozenset(
    {
        "above all", "accordingly", "actually", "after all", "anyhow", "anyway", "as it happens",
        "as such", "as we know", "as you know", "at the end of the day", "basically", "besides",
        "by the way", "clearly", "essentially", "finally", "first", "for this reason", "frankly",
        "hence", "honestly", "hopefully", "i mean", "if you will", "in a word", "in any case",
        "in brief", "in general", "in particular", "in short", "in the end", "in the first place",
        "in theory", "in turn", "indeed", "likewise", "mind you", "naturally", "obviously",
        "on the whole", "overall", "personally", "second", "similarly", "simply put",
        "specifically", "surprisingly", "that is", "that said", "then again", "third", "thus",
        "to be exact", "to be fair", "to be frank", "to be honest", "to be precise", "to be sure",
        "to begin with", "to conclude", "to start with", "to sum up", "to summarise",
        "to summarize", "to tell the truth", "what is more", "what's more", "you know", "you see",
    }
)  # fmt: skip
# Words after an expression that make another phrase of it: as a result of, in addition to
PARENTHETICAL_BLOCKED_AFTER = {
    "as a result": frozenset({"of"}),
    "by contrast": frozenset({"to", "with"}),
    # However hard they tried
    "however": frozenset(
        {
            "brief", "far", "great", "hard", "high", "large", "little", "long", "many", "much",
            "often", "slight", "small", "unlikely",
        }
    ),
    "in addition": frozenset({"to"}),
    "in contrast": frozenset({"to", "with"}),
    "on balance": frozenset({"sheet", "sheets"}),
}  # fmt: skip

COHESION_STATS_DESC = anyts.constants.COHESION_STATS_DESC

# Classes and kinds of the connectors: the primary ones are conjunctions, conjunctive
# phrases and adverbs, the secondary ones the other phrases
CONNECTOR_CLASSES = anyts.constants.CONNECTOR_CLASSES
CONNECTOR_KINDS = anyts.constants.CONNECTOR_KINDS
# A preposition is no connector (after the meeting) but for those of CONNECTOR_POS_EXTRA
CONNECTOR_POS = anyts.constants.CONNECTOR_POS - {"ADP"}
CONNECTOR_POS_EXTRA = {
    **dict.fromkeys(("besides", "despite", "notwithstanding"), frozenset({"ADP"})),
    # enMorph has the spellings of because as nouns
    **dict.fromkeys(("coz", "cuz"), frozenset({"NOUN"})),
}
# A connector of a phrase of its own: and so on, so far, next to the door
CONNECTOR_BLOCKED_AFTER = {
    "so": frozenset({"on", "forth", "far", "called", "much", "many"}),
    "thus": frozenset({"far"}),
    "next": frozenset({"to"}),
    "yet": frozenset({"again", "another"}),
    "after all": frozenset(
        {"her", "his", "its", "my", "of", "our", "that", "their", "this", "your"}
    ),
    "at first": frozenset({"base", "blush", "glance", "hand", "instance", "light", "sight"}),
    "at last": frozenset({"count"}),
    "as soon as": frozenset({"possible"}),
    "as long as": frozenset({"possible"}),
}
CONNECTOR_BLOCKED_BEFORE = {
    # What if it rains?, as if it rained, as much as
    "if": frozenset({"as", "what"}),
    "though": frozenset({"as"}),
    "much as": frozenset({"as", "so", "how", "too", "very", "pretty", "that"}),
    "then": frozenset({"back"}),
    "later": frozenset({"or", "till", "until", "for"}),
    "as well": frozenset({"might", "may", "just"}),
    "along with": frozenset(
        {"get", "gets", "getting", "go", "goes", "going", "gone", "got", "gotten", "went"}
    ),
}
# This and that before a noun are no reference to the sentence before (because of that rain),
# and the words of a phrase are its own: after all these years, in short sentences
CONNECTOR_BLOCKED_AFTER_POS = {
    **dict.fromkeys(
        (
            "because of this", "because of that", "due to this", "due to that", "thanks to this",
            "thanks to that", "in view of this", "in light of this", "as a result of this",
            "despite this", "despite that", "in spite of this", "in spite of that", "after this",
            "after that", "before this", "before that", "besides this", "besides that",
            "in addition to this", "in addition to that", "on top of this", "on top of that",
        ),
        frozenset({"ADJ", "NOUN", "NUM"}),
    ),
    "after all": frozenset({"ADJ", "DET", "NOUN", "NUM"}),
    **dict.fromkeys(("in short", "in brief"), frozenset({"ADJ", "NOUN"})),
    **dict.fromkeys(("what's more", "what is more"), frozenset({"ADJ", "ADV"})),
    # So that is why, Now that was fun
    "so that": frozenset({"AUX", "VERB"}),
    "now that": frozenset({"AUX", "VERB"}),
    "if not": frozenset(
        {"ADJ", "ADP", "ADV", "AUX", "DET", "NOUN", "NUM", "PART", "PRON", "PROPN", "VERB"}
    ),
}  # fmt: skip
# Connectors that link sentences at the start of a clause alone, or after these words
CONNECTOR_ONLY_AFTER = {
    "still": frozenset({"and", "but"}),
    **dict.fromkeys(
        (
            "simply put", "to be exact", "to be precise", "to be specific",
            "to begin with", "to conclude", "to put it another way", "to put it bluntly",
            "to put it differently", "to put it simply", "to start with", "to sum up",
            "to summarize",
        ),
        frozenset({"and", "but", "so"}),
    ),
    **dict.fromkeys(("further", "much as", "rather", "similarly"), frozenset({"and"})),
}  # fmt: skip
# Adverbs that modify the next word instead of linking clauses (so good, however hard, too late)
CONNECTOR_DEGREE_ADVERBS = frozenset(
    {"especially", "however", "notably", "particularly", "rather", "so", "still", "too"}
)
# Words with another reading as adverbs (once a day, ever since)
CONNECTOR_CONJUNCTIONS = frozenset({"after", "before", "once", "since"})
# Words that make a conjunction with that, but not before its other readings (given that book)
CONNECTOR_THAT_WORDS = frozenset(
    {"assuming", "considering", "given", "granted", "provided", "providing", "seeing", "supposing"}
)
# Relations of a clause with if or when that make it a question (I wonder if he came)
CONNECTOR_QUESTION_RELATIONS = frozenset({"ccomp", "csubj"})
# Relations of a relative clause, in which when is no connector (the day when he came)
CONNECTOR_RELATIVES = frozenset({"acl:relcl", "advcl:relcl"})
# Marks after a connector that is a comment (that is, ...)
CONNECTOR_COMMENT_MARKS = frozenset(",:;-–—")
# Connectors of several words that open a clause or a phrase of their own sentence, and when,
# an adverb of UD; the one-word ones tagged SCONJ or ADP are subordinators without a list
CONNECTOR_SUBORDINATORS = frozenset(
    {
        "apart from", "as a consequence of", "as a result of", "as long as", "as opposed to",
        "as soon as", "as well as", "along with", "aside from", "assuming that", "because of",
        "by the time", "by virtue of", "considering that", "contrary to",
        "despite the fact that", "due to", "each time", "even if", "even though", "even when",
        "ever since", "every time", "except that", "for fear that", "given that", "granted that",
        "in addition to", "in case", "in case of", "in consequence of", "in contrast to",
        "in contrast with", "in light of", "in order that", "in order to", "in spite of",
        "in spite of the fact that", "in the event of", "in the event that", "in view of",
        "inasmuch as", "insofar as", "instead of", "irrespective of", "let alone", "much as",
        "no matter", "not to mention", "now that", "on account of", "on condition that",
        "on the condition that", "on the grounds that", "only if", "owing to", "provided that",
        "providing that", "rather than", "regardless of", "seeing that", "so as to",
        "so long as", "so soon as", "so that", "such as", "such that", "supposing that",
        "thanks to", "together with", "when", "whenever",
    }
)  # fmt: skip
# Conjunctions that open a sentence of their own more often than a clause before the main one
CONNECTOR_PARCELLATION = frozenset({"'cause", "'cuz", "because", "cause", "coz", "cuz", "so"})
# Connectors that a punctuation mark between their words splits (It was so, that I know)
CONNECTOR_SPLIT_BY_MARKS = frozenset(
    {
        "and also", "but also", "but instead", "but rather", "even if", "even though", "even when",
        "except that", "given that", "now that", "only if", "so that", "such as", "such that",
        "then again",
    }
)  # fmt: skip
# Sounds of the American pronunciation by the phones of ARPAbet; ER is a vowel and r (bird, water)
SOUNDS = {
    "AA": "ɑ", "AE": "æ", "AH": "ʌ", "AO": "ɔ", "AW": "aʊ", "AX": "ə", "AY": "aɪ", "EH": "ɛ",
    "ER": "ɜ", "EY": "eɪ", "IH": "ɪ", "IY": "i", "OW": "oʊ", "OY": "ɔɪ", "UH": "ʊ", "UW": "u",
    "B": "b", "CH": "tʃ", "D": "d", "DH": "ð", "F": "f", "G": "g", "HH": "h", "JH": "dʒ", "K": "k",
    "L": "l", "M": "m", "N": "n", "NG": "ŋ", "P": "p", "R": "r", "S": "s", "SH": "ʃ", "T": "t",
    "TH": "θ", "V": "v", "W": "w", "Y": "j", "Z": "z", "ZH": "ʒ",
}  # fmt: skip
# Sounds of the transcription by class
VOWEL_SOUNDS = frozenset(
    {
        "ɑ", "æ", "ʌ", "ə", "ɔ", "aʊ", "aɪ", "ɛ", "ɜ", "eɪ", "ɪ", "i", "oʊ", "ɔɪ", "ʊ", "u",
    }
)  # fmt: skip
SONORANT_SOUNDS = frozenset({"m", "n", "ŋ", "l", "r", "w", "j"})
VOICED_SOUNDS = frozenset({"b", "d", "g", "v", "ð", "z", "ʒ", "dʒ"})
VOICELESS_SOUNDS = frozenset({"p", "t", "k", "f", "θ", "s", "ʃ", "h", "tʃ"})
# Statistics of the verse
VERSE_STATS_DESC = {
    "n_lines": "Number of lines",
    "n_stanzas": "Number of stanzas",
    "meter": "Meter",
    "n_feet": "Number of feet",
    "p_deviations": "Share of feet that depart from the meter",
    "p_pyrrhics": "Share of ictuses without a stress",
    "p_rhymed": "Share of rhymed lines",
    "p_masculine": "Share of masculine endings",
    "p_feminine": "Share of feminine endings",
    "p_dactylic": "Share of dactylic endings",
}
# Meters: the length of the foot and the place of the ictus in it
VERSE_METERS = {
    "iambic": (2, 1),
    "trochaic": (2, 0),
    "anapestic": (3, 2),
    "dactylic": (3, 0),
    "amphibrachic": (3, 1),
}
VERSE_CLAUSULAS = ("masculine", "feminine", "dactylic", "hyperdactylic")
# The largest mean cost of a foot of a poem by the syllables of the foot: 93% of the poems of the
# Chicago Rhyming Poetry Corpus are below it, and 7% of the prose cut into lines of even length
VERSE_MAX_COSTS = {2: 0.75, 3: 0.9}
# The smallest number of feet by which the meter of a text is told
VERSE_MIN_FEET = 6
# The longest line of the English verse, a trochaic octameter; the paragraphs of prose are longer
VERSE_MAX_LINE_FEET = 8
RHYME_WINDOW = 4
VERSE_RHYMES = ("perfect", "imperfect")
# Vowels that rhyme before the same sounds in three cases of four or more in the Chicago Rhyming
# Poetry Corpus, the English verse of the 15th-20th centuries
VERSE_NEAR_VOWELS = frozenset(
    frozenset(pair.split())
    for pair in (
        "ɪ i", "ɪ ɛ", "i ɛ", "ɑ ɔ", "ə ɛ", "u ʌ", "aɪ ɔɪ", "ɜ ɪ", "ɜ ɛ", "ɜ ɑ", "ɜ ə", "oʊ ɑ", "oʊ ʌ",
        "oʊ ɔ", "oʊ ə", "ɔ ə", "ɔ ʌ", "ɔ u", "ɑ ʌ", "ɑ ə", "ə ɪ", "ə ʌ", "u ʊ", "ʌ ʊ",
    )
)  # fmt: skip
# Words without a stress in the verse, on an ictus too: articles, possessive pronouns, prepositions
# and conjunctions
VERSE_PROCLITICS = frozenset(
    (
        "a", "an", "the", "th'", "my", "thy", "his", "her", "its", "our", "your", "their",
        "of", "o'", "in", "i'", "on", "to", "at", "by", "for", "from", "with", "up'n",
        "'mid", "'neath", "'gainst", "'twixt",
        "and", "or", "nor", "but", "as", "than", "if", "till",
    )
)  # fmt: skip
# Words stressed in the verse on an ictus alone: pronouns, auxiliary verbs, longer prepositions
# and conjunctions
VERSE_WEAK_WORDS = frozenset(
    (
        "i", "me", "mine", "we", "us", "ours", "thou", "thee", "thine", "ye", "you", "yours", "he",
        "him", "she", "hers", "it", "they", "them", "theirs", "who", "whom", "whose", "which", "what",
        "that", "this", "these", "those", "some", "each", "there",
        "one", "ones",
        "is", "am", "are", "was", "were", "be", "been", "being", "art", "wert", "wast", "have", "has",
        "had", "having", "hast", "hath", "hadst", "do", "does", "did", "dost", "doth", "didst", "can",
        "could", "canst", "couldst", "shall", "should", "shalt", "shouldst", "will", "would", "wilt",
        "wouldst", "may", "might", "mayst", "must", "let",
        "'tis", "'twas", "'twere", "'twill", "it's", "i'm", "i'll", "i've", "i'd", "he's", "he'll",
        "he'd", "she's", "she'll", "she'd", "we'll", "we're", "we've", "we'd", "you'll", "you're",
        "you've", "you'd", "they'll", "they're", "they've", "they'd", "that's", "there's", "who's",
        "what's", "let's",
        "not", "so", "then", "yet", "when", "where", "while", "whilst", "though", "since", "lest",
        "ere", "how", "why", "too", "more", "o'er", "through", "off", "within", "without", "over",
        "under", "after", "before", "above", "below", "about", "against", "among", "between", "beneath",
        "beyond", "behind", "until", "because", "although", "unless", "whether", "either", "neither",
        "any", "many", "every", "other", "another", "whatever", "whoever", "wherever", "whenever",
        "myself", "himself", "herself", "itself", "themselves", "thyself", "ourselves", "yourself",
        "beside", "besides", "toward", "towards", "around", "along", "across",
        "upon", "into", "unto",
    )
)  # fmt: skip
# Stanzas by the meter, the feet of the lines - of every line or of all - and the rhyme schemes;
# the first that fits wins
VERSE_STROPHES: dict[str, tuple[str | None, tuple[int, ...] | int | None, tuple[str, ...]]] = {
    "heroic couplet": ("iambic", 5, ("aa",)),
    "couplet": (None, None, ("aa",)),
    "tercet": (None, None, ("aaa", "a-a")),
    "elegiac stanza": ("iambic", 5, ("abab",)),
    "In Memoriam stanza": ("iambic", 4, ("abba",)),
    "rubaiyat stanza": ("iambic", 5, ("aa-a",)),
    "ballad stanza": ("iambic", (4, 3, 4, 3), ("-a-a", "abab")),
    "short meter": ("iambic", (3, 3, 4, 3), ("-a-a", "abab")),
    "quatrain": (None, None, ("abab", "abba", "aabb", "-a-a", "aa-a", "aaaa", "a--a")),
    "limerick": (None, (3, 3, 2, 2, 3), ("aabba",)),
    "quintain": (None, None, ("ababb", "abaab", "aabba", "abbab", "ababa", "abbaa", "abbba")),
    "Venus and Adonis stanza": ("iambic", 5, ("ababcc",)),
    "Burns stanza": ("iambic", (4, 4, 4, 2, 4, 2), ("aaabab",)),
    "sestet": (
        None, None, ("ababcc", "aabccb", "aabbcc", "abcabc", "ababab", "abbacc", "-a-a-a", "abccba")
    ),
    "rhyme royal": ("iambic", 5, ("ababbcc",)),
    "ottava rima": ("iambic", 5, ("abababcc",)),
    "octave": (
        None, None, ("ababcdcd", "aabbccdd", "abbacddc", "abbaabba", "-a-a-b-b", "aaabcccb")
    ),
    "Spenserian stanza": ("iambic", (5, 5, 5, 5, 5, 5, 5, 5, 6), ("ababbcbcc",)),
    "Onegin stanza": ("iambic", 4, ("ababccddeffegg",)),
}  # fmt: skip

# Layers of the highlighting (HighlightedText) in the order of drawing, with their legends
HIGHLIGHT_LAYERS_DESC = {
    "long_sents": "Long sentences",
    "complex_words": "Complex words",
    "rare_words": "Rare words",
    "passive": "Passive",
    "participle_clauses": "Participial clauses",
    "gerund_clauses": "Gerund clauses",
    "of_chains": "Chains of of",
    "noun_strings": "Noun strings",
    "split_predicates": "Split predicates",
    "phrasal_verbs": "Phrasal verbs",
    "verbal_nouns": "Verbal nouns",
    "compound_prepositions": "Compound prepositions",
    "cliches": "Clichés",
    "stopwords": "Stopwords",
    "parentheticals": "Parenthetical expressions",
    "connectors": "Connectors",
    "alliteration": "Alliteration",
}
HIGHLIGHT_LAYER_GROUPS = {
    "Readability": ("long_sents", "complex_words", "rare_words"),
    "Syntax": (
        "passive", "participle_clauses", "gerund_clauses", "of_chains", "noun_strings",
        "split_predicates", "phrasal_verbs",
    ),
    "Officialese": ("verbal_nouns", "compound_prepositions", "cliches"),
    "Style": ("stopwords", "parentheticals", "connectors"),
    "Phonics": ("alliteration",),
}  # fmt: skip
HIGHLIGHT_DEFAULT_LAYERS = (
    "long_sents",
    "complex_words",
    "passive",
    "of_chains",
    "noun_strings",
    "split_predicates",
    "cliches",
)
# Annotations of a Document a layer needs; a string gets them all
HIGHLIGHT_LAYER_ANNOTATIONS = {
    "rare_words": ("upos",),
    "passive": ("deprel", "upos", "lemma"),
    "participle_clauses": ("deprel", "upos", "lemma"),
    "gerund_clauses": ("deprel", "upos", "lemma"),
    "of_chains": ("deprel",),
    "noun_strings": ("deprel", "upos"),
    "split_predicates": ("deprel", "upos", "lemma"),
    "phrasal_verbs": ("deprel", "upos"),
    "verbal_nouns": ("upos", "lemma"),
    "connectors": ("deprel",),
}
# CSS declarations of the layers; a later one wins where the backgrounds of layers overlap
HIGHLIGHT_LAYER_STYLES = {
    "long_sents": "background: #fef9c3;",
    "stopwords": "background: #bae6fd;",
    "complex_words": "background: #fed7aa;",
    "rare_words": "background: #e5e7eb;",
    "passive": "background: #fecaca;",
    "verbal_nouns": "background: #e9d5ff;",
    "compound_prepositions": "background: #a7f3d0;",
    "cliches": "background: #fbcfe8;",
    "phrasal_verbs": "background: #fde68a;",
    "parentheticals": "background: #d9f99d;",
    "participle_clauses": "border-bottom: 2px solid #7c3aed;",
    "gerund_clauses": "border-bottom: 2px solid #0d9488;",
    "of_chains": "border-bottom: 2px solid #b45309;",
    "noun_strings": "border-bottom: 2px solid #1d4ed8;",
    "split_predicates": "border-bottom: 2px solid #dc2626;",
    "connectors": "border-bottom: 2px dashed #2563eb;",
    "alliteration": (
        "text-decoration-line: underline; text-decoration-style: dotted; "
        "text-decoration-color: #db2777; text-decoration-thickness: 2px; "
        "text-underline-offset: 3px;"
    ),
}
# Number of words from which a sentence is long: the style guide of GOV.UK advises to break up
# the sentences longer than 25 words
LONG_SENT_WORD_FACTOR = 26
# Number of syllables from which the highlighting marks a word as complex
HIGHLIGHT_COMPLEX_SYL_FACTOR = 4
# Frequencies of the consonant sounds among all sounds in EnglishLiterature (transcribe)
CONSONANT_FREQUENCIES = {
    "n": 0.0696, "t": 0.0684, "r": 0.0669, "d": 0.0482, "s": 0.0464, "l": 0.0388, "ð": 0.0303,
    "m": 0.0301, "z": 0.0273, "k": 0.0261, "w": 0.0226, "h": 0.0218, "v": 0.0197, "f": 0.0181,
    "p": 0.0179, "b": 0.0177, "ŋ": 0.0107, "g": 0.0083, "ʃ": 0.0081, "j": 0.0068, "tʃ": 0.0058,
    "θ": 0.0048, "dʒ": 0.0045, "ʒ": 0.0004,
}  # fmt: skip
# Letters that write a consonant sound, for the notes of the highlighting
SOUND_SPELLINGS = {
    "b": "b", "d": "d", "ð": "th", "dʒ": "j, g", "f": "f, ph", "g": "g", "h": "h", "j": "u, y, i",
    "k": "c, k, q", "l": "l", "m": "m", "n": "n", "ŋ": "ng, n", "p": "p", "r": "r", "s": "s, c",
    "ʃ": "sh, ti, ci, ss", "t": "t", "tʃ": "ch, t", "θ": "th", "v": "v", "w": "w, wh, qu", "z": "s, z",
    "ʒ": "s, g",
}  # fmt: skip
# Values of the morphological features in English
MORPHOLOGY_VALUES = {
    "pos": (
        "NOUN", "PROPN", "ADJ", "ADV", "VERB", "AUX", "PRON", "DET", "NUM", "ADP", "CCONJ",
        "SCONJ", "PART", "INTJ", "X",
    ),
    "case": ("Nom", "Acc", "Gen"),
    "definite": ("Def", "Ind"),
    "degree": ("Pos", "Cmp", "Sup"),
    "gender": ("Masc", "Fem", "Neut"),
    "mood": ("Ind", "Imp", "Sub"),
    "num_type": ("Card", "Ord", "Frac", "Mult"),
    "number": ("Sing", "Plur", "Ptan"),
    "person": ("1", "2", "3"),
    "polarity": ("Neg",),
    "poss": ("Yes",),
    "pron_type": ("Prs", "Art", "Dem", "Rel", "Int", "Ind", "Tot", "Neg", "Emp", "Rcp"),
    "reflex": ("Yes",),
    "tense": ("Past", "Pres"),
    "verb_form": ("Fin", "Inf", "Part", "Ger"),
    "voice": ("Pass",),
}  # fmt: skip

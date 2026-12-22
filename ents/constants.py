import anyts.constants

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
    "lix",
    "rix",
)
_FORMULAS_DESC = {
    **anyts.constants.READABILITY_STATS_DESC,
    **anyts.constants.UNADAPTED_READABILITY_STATS_DESC,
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
        "ambition", "ammunition", "aviation", "caution", "civilization", "coalition",
        "commission", "education", "intersection", "organization", "profession",
        "condition", "constitution", "convention", "corporation", "destination", "discretion",
        "duration", "edition", "emotion", "equation", "exception", "faction", "fiction",
        "fraction", "function", "institution", "intuition", "jurisdiction", "lotion",
        "medication", "motion", "nation", "nutrition", "notion", "option", "petition",
        "population", "portion", "position", "potion", "proportion", "question", "reputation",
        "revolution", "section", "sensation", "situation", "station", "tradition", "vacation",
        "dimension", "mansion", "mission", "occasion", "passion", "pension", "session",
        "television", "tension", "version",
        "apartment", "basement", "cement", "department", "document", "element", "environment",
        "equipment", "garment", "government", "instrument", "ligament", "moment", "monument",
        "ornament", "parliament", "segment", "sentiment", "testament", "tournament",
        "abundance", "ambulance", "arrogance", "balance", "chance", "circumstance", "dance",
        "distance", "elegance", "finance", "fragrance", "ignorance", "importance", "instance",
        "insurance", "relevance", "romance", "significance", "substance",
        "absence", "audience", "coincidence", "conference", "confidence", "conscience",
        "consequence", "convenience", "credence", "difference", "essence", "evidence", "excellence",
        "experience", "fence", "independence", "innocence", "intelligence", "patience",
        "presence", "prominence", "residence", "science", "sentence", "sequence", "silence", "violence",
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

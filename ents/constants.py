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


# Readability formulas: those of the core without the Spanish Legibilidad µ and the formulas made
# for English among its formulas of other languages; the consensus grade adds Linsear Write, as
# text_standard of textstat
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

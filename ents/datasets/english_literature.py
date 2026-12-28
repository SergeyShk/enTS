from anyts.datasets.literature import Literature

from ..constants import DEFAULT_DATA_DIR, USER_AGENT

NAME = "english_literature"
VERSION = 2
META = {
    "url": "https://standardebooks.org",
    "description": "English-language literature in the public domain",
    "author": "Shkarin S.S.",
    "license": "Public domain",
}
ARCHIVE = f"{NAME}_v{VERSION}.tar.xz"
# Archive commit: a new archive in master does not break released versions
COMMIT = "fef590ea779848e5c007300ddd20fe37a563752a"
DOWNLOAD_URL = f"https://github.com/SergeyShk/enTS/raw/{COMMIT}/ents/datasets/data/{ARCHIVE}"
ARCHIVE_SHA256 = "75d7df4af4e447f6c2b32c9f15c63dbf42e43e6cebe7fb46f35baa7a6f1810fa"
GENRES = ("prose", "poems", "drama", "nonfiction")
AUTHORS = {
    "adams": "Henry Adams",
    "addams": "Jane Addams",
    "alcott": "Louisa May Alcott",
    "anderson": "Sherwood Anderson",
    "anne_bronte": "Anne Brontë",
    "arnold": "Matthew Arnold",
    "austen": "Jane Austen",
    "bagehot": "Walter Bagehot",
    "barrie": "J. M. Barrie",
    "baum": "L. Frank Baum",
    "belloc": "Hilaire Belloc",
    "benjamin_franklin": "Benjamin Franklin",
    "bennett": "Arnold Bennett",
    "bierce": "Ambrose Bierce",
    "browning": "Elizabeth Barrett Browning",
    "burke": "Edmund Burke",
    "burnett": "Frances Hodgson Burnett",
    "butler": "Samuel Butler",
    "byron": "Lord Byron",
    "carlyle": "Thomas Carlyle",
    "carroll": "Lewis Carroll",
    "cather": "Willa Cather",
    "charlotte_bronte": "Charlotte Brontë",
    "chesterton": "G. K. Chesterton",
    "chopin": "Kate Chopin",
    "collins": "Wilkie Collins",
    "congreve": "William Congreve",
    "conrad": "Joseph Conrad",
    "cooper": "James Fenimore Cooper",
    "crane": "Stephen Crane",
    "darwin": "Charles Darwin",
    "de_quincey": "Thomas De Quincey",
    "defoe": "Daniel Defoe",
    "dickens": "Charles Dickens",
    "donne": "John Donne",
    "douglass": "Frederick Douglass",
    "doyle": "Arthur Conan Doyle",
    "dreiser": "Theodore Dreiser",
    "edgeworth": "Maria Edgeworth",
    "eliot": "George Eliot",
    "emerson": "Ralph Waldo Emerson",
    "emily_bronte": "Emily Brontë",
    "fielding": "Henry Fielding",
    "fitzgerald": "F. Scott Fitzgerald",
    "ford": "Ford Madox Ford",
    "gaskell": "Elizabeth Gaskell",
    "gay": "John Gay",
    "gilman": "Charlotte Perkins Gilman",
    "gissing": "George Gissing",
    "goldsmith": "Oliver Goldsmith",
    "grahame": "Kenneth Grahame",
    "gray": "Thomas Gray",
    "haggard": "H. Rider Haggard",
    "hardy": "Thomas Hardy",
    "harper": "Frances Ellen Watkins Harper",
    "hawthorne": "Nathaniel Hawthorne",
    "hazlitt": "William Hazlitt",
    "henry_james": "Henry James",
    "hobbes": "Thomas Hobbes",
    "howells": "William Dean Howells",
    "hume": "David Hume",
    "irving": "Washington Irving",
    "james_weldon_johnson": "James Weldon Johnson",
    "jerome": "Jerome K. Jerome",
    "jewett": "Sarah Orne Jewett",
    "jonson": "Ben Jonson",
    "joyce": "James Joyce",
    "keats": "John Keats",
    "kipling": "Rudyard Kipling",
    "lawrence": "D. H. Lawrence",
    "lawson": "Henry Lawson",
    "leacock": "Stephen Leacock",
    "lear": "Edward Lear",
    "lewis": "Sinclair Lewis",
    "locke": "John Locke",
    "london": "Jack London",
    "macdonald": "George MacDonald",
    "marlowe": "Christopher Marlowe",
    "masters": "Edgar Lee Masters",
    "melville": "Herman Melville",
    "miles_franklin": "Miles Franklin",
    "mill": "John Stuart Mill",
    "milton": "John Milton",
    "montgomery": "L. M. Montgomery",
    "norris": "Frank Norris",
    "oneill": "Eugene O'Neill",
    "owen": "Wilfred Owen",
    "paine": "Thomas Paine",
    "poe": "Edgar Allan Poe",
    "radcliffe": "Ann Radcliffe",
    "riis": "Jacob Riis",
    "ruskin": "John Ruskin",
    "samuel_johnson": "Samuel Johnson",
    "scott": "Walter Scott",
    "shakespeare": "William Shakespeare",
    "shaw": "George Bernard Shaw",
    "shelley": "Mary Shelley",
    "sheridan": "Richard Brinsley Sheridan",
    "sterne": "Laurence Sterne",
    "stevenson": "Robert Louis Stevenson",
    "stoker": "Bram Stoker",
    "stowe": "Harriet Beecher Stowe",
    "strachey": "Lytton Strachey",
    "swift": "Jonathan Swift",
    "synge": "J. M. Synge",
    "tarkington": "Booth Tarkington",
    "tennyson": "Alfred, Lord Tennyson",
    "thackeray": "William Makepeace Thackeray",
    "thomas": "Edward Thomas",
    "thoreau": "Henry David Thoreau",
    "trollope": "Anthony Trollope",
    "twain": "Mark Twain",
    "walpole": "Horace Walpole",
    "washington": "Booker T. Washington",
    "webster": "John Webster",
    "wells": "H. G. Wells",
    "wharton": "Edith Wharton",
    "wheatley": "Phillis Wheatley",
    "whitman": "Walt Whitman",
    "wilde": "Oscar Wilde",
    "william_james": "William James",
    "wollstonecraft": "Mary Wollstonecraft",
    "woolf": "Virginia Woolf",
    "wycherley": "William Wycherley",
    "yeats": "W. B. Yeats",
}
DEFAULT_DATASET_DIR = DEFAULT_DATA_DIR.joinpath("texts")


class EnglishLiterature(Literature):
    """
    Collection of English-language literature in the public domain

    Description:
        200 works by 125 authors from England, Scotland, Ireland, the United
        States, Australia and Canada, from the 1590s to the 1920s, in four
        genres: prose, poems, drama and nonfiction. The texts are those of
        Standard Ebooks, cut to the work itself (no title pages, prefaces,
        lists of characters or notes); their spelling is lightly modernized
        (today for to-day). Every work is in the public domain
        both in the United States (published before 1931) and in the
        countries of life plus 70 years (the author died before 1956). The
        years are those of the first publication, in a magazine or in a
        book. The archive is downloaded from the repository of the library

    References:
        https://standardebooks.org

    Example:
    Information about the dataset:
        >>> from pprint import pprint
        >>> from ents.datasets import EnglishLiterature
        >>> el = EnglishLiterature()
        >>> pprint(el.info)
        {'author': 'Shkarin S.S.',
         'description': 'English-language literature in the public domain',
         'license': 'Public domain',
         'name': 'english_literature',
         'url': 'https://standardebooks.org'}

    Iterating over the dataset:
        >>> record = next(el.get_records(genre="drama", title="Macbeth"))
        >>> sorted(record)
        ['author', 'country', 'file', 'genre', 'id', 'text', 'title', 'year_from', 'year_to']
        >>> record["title"], record["year_from"], record["country"], record["file"].name
        ('Macbeth', 1623, 'England', 'macbeth.txt')
        >>> for record in el.get_records(author="twain", year_from=1880):
        ...     print(record["title"], record["year_from"], len(record["text"]))
        The Adventures of Huckleberry Finn 1884 560744
        A Connecticut Yankee in King Arthur's Court 1889 632947

    Arguments:
        data_dir (str|Path): Directory of the dataset

    Attributes:
        genres (tuple[str]): Genres
        authors (dict[str, str]): Names of the authors by the names of their folders

    Methods:
        check_data: Checking that the directories and files of the dataset are in place
        download: Downloading the dataset from the network
        get_texts: Getting the texts (without the headers) of the dataset
        get_records: Getting the records (with the headers) of the dataset

    Raises:
        SourceTypeError: If the directory of the data is not a string or a Path
    """

    name = NAME
    meta = META
    url = DOWNLOAD_URL
    archive = ARCHIVE
    checksum = ARCHIVE_SHA256
    default_dir = DEFAULT_DATASET_DIR
    user_agent = USER_AGENT
    genres = GENRES
    authors = AUTHORS

# English-language literature

``` {.python .signature}
EnglishLiterature(*, data_dir=DEFAULT_DATASET_DIR)
```

A collection of English-language literature in the public domain: 200 works by 125 authors from England, Scotland, Ireland, the United States, Australia and Canada, from the 1590s to the 1920s, 96 million characters (about 17 million words) in four genres:

| Genre | Key | Authors | Works |
| :---- | :-- | :------ | :---- |
| Prose | `prose` | 75, among them Austen (5), Dickens (5), Doyle (4), Hardy (4), Henry James (4), Woolf (4), Joyce (3), London (3), Stevenson (3), Twain (3), Wells (3), Wharton (3) | 122 |
| Poetry | `poems` | 20: Arnold, Browning, Byron, Donne, Gray, James Weldon Johnson, Keats, Lear, Masters, Milton, Owen, Poe, Shakespeare, Stevenson, Tennyson, Edward Thomas, Wheatley, Whitman, Wilde, Yeats | 20 |
| Drama | `drama` | 13: Shakespeare (12), Shaw (5), Wilde (3), Congreve, Gay, Goldsmith, Jonson, Marlowe, O'Neill, Sheridan, Synge, Webster, Wycherley | 30 |
| Nonfiction | `nonfiction` | 28, among them Hobbes, Locke, Hume, Paine, Burke, Wollstonecraft, Emerson, Thoreau, Mill, Darwin, Douglass, William James | 28 |

By the country of the author: England (101), the United States (58), Ireland (22), Scotland (15), Australia (2), Canada (2). Every work is in the public domain both in the United States, where it was published before 1931, and in the countries that protect it for the life of the author and 70 years, as the author died before 1956. The collection suits authorship attribution and the comparison of genres, of periods and of the English of Britain and of America.

The texts are those of [Standard Ebooks](https://standardebooks.org), cut to the work itself, with the preludes, introductions, epilogues and appendices the author wrote as its parts: without title pages, epigraphs, dedications, prefaces and introductions to the editions, lists of characters, notes, glossaries, indices and texts of other persons, and without the essay in prose that closes *Leaves of Grass*.

The years are those of the first publication, in a magazine or in a book, from the first part to the last one. The years of a volume of collected poems are those of the poems published in the life of the poet or in the first posthumous collections; the volume may also hold poems first printed later. The text may be that of a later edition revised by the author: *Paradise Lost* of 1674, *Frankenstein* of 1831, *The Sketchbook of Geoffrey Crayon* of 1848, *The Origin of Species* of 1872, *Culture and Anarchy* of 1882, *Erewhon* of 1901, *The Portrait of a Lady* of 1908, *The Ambassadors* and *In the Midst of Life* of 1909. *Typee* follows the edition of Arthur Stedman of 1892, made after the death of the author.

The archive (27 MB) is kept in the repository of the library and downloaded once into the data directory.

??? info "The 200 works"

    | Author | Work | Genre | Years | Country |
    | :----- | :--- | :---- | :---- | :------ |
    | Louisa May Alcott | Little Women | `prose` | 1868-1869 | United States |
    | Sherwood Anderson | Winesburg, Ohio | `prose` | 1916-1919 | United States |
    | Anne Brontë | Agnes Grey | `prose` | 1847 | England |
    | Jane Austen | Sense and Sensibility | `prose` | 1811 | England |
    | Jane Austen | Pride and Prejudice | `prose` | 1813 | England |
    | Jane Austen | Emma | `prose` | 1815 | England |
    | Jane Austen | Northanger Abbey | `prose` | 1817 | England |
    | Jane Austen | Persuasion | `prose` | 1817 | England |
    | J. M. Barrie | Peter and Wendy | `prose` | 1911 | Scotland |
    | L. Frank Baum | The Wonderful Wizard of Oz | `prose` | 1900 | United States |
    | Arnold Bennett | The Old Wives' Tale | `prose` | 1908 | England |
    | Ambrose Bierce | In the Midst of Life | `prose` | 1878-1897 | United States |
    | Frances Hodgson Burnett | The Secret Garden | `prose` | 1910-1911 | United States |
    | Samuel Butler | Erewhon | `prose` | 1872 | England |
    | Samuel Butler | The Way of All Flesh | `prose` | 1903 | England |
    | Lewis Carroll | Alice's Adventures in Wonderland | `prose` | 1865 | England |
    | Lewis Carroll | Through the Looking-Glass | `prose` | 1871 | England |
    | Willa Cather | O Pioneers! | `prose` | 1913 | United States |
    | Willa Cather | My Ántonia | `prose` | 1918 | United States |
    | Charlotte Brontë | Jane Eyre | `prose` | 1847 | England |
    | G. K. Chesterton | The Man Who Was Thursday | `prose` | 1908 | England |
    | G. K. Chesterton | The Innocence of Father Brown | `prose` | 1910-1911 | England |
    | Kate Chopin | The Awakening | `prose` | 1899 | United States |
    | Wilkie Collins | The Moonstone | `prose` | 1868 | England |
    | Joseph Conrad | Lord Jim | `prose` | 1899-1900 | England |
    | Joseph Conrad | The Secret Agent | `prose` | 1906-1907 | England |
    | James Fenimore Cooper | The Last of the Mohicans | `prose` | 1826 | United States |
    | Stephen Crane | The Red Badge of Courage | `prose` | 1894-1895 | United States |
    | Daniel Defoe | Robinson Crusoe | `prose` | 1719 | England |
    | Daniel Defoe | Moll Flanders | `prose` | 1722 | England |
    | Charles Dickens | Oliver Twist | `prose` | 1837-1839 | England |
    | Charles Dickens | A Christmas Carol | `prose` | 1843 | England |
    | Charles Dickens | Hard Times | `prose` | 1854 | England |
    | Charles Dickens | A Tale of Two Cities | `prose` | 1859 | England |
    | Charles Dickens | Great Expectations | `prose` | 1860-1861 | England |
    | Arthur Conan Doyle | A Study in Scarlet | `prose` | 1887 | Scotland |
    | Arthur Conan Doyle | The Adventures of Sherlock Holmes | `prose` | 1891-1892 | Scotland |
    | Arthur Conan Doyle | The Hound of the Baskervilles | `prose` | 1901-1902 | Scotland |
    | Arthur Conan Doyle | The Lost World | `prose` | 1912 | Scotland |
    | Theodore Dreiser | Sister Carrie | `prose` | 1900 | United States |
    | Maria Edgeworth | Castle Rackrent | `prose` | 1800 | Ireland |
    | George Eliot | Silas Marner | `prose` | 1861 | England |
    | George Eliot | Middlemarch | `prose` | 1871-1872 | England |
    | Emily Brontë | Wuthering Heights | `prose` | 1847 | England |
    | Henry Fielding | The History of Tom Jones, a Foundling | `prose` | 1749 | England |
    | F. Scott Fitzgerald | This Side of Paradise | `prose` | 1920 | United States |
    | F. Scott Fitzgerald | The Great Gatsby | `prose` | 1925 | United States |
    | Ford Madox Ford | The Good Soldier | `prose` | 1914-1915 | England |
    | Elizabeth Gaskell | Cranford | `prose` | 1851-1853 | England |
    | Charlotte Perkins Gilman | Herland | `prose` | 1915 | United States |
    | George Gissing | New Grub Street | `prose` | 1891 | England |
    | Oliver Goldsmith | The Vicar of Wakefield | `prose` | 1766 | Ireland |
    | Kenneth Grahame | The Wind in the Willows | `prose` | 1908 | Scotland |
    | H. Rider Haggard | King Solomon's Mines | `prose` | 1885 | England |
    | H. Rider Haggard | She | `prose` | 1886-1887 | England |
    | Thomas Hardy | Far from the Madding Crowd | `prose` | 1874 | England |
    | Thomas Hardy | The Mayor of Casterbridge | `prose` | 1886 | England |
    | Thomas Hardy | Tess of the d'Urbervilles | `prose` | 1891 | England |
    | Thomas Hardy | Jude the Obscure | `prose` | 1894-1895 | England |
    | Frances Ellen Watkins Harper | Iola Leroy | `prose` | 1892 | United States |
    | Nathaniel Hawthorne | The Scarlet Letter | `prose` | 1850 | United States |
    | Nathaniel Hawthorne | The House of the Seven Gables | `prose` | 1851 | United States |
    | Henry James | The Portrait of a Lady | `prose` | 1880-1881 | United States |
    | Henry James | Washington Square | `prose` | 1880 | United States |
    | Henry James | The Turn of the Screw | `prose` | 1898 | United States |
    | Henry James | The Ambassadors | `prose` | 1903 | United States |
    | William Dean Howells | The Rise of Silas Lapham | `prose` | 1884-1885 | United States |
    | Washington Irving | The Sketchbook of Geoffrey Crayon, Gent. | `prose` | 1819-1820 | United States |
    | James Weldon Johnson | The Autobiography of an Ex-Colored Man | `prose` | 1912 | United States |
    | Jerome K. Jerome | Three Men in a Boat | `prose` | 1889 | England |
    | Sarah Orne Jewett | The Country of the Pointed Firs | `prose` | 1896 | United States |
    | James Joyce | Dubliners | `prose` | 1904-1914 | Ireland |
    | James Joyce | A Portrait of the Artist as a Young Man | `prose` | 1914-1915 | Ireland |
    | James Joyce | Ulysses | `prose` | 1918-1922 | Ireland |
    | Rudyard Kipling | The Jungle Book | `prose` | 1893-1894 | England |
    | Rudyard Kipling | Kim | `prose` | 1900-1901 | England |
    | D. H. Lawrence | Sons and Lovers | `prose` | 1913 | England |
    | Henry Lawson | While the Billy Boils | `prose` | 1888-1896 | Australia |
    | Stephen Leacock | Sunshine Sketches of a Little Town | `prose` | 1912 | Canada |
    | Sinclair Lewis | Babbitt | `prose` | 1922 | United States |
    | Jack London | The Call of the Wild | `prose` | 1903 | United States |
    | Jack London | White Fang | `prose` | 1906 | United States |
    | Jack London | Martin Eden | `prose` | 1908-1909 | United States |
    | George MacDonald | Phantastes | `prose` | 1858 | Scotland |
    | George MacDonald | The Princess and the Goblin | `prose` | 1870-1871 | Scotland |
    | Herman Melville | Typee | `prose` | 1846 | United States |
    | Herman Melville | Moby Dick | `prose` | 1851 | United States |
    | Miles Franklin | My Brilliant Career | `prose` | 1901 | Australia |
    | L. M. Montgomery | Anne of Green Gables | `prose` | 1908 | Canada |
    | Frank Norris | McTeague | `prose` | 1899 | United States |
    | Edgar Allan Poe | Short Fiction | `prose` | 1832-1849 | United States |
    | Edgar Allan Poe | The Narrative of Arthur Gordon Pym of Nantucket | `prose` | 1837-1838 | United States |
    | Ann Radcliffe | The Italian | `prose` | 1797 | England |
    | Samuel Johnson | The History of Rasselas, Prince of Abyssinia | `prose` | 1759 | England |
    | Walter Scott | Ivanhoe | `prose` | 1819 | Scotland |
    | Mary Shelley | Frankenstein | `prose` | 1818 | England |
    | Laurence Sterne | The Life and Opinions of Tristram Shandy, Gentleman | `prose` | 1759-1767 | England |
    | Robert Louis Stevenson | Treasure Island | `prose` | 1881-1882 | Scotland |
    | Robert Louis Stevenson | Kidnapped | `prose` | 1886 | Scotland |
    | Robert Louis Stevenson | The Strange Case of Dr. Jekyll and Mr. Hyde | `prose` | 1886 | Scotland |
    | Bram Stoker | Dracula | `prose` | 1897 | Ireland |
    | Harriet Beecher Stowe | Uncle Tom's Cabin | `prose` | 1851-1852 | United States |
    | Jonathan Swift | Gulliver's Travels | `prose` | 1726 | Ireland |
    | Booth Tarkington | The Magnificent Ambersons | `prose` | 1918 | United States |
    | William Makepeace Thackeray | The Luck of Barry Lyndon | `prose` | 1844 | England |
    | William Makepeace Thackeray | Vanity Fair | `prose` | 1847-1848 | England |
    | Anthony Trollope | The Warden | `prose` | 1855 | England |
    | Mark Twain | The Adventures of Tom Sawyer | `prose` | 1876 | United States |
    | Mark Twain | The Adventures of Huckleberry Finn | `prose` | 1884 | United States |
    | Mark Twain | A Connecticut Yankee in King Arthur's Court | `prose` | 1889 | United States |
    | Horace Walpole | The Castle of Otranto | `prose` | 1764 | England |
    | H. G. Wells | The Time Machine | `prose` | 1895 | England |
    | H. G. Wells | The War of the Worlds | `prose` | 1897-1898 | England |
    | H. G. Wells | Tono-Bungay | `prose` | 1908-1909 | England |
    | Edith Wharton | The House of Mirth | `prose` | 1905 | United States |
    | Edith Wharton | Ethan Frome | `prose` | 1911 | United States |
    | Edith Wharton | The Age of Innocence | `prose` | 1920 | United States |
    | Oscar Wilde | The Picture of Dorian Gray | `prose` | 1890-1891 | Ireland |
    | Virginia Woolf | Jacob's Room | `prose` | 1922 | England |
    | Virginia Woolf | Mrs. Dalloway | `prose` | 1925 | England |
    | Virginia Woolf | To the Lighthouse | `prose` | 1927 | England |
    | Virginia Woolf | Orlando | `prose` | 1928 | England |
    | Matthew Arnold | Poetry | `poems` | 1840-1887 | England |
    | Elizabeth Barrett Browning | Sonnets from the Portuguese | `poems` | 1850 | England |
    | Lord Byron | Don Juan | `poems` | 1819-1824 | England |
    | John Donne | Poetry | `poems` | 1611-1633 | England |
    | Thomas Gray | Poetry | `poems` | 1747-1775 | England |
    | James Weldon Johnson | Poetry | `poems` | 1900-1927 | United States |
    | John Keats | Poetry | `poems` | 1816-1848 | England |
    | Edward Lear | Nonsense Books | `poems` | 1846-1877 | England |
    | Edgar Lee Masters | Spoon River Anthology | `poems` | 1914-1916 | United States |
    | John Milton | Paradise Lost | `poems` | 1667 | England |
    | Wilfred Owen | Poetry | `poems` | 1918-1920 | England |
    | Edgar Allan Poe | Poetry | `poems` | 1827-1849 | United States |
    | William Shakespeare | Poetry | `poems` | 1593-1609 | England |
    | Robert Louis Stevenson | Poetry | `poems` | 1881-1896 | Scotland |
    | Alfred, Lord Tennyson | Idylls of the King | `poems` | 1859-1885 | England |
    | Edward Thomas | Poetry | `poems` | 1916-1918 | England |
    | Phillis Wheatley | Poems on Various Subjects, Religious and Moral | `poems` | 1773 | United States |
    | Walt Whitman | Leaves of Grass | `poems` | 1855-1897 | United States |
    | Oscar Wilde | Poetry | `poems` | 1875-1898 | Ireland |
    | W. B. Yeats | Poetry | `poems` | 1885-1928 | Ireland |
    | William Congreve | The Way of the World | `drama` | 1700 | England |
    | John Gay | The Beggar's Opera | `drama` | 1728 | England |
    | Oliver Goldsmith | She Stoops to Conquer | `drama` | 1773 | Ireland |
    | Ben Jonson | The Alchemist | `drama` | 1612 | England |
    | Christopher Marlowe | The Tragical History of Doctor Faustus | `drama` | 1604 | England |
    | Eugene O'Neill | The Hairy Ape | `drama` | 1922 | United States |
    | William Shakespeare | Richard III | `drama` | 1597 | England |
    | William Shakespeare | Romeo and Juliet | `drama` | 1597 | England |
    | William Shakespeare | A Midsummer Night's Dream | `drama` | 1600 | England |
    | William Shakespeare | Much Ado About Nothing | `drama` | 1600 | England |
    | William Shakespeare | The Merchant of Venice | `drama` | 1600 | England |
    | William Shakespeare | Hamlet | `drama` | 1603 | England |
    | William Shakespeare | King Lear | `drama` | 1608 | England |
    | William Shakespeare | Othello | `drama` | 1622 | England |
    | William Shakespeare | Julius Caesar | `drama` | 1623 | England |
    | William Shakespeare | Macbeth | `drama` | 1623 | England |
    | William Shakespeare | The Tempest | `drama` | 1623 | England |
    | William Shakespeare | Twelfth Night | `drama` | 1623 | England |
    | George Bernard Shaw | Arms and the Man | `drama` | 1898 | Ireland |
    | George Bernard Shaw | Man and Superman | `drama` | 1903 | Ireland |
    | George Bernard Shaw | Major Barbara | `drama` | 1907 | Ireland |
    | George Bernard Shaw | Pygmalion | `drama` | 1914 | Ireland |
    | George Bernard Shaw | Saint Joan | `drama` | 1924 | Ireland |
    | Richard Brinsley Sheridan | The School for Scandal | `drama` | 1780 | Ireland |
    | J. M. Synge | The Playboy of the Western World | `drama` | 1907 | Ireland |
    | John Webster | The Duchess of Malfi | `drama` | 1623 | England |
    | Oscar Wilde | Lady Windermere's Fan | `drama` | 1893 | Ireland |
    | Oscar Wilde | An Ideal Husband | `drama` | 1899 | Ireland |
    | Oscar Wilde | The Importance of Being Earnest | `drama` | 1899 | Ireland |
    | William Wycherley | The Country Wife | `drama` | 1675 | England |
    | Henry Adams | The Education of Henry Adams | `nonfiction` | 1907 | United States |
    | Jane Addams | Twenty Years at Hull-House | `nonfiction` | 1910 | United States |
    | Matthew Arnold | Culture and Anarchy | `nonfiction` | 1867-1869 | England |
    | Walter Bagehot | The English Constitution | `nonfiction` | 1865-1867 | England |
    | Hilaire Belloc | The Path to Rome | `nonfiction` | 1902 | England |
    | Benjamin Franklin | The Autobiography of Benjamin Franklin | `nonfiction` | 1791-1868 | United States |
    | Ambrose Bierce | The Devil's Dictionary | `nonfiction` | 1881-1911 | United States |
    | Edmund Burke | Reflections on the Revolution in France | `nonfiction` | 1790 | Ireland |
    | Thomas Carlyle | Sartor Resartus | `nonfiction` | 1833-1834 | Scotland |
    | G. K. Chesterton | Heretics | `nonfiction` | 1905 | England |
    | Joseph Conrad | The Mirror of the Sea | `nonfiction` | 1904-1906 | England |
    | Charles Darwin | The Origin of Species | `nonfiction` | 1859 | England |
    | Thomas De Quincey | Confessions of an English Opium-Eater | `nonfiction` | 1821-1822 | England |
    | Frederick Douglass | Narrative of the Life of Frederick Douglass | `nonfiction` | 1845 | United States |
    | Ralph Waldo Emerson | Essays | `nonfiction` | 1841-1844 | United States |
    | William Hazlitt | Table-Talk | `nonfiction` | 1820-1822 | England |
    | Thomas Hobbes | Leviathan | `nonfiction` | 1651 | England |
    | David Hume | An Enquiry Concerning Human Understanding | `nonfiction` | 1748 | Scotland |
    | John Locke | Two Treatises of Government | `nonfiction` | 1689 | England |
    | John Stuart Mill | On Liberty | `nonfiction` | 1859 | England |
    | Thomas Paine | The Rights of Man | `nonfiction` | 1791-1792 | England |
    | Jacob Riis | How the Other Half Lives | `nonfiction` | 1890 | United States |
    | John Ruskin | Unto This Last | `nonfiction` | 1860 | England |
    | Lytton Strachey | Eminent Victorians | `nonfiction` | 1918 | England |
    | Henry David Thoreau | Walden | `nonfiction` | 1854 | United States |
    | Booker T. Washington | Up from Slavery | `nonfiction` | 1900-1901 | United States |
    | William James | The Varieties of Religious Experience | `nonfiction` | 1902 | United States |
    | Mary Wollstonecraft | A Vindication of the Rights of Woman | `nonfiction` | 1792 | England |

Raises:

- `SourceTypeError` - a `data_dir` that is neither a string nor a `Path`.

=== "Code"

    ``` python
    from pprint import pprint

    from ents.datasets import EnglishLiterature

    el = EnglishLiterature()
    el.download()
    pprint(el.info, sort_dicts=False)
    ```

=== "Result"

    ```
    {'name': 'english_literature',
     'url': 'https://standardebooks.org',
     'description': 'English-language literature in the public domain',
     'author': 'Shkarin S.S.',
     'license': 'Public domain'}
    ```

## Parameters

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `data_dir` | `str` / `Path` | `DEFAULT_DATASET_DIR` | Path to the dataset directory; `texts` in `DEFAULT_DATA_DIR` by default, the data directory is described in [Installation](../installation.md#datasets) |

## Attributes

| Attribute | Type | Description |
| :-------- | :--- | :---------- |
| `genres` | `tuple[str]` | Tuple of genres: `prose`, `poems`, `drama`, `nonfiction` |
| `authors` | `dict[str, str]` | Names of the authors by the names of their folders |
| `name` | `str` | Name of the dataset, `english_literature` |
| `meta` | `dict[str, str]` | Reference information: the source, the description, the author and the licence |
| `info` | `dict[str, str]` | The name and the reference information in one dictionary |
| `data_dir` | `Path` | Absolute path to the dataset directory |
| `filepath` | `str` | Path to the directory of the texts, `None` before the download |

The dataset iterates over its records as `get_records()` without filters: `for record in el` goes over the works one at a time.

## Methods

`download(force=False)` downloads the archive, verifies its SHA-256 checksum, extracts the files and deletes the archive. A corrupted archive is downloaded again, missing files are downloaded again; a repeated call downloads nothing.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `force` | `bool` | `False` | Download the dataset even if it is already downloaded |

An archive that cannot be downloaded or fails the checksum twice raises `DownloadError`, an archive that cannot be extracted `DataFileError`.

`check_data()` checks that the list of works and the file of every work are in place and returns `True`; a dataset that is not downloaded or misses a file raises `DatasetNotFoundError` with the commands to download it. The other methods check it themselves.

`get_texts(genre=None, author=None, title=None, country=None, year_from=None, year_to=None, min_len=None, max_len=None, limit=None)` extracts the texts (without headers) from the dataset.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `genre` | `str` | `None` | Genre: `prose`, `poems`, `drama` or `nonfiction` |
| `author` | `str` | `None` | Author: the words of the name or the name with initials, regardless of case and accents |
| `title` | `str` | `None` | Title: a substring, regardless of case, accents and punctuation |
| `country` | `str` | `None` | Country: a substring of the name, regardless of case |
| `year_from` | `int` | `None` | Earliest year of the first publication |
| `year_to` | `int` | `None` | Latest year of the first publication |
| `min_len` | `int` | `None` | Minimum text length (in characters) |
| `max_len` | `int` | `None` | Maximum text length (in characters) |
| `limit` | `int` | `None` | Number of texts |

The filters are combined; `author="bronte"` finds the three sisters, `author="G. B. Shaw"` George Bernard Shaw. An unknown genre, an `author`, a `title` or a `country` that is not a string, a year that is not an integer, an earliest year after the latest one, a length bound that is not an integer of at least one, a minimum length above the maximum one and a `limit` that is not a non-negative integer raise `ParameterError`.

=== "Code"

    ``` python
    for text in el.get_texts(genre="poems", author="Whitman", limit=1):
        print("\n".join(text.split("\n")[:6]))
    ```

=== "Result"

    ```
    Come, said my Soul,
    Such verses for my Body let us write, (for we are one,)
    That should I after death invisibly return,
    Or, long, long hence, in other spheres,
    There to some group of mates the chants resuming,
    (Tallying Earth’s soil, trees, winds, tumultuous waves,)
    ```

`get_records` with the same parameters extracts the records (with headers) from the dataset. Record fields: `id` - record key, the path of the text in the dataset (`drama/shakespeare/macbeth.txt`), `genre` - genre, `author` - author, `title` - title, `year_from` and `year_to` - the years of the first publication, `country` - the country of the author, `text` - text, `file` - path to the file. The records go by genre in the order of `genres`, within a genre by the folder of the author and by year.

=== "Code"

    ``` python
    # The plays of the twentieth century
    for record in el.get_records(genre="drama", year_from=1900):
        print(record["title"], record["year_from"], record["author"])
    ```

=== "Result"

    ```
    The Hairy Ape 1922 Eugene O'Neill
    Man and Superman 1903 George Bernard Shaw
    Major Barbara 1907 George Bernard Shaw
    Pygmalion 1914 George Bernard Shaw
    Saint Joan 1924 George Bernard Shaw
    The Playboy of the Western World 1907 J. M. Synge
    ```

!!! note "Layout of the texts"
    A paragraph is a line, and the paragraphs, the stanzas and the headings are separated by blank lines; a poem gives a line to a verse. In the plays the name of the character in capitals stands on the line before the speech, the names of several speakers with commas between them, the stage directions in parentheses. The quotation marks and the apostrophes are curly.

!!! warning "The spelling is lightly modernized"
    Standard Ebooks brings the spelling and the hyphenation to those of today (`today` for `to-day`, `someone` for `some one`) and keeps the vocabulary, the grammar and the national spelling of the author.

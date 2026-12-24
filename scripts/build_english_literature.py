"""
Building the archive of the EnglishLiterature dataset from Standard Ebooks

The works are in the public domain both in the United States (published before 1931) and
in the countries of life plus 70 years (the author died before 1956). The texts are those of
Standard Ebooks (https://standardebooks.org), transcriptions of Project Gutenberg and
others with a modern typography and light modern spelling, whose contributors give their
work to the public domain (CC0 1.0). Every book is a repository of
https://github.com/standardebooks, cloned once into a cache without its images. Only the
body of a work is kept, by the semantic markup of the book: no title pages, dedications,
epigraphs, prefaces and introductions, lists of characters, notes, glossaries and
appendices, apart from the parts of EXTRA. The paragraphs and the stanzas are separated
by a blank line, the lines of verse by a line break; a speech of a play goes after the name
of its character on a line of its own, the stage directions are in brackets.

Usage:
    uv run python scripts/build_english_literature.py CACHE_DIR OUTPUT_DIR

The archive is written deterministically (sorted names, zero times and owners),
so a rebuild from the same cache gives the same SHA-256; the list of works has the commit of
every book. A published archive is never replaced: a new build raises VERSION in the module of
the dataset, goes to ents/datasets/data under the new name, and its checksum goes to
ARCHIVE_SHA256.
"""

import io
import re
import subprocess
import sys
import tarfile
import xml.etree.ElementTree as ET
from hashlib import sha256
from pathlib import Path

from ents.datasets.english_literature import AUTHORS, GENRES, NAME, VERSION

ROOT = f"{NAME}_v{VERSION}"
URL = "https://github.com/standardebooks/{book}.git"
COLUMNS = ("file", "genre", "author", "title", "year_from", "year_to", "country", "book", "commit")

# Book of Standard Ebooks, genre, author key, title, first and last year of the first
# publication (in a magazine or in a book), country of the author
WORKS = [
    (
        "daniel-defoe_the-life-and-adventures-of-robinson-crusoe",
        "prose",
        "defoe",
        "Robinson Crusoe",
        1719,
        1719,
        "England",
    ),
    ("daniel-defoe_moll-flanders", "prose", "defoe", "Moll Flanders", 1722, 1722, "England"),
    (
        "jonathan-swift_gullivers-travels",
        "prose",
        "swift",
        "Gulliver's Travels",
        1726,
        1726,
        "Ireland",
    ),
    (
        "henry-fielding_the-history-of-tom-jones-a-foundling",
        "prose",
        "fielding",
        "The History of Tom Jones, a Foundling",
        1749,
        1749,
        "England",
    ),
    (
        "samuel-johnson_the-history-of-rasselas-prince-of-abyssinia",
        "prose",
        "samuel_johnson",
        "The History of Rasselas, Prince of Abyssinia",
        1759,
        1759,
        "England",
    ),
    (
        "laurence-sterne_the-life-and-opinions-of-tristram-shandy-gentleman",
        "prose",
        "sterne",
        "The Life and Opinions of Tristram Shandy, Gentleman",
        1759,
        1767,
        "England",
    ),
    (
        "horace-walpole_the-castle-of-otranto",
        "prose",
        "walpole",
        "The Castle of Otranto",
        1764,
        1764,
        "England",
    ),
    (
        "oliver-goldsmith_the-vicar-of-wakefield",
        "prose",
        "goldsmith",
        "The Vicar of Wakefield",
        1766,
        1766,
        "Ireland",
    ),
    ("ann-radcliffe_the-italian", "prose", "radcliffe", "The Italian", 1797, 1797, "England"),
    (
        "maria-edgeworth_castle-rackrent",
        "prose",
        "edgeworth",
        "Castle Rackrent",
        1800,
        1800,
        "Ireland",
    ),
    (
        "jane-austen_sense-and-sensibility",
        "prose",
        "austen",
        "Sense and Sensibility",
        1811,
        1811,
        "England",
    ),
    (
        "jane-austen_pride-and-prejudice",
        "prose",
        "austen",
        "Pride and Prejudice",
        1813,
        1813,
        "England",
    ),
    ("jane-austen_emma", "prose", "austen", "Emma", 1815, 1815, "England"),
    ("jane-austen_northanger-abbey", "prose", "austen", "Northanger Abbey", 1817, 1817, "England"),
    ("jane-austen_persuasion", "prose", "austen", "Persuasion", 1817, 1817, "England"),
    ("walter-scott_ivanhoe", "prose", "scott", "Ivanhoe", 1819, 1819, "Scotland"),
    ("mary-shelley_frankenstein", "prose", "shelley", "Frankenstein", 1818, 1818, "England"),
    (
        "washington-irving_the-sketchbook-of-geoffrey-crayon-gent",
        "prose",
        "irving",
        "The Sketchbook of Geoffrey Crayon, Gent.",
        1819,
        1820,
        "United States",
    ),
    (
        "james-fenimore-cooper_the-last-of-the-mohicans",
        "prose",
        "cooper",
        "The Last of the Mohicans",
        1826,
        1826,
        "United States",
    ),
    (
        "edgar-allan-poe_short-fiction",
        "prose",
        "poe",
        "Short Fiction",
        1832,
        1849,
        "United States",
    ),
    (
        "edgar-allan-poe_the-narrative-of-arthur-gordon-pym-of-nantucket",
        "prose",
        "poe",
        "The Narrative of Arthur Gordon Pym of Nantucket",
        1838,
        1838,
        "United States",
    ),
    ("charles-dickens_oliver-twist", "prose", "dickens", "Oliver Twist", 1837, 1839, "England"),
    (
        "charles-dickens_a-christmas-carol",
        "prose",
        "dickens",
        "A Christmas Carol",
        1843,
        1843,
        "England",
    ),
    ("charles-dickens_hard-times", "prose", "dickens", "Hard Times", 1854, 1854, "England"),
    (
        "charles-dickens_a-tale-of-two-cities",
        "prose",
        "dickens",
        "A Tale of Two Cities",
        1859,
        1859,
        "England",
    ),
    (
        "charles-dickens_great-expectations",
        "prose",
        "dickens",
        "Great Expectations",
        1860,
        1861,
        "England",
    ),
    (
        "william-makepeace-thackeray_the-luck-of-barry-lyndon",
        "prose",
        "thackeray",
        "The Luck of Barry Lyndon",
        1844,
        1844,
        "England",
    ),
    (
        "william-makepeace-thackeray_vanity-fair",
        "prose",
        "thackeray",
        "Vanity Fair",
        1847,
        1848,
        "England",
    ),
    (
        "charlotte-bronte_jane-eyre",
        "prose",
        "charlotte_bronte",
        "Jane Eyre",
        1847,
        1847,
        "England",
    ),
    (
        "emily-bronte_wuthering-heights",
        "prose",
        "emily_bronte",
        "Wuthering Heights",
        1847,
        1847,
        "England",
    ),
    ("anne-bronte_agnes-grey", "prose", "anne_bronte", "Agnes Grey", 1847, 1847, "England"),
    ("elizabeth-gaskell_cranford", "prose", "gaskell", "Cranford", 1851, 1853, "England"),
    ("herman-melville_typee", "prose", "melville", "Typee", 1846, 1846, "United States"),
    ("herman-melville_moby-dick", "prose", "melville", "Moby Dick", 1851, 1851, "United States"),
    (
        "nathaniel-hawthorne_the-scarlet-letter",
        "prose",
        "hawthorne",
        "The Scarlet Letter",
        1850,
        1850,
        "United States",
    ),
    (
        "nathaniel-hawthorne_the-house-of-the-seven-gables",
        "prose",
        "hawthorne",
        "The House of the Seven Gables",
        1851,
        1851,
        "United States",
    ),
    (
        "harriet-beecher-stowe_uncle-toms-cabin",
        "prose",
        "stowe",
        "Uncle Tom's Cabin",
        1851,
        1852,
        "United States",
    ),
    ("anthony-trollope_the-warden", "prose", "trollope", "The Warden", 1855, 1855, "England"),
    ("george-macdonald_phantastes", "prose", "macdonald", "Phantastes", 1858, 1858, "Scotland"),
    (
        "george-macdonald_the-princess-and-the-goblin",
        "prose",
        "macdonald",
        "The Princess and the Goblin",
        1870,
        1871,
        "Scotland",
    ),
    ("george-eliot_silas-marner", "prose", "eliot", "Silas Marner", 1861, 1861, "England"),
    ("george-eliot_middlemarch", "prose", "eliot", "Middlemarch", 1871, 1872, "England"),
    ("wilkie-collins_the-moonstone", "prose", "collins", "The Moonstone", 1868, 1868, "England"),
    (
        "lewis-carroll_alices-adventures-in-wonderland_john-tenniel",
        "prose",
        "carroll",
        "Alice's Adventures in Wonderland",
        1865,
        1865,
        "England",
    ),
    (
        "lewis-carroll_through-the-looking-glass_john-tenniel",
        "prose",
        "carroll",
        "Through the Looking-Glass",
        1871,
        1871,
        "England",
    ),
    (
        "louisa-may-alcott_little-women",
        "prose",
        "alcott",
        "Little Women",
        1868,
        1869,
        "United States",
    ),
    ("samuel-butler_erewhon", "prose", "butler", "Erewhon", 1872, 1872, "England"),
    (
        "samuel-butler_the-way-of-all-flesh",
        "prose",
        "butler",
        "The Way of All Flesh",
        1903,
        1903,
        "England",
    ),
    (
        "thomas-hardy_far-from-the-madding-crowd",
        "prose",
        "hardy",
        "Far from the Madding Crowd",
        1874,
        1874,
        "England",
    ),
    (
        "thomas-hardy_the-mayor-of-casterbridge",
        "prose",
        "hardy",
        "The Mayor of Casterbridge",
        1886,
        1886,
        "England",
    ),
    (
        "thomas-hardy_tess-of-the-durbervilles",
        "prose",
        "hardy",
        "Tess of the d'Urbervilles",
        1891,
        1891,
        "England",
    ),
    ("thomas-hardy_jude-the-obscure", "prose", "hardy", "Jude the Obscure", 1894, 1895, "England"),
    (
        "mark-twain_the-adventures-of-tom-sawyer",
        "prose",
        "twain",
        "The Adventures of Tom Sawyer",
        1876,
        1876,
        "United States",
    ),
    (
        "mark-twain_the-adventures-of-huckleberry-finn",
        "prose",
        "twain",
        "The Adventures of Huckleberry Finn",
        1884,
        1884,
        "United States",
    ),
    (
        "mark-twain_a-connecticut-yankee-in-king-arthurs-court",
        "prose",
        "twain",
        "A Connecticut Yankee in King Arthur's Court",
        1889,
        1889,
        "United States",
    ),
    (
        "henry-james_washington-square",
        "prose",
        "henry_james",
        "Washington Square",
        1880,
        1880,
        "United States",
    ),
    (
        "henry-james_the-portrait-of-a-lady",
        "prose",
        "henry_james",
        "The Portrait of a Lady",
        1880,
        1881,
        "United States",
    ),
    (
        "henry-james_the-turn-of-the-screw",
        "prose",
        "henry_james",
        "The Turn of the Screw",
        1898,
        1898,
        "United States",
    ),
    (
        "henry-james_the-ambassadors",
        "prose",
        "henry_james",
        "The Ambassadors",
        1903,
        1903,
        "United States",
    ),
    (
        "robert-louis-stevenson_treasure-island",
        "prose",
        "stevenson",
        "Treasure Island",
        1881,
        1882,
        "Scotland",
    ),
    (
        "robert-louis-stevenson_kidnapped",
        "prose",
        "stevenson",
        "Kidnapped",
        1886,
        1886,
        "Scotland",
    ),
    (
        "robert-louis-stevenson_the-strange-case-of-dr-jekyll-and-mr-hyde",
        "prose",
        "stevenson",
        "The Strange Case of Dr. Jekyll and Mr. Hyde",
        1886,
        1886,
        "Scotland",
    ),
    (
        "william-dean-howells_the-rise-of-silas-lapham",
        "prose",
        "howells",
        "The Rise of Silas Lapham",
        1884,
        1885,
        "United States",
    ),
    (
        "h-rider-haggard_king-solomons-mines",
        "prose",
        "haggard",
        "King Solomon's Mines",
        1885,
        1885,
        "England",
    ),
    ("h-rider-haggard_she", "prose", "haggard", "She", 1886, 1887, "England"),
    (
        "arthur-conan-doyle_a-study-in-scarlet",
        "prose",
        "doyle",
        "A Study in Scarlet",
        1887,
        1887,
        "Scotland",
    ),
    (
        "arthur-conan-doyle_the-adventures-of-sherlock-holmes",
        "prose",
        "doyle",
        "The Adventures of Sherlock Holmes",
        1891,
        1892,
        "Scotland",
    ),
    (
        "arthur-conan-doyle_the-hound-of-the-baskervilles",
        "prose",
        "doyle",
        "The Hound of the Baskervilles",
        1901,
        1902,
        "Scotland",
    ),
    (
        "arthur-conan-doyle_the-lost-world",
        "prose",
        "doyle",
        "The Lost World",
        1912,
        1912,
        "Scotland",
    ),
    (
        "jerome-k-jerome_three-men-in-a-boat",
        "prose",
        "jerome",
        "Three Men in a Boat",
        1889,
        1889,
        "England",
    ),
    (
        "oscar-wilde_the-picture-of-dorian-gray",
        "prose",
        "wilde",
        "The Picture of Dorian Gray",
        1890,
        1891,
        "Ireland",
    ),
    (
        "ambrose-bierce_in-the-midst-of-life",
        "prose",
        "bierce",
        "In the Midst of Life",
        1891,
        1891,
        "United States",
    ),
    (
        "george-gissing_new-grub-street",
        "prose",
        "gissing",
        "New Grub Street",
        1891,
        1891,
        "England",
    ),
    (
        "frances-ellen-watkins-harper_iola-leroy",
        "prose",
        "harper",
        "Iola Leroy",
        1892,
        1892,
        "United States",
    ),
    (
        "rudyard-kipling_the-jungle-book",
        "prose",
        "kipling",
        "The Jungle Book",
        1893,
        1894,
        "England",
    ),
    ("rudyard-kipling_kim", "prose", "kipling", "Kim", 1900, 1901, "England"),
    ("h-g-wells_the-time-machine", "prose", "wells", "The Time Machine", 1895, 1895, "England"),
    (
        "h-g-wells_the-war-of-the-worlds",
        "prose",
        "wells",
        "The War of the Worlds",
        1897,
        1898,
        "England",
    ),
    ("h-g-wells_tono-bungay", "prose", "wells", "Tono-Bungay", 1908, 1909, "England"),
    (
        "stephen-crane_the-red-badge-of-courage",
        "prose",
        "crane",
        "The Red Badge of Courage",
        1895,
        1895,
        "United States",
    ),
    (
        "sarah-orne-jewett_the-country-of-the-pointed-firs",
        "prose",
        "jewett",
        "The Country of the Pointed Firs",
        1896,
        1896,
        "United States",
    ),
    (
        "henry-lawson_while-the-billy-boils",
        "prose",
        "lawson",
        "While the Billy Boils",
        1896,
        1896,
        "Australia",
    ),
    ("bram-stoker_dracula", "prose", "stoker", "Dracula", 1897, 1897, "Ireland"),
    ("kate-chopin_the-awakening", "prose", "chopin", "The Awakening", 1899, 1899, "United States"),
    ("frank-norris_mcteague", "prose", "norris", "McTeague", 1899, 1899, "United States"),
    (
        "l-frank-baum_the-wonderful-wizard-of-oz",
        "prose",
        "baum",
        "The Wonderful Wizard of Oz",
        1900,
        1900,
        "United States",
    ),
    (
        "theodore-dreiser_sister-carrie",
        "prose",
        "dreiser",
        "Sister Carrie",
        1900,
        1900,
        "United States",
    ),
    ("joseph-conrad_lord-jim", "prose", "conrad", "Lord Jim", 1899, 1900, "England"),
    (
        "joseph-conrad_the-secret-agent",
        "prose",
        "conrad",
        "The Secret Agent",
        1906,
        1907,
        "England",
    ),
    (
        "miles-franklin_my-brilliant-career",
        "prose",
        "miles_franklin",
        "My Brilliant Career",
        1901,
        1901,
        "Australia",
    ),
    (
        "jack-london_the-call-of-the-wild",
        "prose",
        "london",
        "The Call of the Wild",
        1903,
        1903,
        "United States",
    ),
    ("jack-london_white-fang", "prose", "london", "White Fang", 1906, 1906, "United States"),
    ("jack-london_martin-eden", "prose", "london", "Martin Eden", 1908, 1909, "United States"),
    (
        "edith-wharton_the-house-of-mirth",
        "prose",
        "wharton",
        "The House of Mirth",
        1905,
        1905,
        "United States",
    ),
    ("edith-wharton_ethan-frome", "prose", "wharton", "Ethan Frome", 1911, 1911, "United States"),
    (
        "edith-wharton_the-age-of-innocence",
        "prose",
        "wharton",
        "The Age of Innocence",
        1920,
        1920,
        "United States",
    ),
    (
        "arnold-bennett_the-old-wives-tale",
        "prose",
        "bennett",
        "The Old Wives' Tale",
        1908,
        1908,
        "England",
    ),
    (
        "g-k-chesterton_the-man-who-was-thursday",
        "prose",
        "chesterton",
        "The Man Who Was Thursday",
        1908,
        1908,
        "England",
    ),
    (
        "g-k-chesterton_the-innocence-of-father-brown",
        "prose",
        "chesterton",
        "The Innocence of Father Brown",
        1910,
        1911,
        "England",
    ),
    (
        "kenneth-grahame_the-wind-in-the-willows",
        "prose",
        "grahame",
        "The Wind in the Willows",
        1908,
        1908,
        "Scotland",
    ),
    (
        "l-m-montgomery_anne-of-green-gables",
        "prose",
        "montgomery",
        "Anne of Green Gables",
        1908,
        1908,
        "Canada",
    ),
    (
        "frances-hodgson-burnett_the-secret-garden",
        "prose",
        "burnett",
        "The Secret Garden",
        1910,
        1911,
        "United States",
    ),
    ("j-m-barrie_peter-and-wendy", "prose", "barrie", "Peter and Wendy", 1911, 1911, "Scotland"),
    (
        "james-weldon-johnson_the-autobiography-of-an-ex-colored-man",
        "prose",
        "james_weldon_johnson",
        "The Autobiography of an Ex-Colored Man",
        1912,
        1912,
        "United States",
    ),
    (
        "stephen-leacock_sunshine-sketches-of-a-little-town",
        "prose",
        "leacock",
        "Sunshine Sketches of a Little Town",
        1912,
        1912,
        "Canada",
    ),
    ("willa-cather_o-pioneers", "prose", "cather", "O Pioneers!", 1913, 1913, "United States"),
    ("willa-cather_my-antonia", "prose", "cather", "My Ántonia", 1918, 1918, "United States"),
    (
        "d-h-lawrence_sons-and-lovers",
        "prose",
        "lawrence",
        "Sons and Lovers",
        1913,
        1913,
        "England",
    ),
    ("james-joyce_dubliners", "prose", "joyce", "Dubliners", 1914, 1914, "Ireland"),
    (
        "james-joyce_a-portrait-of-the-artist-as-a-young-man",
        "prose",
        "joyce",
        "A Portrait of the Artist as a Young Man",
        1914,
        1915,
        "Ireland",
    ),
    ("james-joyce_ulysses", "prose", "joyce", "Ulysses", 1918, 1922, "Ireland"),
    (
        "ford-madox-ford_the-good-soldier",
        "prose",
        "ford",
        "The Good Soldier",
        1915,
        1915,
        "England",
    ),
    (
        "charlotte-perkins-gilman_herland",
        "prose",
        "gilman",
        "Herland",
        1915,
        1915,
        "United States",
    ),
    (
        "booth-tarkington_the-magnificent-ambersons",
        "prose",
        "tarkington",
        "The Magnificent Ambersons",
        1918,
        1918,
        "United States",
    ),
    (
        "sherwood-anderson_winesburg-ohio",
        "prose",
        "anderson",
        "Winesburg, Ohio",
        1919,
        1919,
        "United States",
    ),
    (
        "f-scott-fitzgerald_this-side-of-paradise",
        "prose",
        "fitzgerald",
        "This Side of Paradise",
        1920,
        1920,
        "United States",
    ),
    (
        "f-scott-fitzgerald_the-great-gatsby",
        "prose",
        "fitzgerald",
        "The Great Gatsby",
        1925,
        1925,
        "United States",
    ),
    ("sinclair-lewis_babbitt", "prose", "lewis", "Babbitt", 1922, 1922, "United States"),
    ("virginia-woolf_jacobs-room", "prose", "woolf", "Jacob's Room", 1922, 1922, "England"),
    ("virginia-woolf_mrs-dalloway", "prose", "woolf", "Mrs. Dalloway", 1925, 1925, "England"),
    (
        "virginia-woolf_to-the-lighthouse",
        "prose",
        "woolf",
        "To the Lighthouse",
        1927,
        1927,
        "England",
    ),
    ("virginia-woolf_orlando", "prose", "woolf", "Orlando", 1928, 1928, "England"),
    (
        "christopher-marlowe_the-tragical-history-of-doctor-faustus",
        "drama",
        "marlowe",
        "The Tragical History of Doctor Faustus",
        1604,
        1604,
        "England",
    ),
    (
        "william-shakespeare_romeo-and-juliet",
        "drama",
        "shakespeare",
        "Romeo and Juliet",
        1597,
        1597,
        "England",
    ),
    (
        "william-shakespeare_richard-iii",
        "drama",
        "shakespeare",
        "Richard III",
        1597,
        1597,
        "England",
    ),
    (
        "william-shakespeare_a-midsummer-nights-dream",
        "drama",
        "shakespeare",
        "A Midsummer Night's Dream",
        1600,
        1600,
        "England",
    ),
    (
        "william-shakespeare_the-merchant-of-venice",
        "drama",
        "shakespeare",
        "The Merchant of Venice",
        1600,
        1600,
        "England",
    ),
    (
        "william-shakespeare_much-ado-about-nothing",
        "drama",
        "shakespeare",
        "Much Ado About Nothing",
        1600,
        1600,
        "England",
    ),
    ("william-shakespeare_hamlet", "drama", "shakespeare", "Hamlet", 1603, 1603, "England"),
    ("william-shakespeare_king-lear", "drama", "shakespeare", "King Lear", 1608, 1608, "England"),
    ("william-shakespeare_othello", "drama", "shakespeare", "Othello", 1622, 1622, "England"),
    ("william-shakespeare_macbeth", "drama", "shakespeare", "Macbeth", 1623, 1623, "England"),
    (
        "william-shakespeare_julius-caesar",
        "drama",
        "shakespeare",
        "Julius Caesar",
        1623,
        1623,
        "England",
    ),
    (
        "william-shakespeare_twelfth-night",
        "drama",
        "shakespeare",
        "Twelfth Night",
        1623,
        1623,
        "England",
    ),
    (
        "william-shakespeare_the-tempest",
        "drama",
        "shakespeare",
        "The Tempest",
        1623,
        1623,
        "England",
    ),
    ("ben-jonson_the-alchemist", "drama", "jonson", "The Alchemist", 1612, 1612, "England"),
    (
        "john-webster_the-duchess-of-malfi",
        "drama",
        "webster",
        "The Duchess of Malfi",
        1623,
        1623,
        "England",
    ),
    (
        "william-wycherley_the-country-wife",
        "drama",
        "wycherley",
        "The Country Wife",
        1675,
        1675,
        "England",
    ),
    (
        "william-congreve_the-way-of-the-world",
        "drama",
        "congreve",
        "The Way of the World",
        1700,
        1700,
        "England",
    ),
    ("john-gay_the-beggars-opera", "drama", "gay", "The Beggar's Opera", 1728, 1728, "England"),
    (
        "oliver-goldsmith_she-stoops-to-conquer",
        "drama",
        "goldsmith",
        "She Stoops to Conquer",
        1773,
        1773,
        "Ireland",
    ),
    (
        "richard-brinsley-sheridan_the-school-for-scandal",
        "drama",
        "sheridan",
        "The School for Scandal",
        1780,
        1780,
        "Ireland",
    ),
    (
        "oscar-wilde_lady-windermeres-fan",
        "drama",
        "wilde",
        "Lady Windermere's Fan",
        1893,
        1893,
        "Ireland",
    ),
    ("oscar-wilde_an-ideal-husband", "drama", "wilde", "An Ideal Husband", 1899, 1899, "Ireland"),
    (
        "oscar-wilde_the-importance-of-being-earnest",
        "drama",
        "wilde",
        "The Importance of Being Earnest",
        1899,
        1899,
        "Ireland",
    ),
    (
        "george-bernard-shaw_arms-and-the-man",
        "drama",
        "shaw",
        "Arms and the Man",
        1898,
        1898,
        "Ireland",
    ),
    (
        "george-bernard-shaw_man-and-superman",
        "drama",
        "shaw",
        "Man and Superman",
        1903,
        1903,
        "Ireland",
    ),
    ("george-bernard-shaw_major-barbara", "drama", "shaw", "Major Barbara", 1907, 1907, "Ireland"),
    ("george-bernard-shaw_pygmalion", "drama", "shaw", "Pygmalion", 1914, 1914, "Ireland"),
    ("george-bernard-shaw_saint-joan", "drama", "shaw", "Saint Joan", 1924, 1924, "Ireland"),
    (
        "j-m-synge_the-playboy-of-the-western-world",
        "drama",
        "synge",
        "The Playboy of the Western World",
        1907,
        1907,
        "Ireland",
    ),
    (
        "eugene-oneill_the-hairy-ape",
        "drama",
        "oneill",
        "The Hairy Ape",
        1922,
        1922,
        "United States",
    ),
    ("william-shakespeare_poetry", "poems", "shakespeare", "Poetry", 1593, 1609, "England"),
    ("john-donne_poetry", "poems", "donne", "Poetry", 1633, 1633, "England"),
    ("john-milton_paradise-lost", "poems", "milton", "Paradise Lost", 1667, 1667, "England"),
    (
        "phillis-wheatley_poems-on-various-subjects-religious-and-moral",
        "poems",
        "wheatley",
        "Poems on Various Subjects, Religious and Moral",
        1773,
        1773,
        "United States",
    ),
    ("thomas-gray_poetry", "poems", "gray", "Poetry", 1747, 1775, "England"),
    ("lord-byron_don-juan", "poems", "byron", "Don Juan", 1819, 1824, "England"),
    ("john-keats_poetry", "poems", "keats", "Poetry", 1816, 1848, "England"),
    ("edgar-allan-poe_poetry", "poems", "poe", "Poetry", 1827, 1849, "United States"),
    (
        "elizabeth-barrett-browning_sonnets-from-the-portuguese",
        "poems",
        "browning",
        "Sonnets from the Portuguese",
        1850,
        1850,
        "England",
    ),
    ("matthew-arnold_poetry", "poems", "arnold", "Poetry", 1840, 1887, "England"),
    (
        "walt-whitman_leaves-of-grass",
        "poems",
        "whitman",
        "Leaves of Grass",
        1855,
        1892,
        "United States",
    ),
    (
        "alfred-lord-tennyson_idylls-of-the-king",
        "poems",
        "tennyson",
        "Idylls of the King",
        1859,
        1885,
        "England",
    ),
    ("edward-lear_nonsense-books", "poems", "lear", "Nonsense Books", 1846, 1877, "England"),
    ("oscar-wilde_poetry", "poems", "wilde", "Poetry", 1875, 1898, "Ireland"),
    ("robert-louis-stevenson_poetry", "poems", "stevenson", "Poetry", 1881, 1896, "Scotland"),
    ("w-b-yeats_poetry", "poems", "yeats", "Poetry", 1885, 1928, "Ireland"),
    (
        "edgar-lee-masters_spoon-river-anthology",
        "poems",
        "masters",
        "Spoon River Anthology",
        1914,
        1916,
        "United States",
    ),
    (
        "james-weldon-johnson_poetry",
        "poems",
        "james_weldon_johnson",
        "Poetry",
        1900,
        1927,
        "United States",
    ),
    ("edward-thomas_poetry", "poems", "thomas", "Poetry", 1916, 1918, "England"),
    ("wilfred-owen_poetry", "poems", "owen", "Poetry", 1918, 1920, "England"),
    ("thomas-hobbes_leviathan", "publicism", "hobbes", "Leviathan", 1651, 1651, "England"),
    (
        "john-locke_two-treatises-of-government",
        "publicism",
        "locke",
        "Two Treatises of Government",
        1689,
        1689,
        "England",
    ),
    (
        "david-hume_an-enquiry-concerning-human-understanding",
        "publicism",
        "hume",
        "An Enquiry Concerning Human Understanding",
        1748,
        1748,
        "Scotland",
    ),
    (
        "edmund-burke_reflections-on-the-revolution-in-france",
        "publicism",
        "burke",
        "Reflections on the Revolution in France",
        1790,
        1790,
        "Ireland",
    ),
    (
        "thomas-paine_the-rights-of-man",
        "publicism",
        "paine",
        "The Rights of Man",
        1791,
        1792,
        "England",
    ),
    (
        "mary-wollstonecraft_a-vindication-of-the-rights-of-woman",
        "publicism",
        "wollstonecraft",
        "A Vindication of the Rights of Woman",
        1792,
        1792,
        "England",
    ),
    (
        "benjamin-franklin_the-autobiography-of-benjamin-franklin",
        "publicism",
        "benjamin_franklin",
        "The Autobiography of Benjamin Franklin",
        1791,
        1868,
        "United States",
    ),
    (
        "thomas-de-quincey_confessions-of-an-english-opium-eater",
        "publicism",
        "de_quincey",
        "Confessions of an English Opium-Eater",
        1821,
        1821,
        "England",
    ),
    ("william-hazlitt_table-talk", "publicism", "hazlitt", "Table-Talk", 1821, 1822, "England"),
    (
        "thomas-carlyle_sartor-resartus",
        "publicism",
        "carlyle",
        "Sartor Resartus",
        1833,
        1834,
        "Scotland",
    ),
    (
        "charles-darwin_the-origin-of-species",
        "publicism",
        "darwin",
        "The Origin of Species",
        1859,
        1859,
        "England",
    ),
    ("ralph-waldo-emerson_essays", "publicism", "emerson", "Essays", 1841, 1844, "United States"),
    (
        "frederick-douglass_narrative-of-the-life-of-frederick-douglass",
        "publicism",
        "douglass",
        "Narrative of the Life of Frederick Douglass",
        1845,
        1845,
        "United States",
    ),
    ("henry-david-thoreau_walden", "publicism", "thoreau", "Walden", 1854, 1854, "United States"),
    ("john-stuart-mill_on-liberty", "publicism", "mill", "On Liberty", 1859, 1859, "England"),
    ("john-ruskin_unto-this-last", "publicism", "ruskin", "Unto This Last", 1860, 1860, "England"),
    (
        "walter-bagehot_the-english-constitution",
        "publicism",
        "bagehot",
        "The English Constitution",
        1865,
        1867,
        "England",
    ),
    (
        "matthew-arnold_culture-and-anarchy",
        "publicism",
        "arnold",
        "Culture and Anarchy",
        1867,
        1869,
        "England",
    ),
    (
        "jacob-riis_how-the-other-half-lives",
        "publicism",
        "riis",
        "How the Other Half Lives",
        1890,
        1890,
        "United States",
    ),
    (
        "booker-t-washington_up-from-slavery",
        "publicism",
        "washington",
        "Up from Slavery",
        1900,
        1901,
        "United States",
    ),
    (
        "hilaire-belloc_the-path-to-rome",
        "publicism",
        "belloc",
        "The Path to Rome",
        1902,
        1902,
        "England",
    ),
    (
        "william-james_the-varieties-of-religious-experience",
        "publicism",
        "william_james",
        "The Varieties of Religious Experience",
        1902,
        1902,
        "United States",
    ),
    ("g-k-chesterton_heretics", "publicism", "chesterton", "Heretics", 1905, 1905, "England"),
    (
        "joseph-conrad_the-mirror-of-the-sea",
        "publicism",
        "conrad",
        "The Mirror of the Sea",
        1904,
        1906,
        "England",
    ),
    (
        "ambrose-bierce_the-devils-dictionary",
        "publicism",
        "bierce",
        "The Devil's Dictionary",
        1906,
        1911,
        "United States",
    ),
    (
        "henry-adams_the-education-of-henry-adams",
        "publicism",
        "adams",
        "The Education of Henry Adams",
        1907,
        1907,
        "United States",
    ),
    (
        "jane-addams_twenty-years-at-hull-house",
        "publicism",
        "addams",
        "Twenty Years at Hull-House",
        1910,
        1910,
        "United States",
    ),
    (
        "lytton-strachey_eminent-victorians",
        "publicism",
        "strachey",
        "Eminent Victorians",
        1918,
        1918,
        "England",
    ),
]
# Parts outside of the body that belong to the work
EXTRA = {
    "edgar-allan-poe_the-narrative-of-arthur-gordon-pym-of-nantucket": ("prologue",),
    "nathaniel-hawthorne_the-scarlet-letter": ("introduction",),
    "mark-twain_the-adventures-of-tom-sawyer": ("conclusion",),
    "willa-cather_my-antonia": ("prologue",),
    "oliver-goldsmith_she-stoops-to-conquer": ("epilogue-1",),
}

XHTML = "{http://www.w3.org/1999/xhtml}"
OPF = "{http://www.idpf.org/2007/opf}"
TYPE = "{http://www.idpf.org/2007/ops}type"
HEADINGS = {f"{XHTML}{name}" for name in ("hgroup", "h1", "h2", "h3", "h4", "h5", "h6")}
BLOCKS = {f"{XHTML}{name}" for name in ("p", "li", "dt", "dd", "caption", "footer", "header")}
CONTAINERS = {
    f"{XHTML}{name}"
    for name in (
        "article", "blockquote", "div", "dl", "ol", "section", "table", "tbody", "tfoot", "thead",
        "tr", "ul",
    )
}  # fmt: skip
SKIPPED = {f"{XHTML}{name}" for name in ("figure", "img", "rt", "nav")}
SKIPPED_TYPES = {
    "backlink", "bibliography", "endnotes", "noteref", "z3998:annotation",
    "z3998:dramatis-personae", "z3998:editorial-note", "z3998:introductory-note",
}  # fmt: skip
# Characters of the typography: word joiners, soft hyphens, direction marks and the hair spaces
# between two quotation marks go, the other ones become plain
TYPOGRAPHY = str.maketrans(
    {
        "\u2060": "", "\u00ad": "", "\u200e": "", "\u200a": "", "\u00a0": " ", "\u2003": " ",
        "\u2011": "-",
    }
)  # fmt: skip


def fetch(book: str, cache: Path) -> Path:
    """Directory of a book, cloned once into the cache without its images"""
    path = cache / book
    if not (path / "src" / "epub" / "content.opf").is_file():
        clone = ["git", "clone", "--quiet", "--depth=1", "--filter=blob:none", "--sparse"]
        subprocess.run([*clone, URL.format(book=book), str(path)], check=True)
        files = ("/src/epub/text/*", "/src/epub/content.opf")
        sparse = ["git", "-C", str(path), "sparse-checkout", "set", "--no-cone"]
        subprocess.run([*sparse, *files], check=True)
    return path


def commit(path: Path) -> str:
    """Commit of the clone of a book"""
    result = subprocess.run(
        ["git", "-C", str(path), "rev-parse", "HEAD"], check=True, capture_output=True, text=True
    )
    return result.stdout.strip()


def types(element: ET.Element) -> set[str]:
    """Semantic types of an element"""
    return set((element.get(TYPE) or "").split())


def inline(element: ET.Element, is_direction: bool = False) -> str:
    """Text of an element, the line breaks of its verse kept"""
    if element.tag in SKIPPED or types(element) & SKIPPED_TYPES:
        return ""
    if element.tag == f"{XHTML}br":
        return "\n"
    is_outer = not is_direction and "z3998:stage-direction" in types(element)
    pieces = [re.sub(r"\s+", " ", element.text or "")]
    for child in element:
        pieces.append(inline(child, is_direction or is_outer))
        pieces.append(re.sub(r"\s+", " ", child.tail or ""))
    text = "".join(pieces)
    if is_outer and not re.fullmatch(r"\(.*\)", text.strip(), re.DOTALL):
        text = f"({text.strip()})"
    return text


def tidy(text: str) -> str:
    """Text without the spaces around its lines, the double ones and the empty lines"""
    lines = (re.sub(r" {2,}", " ", line).strip() for line in text.split("\n"))
    return "\n".join(line for line in lines if line)


def row(element: ET.Element) -> str:
    """Row of a table: a speech after the name of its character, other cells by a tabulation"""
    cells = [cell for cell in element if cell.tag in (f"{XHTML}td", f"{XHTML}th")]
    texts = ["\n".join(blocks(cell)) for cell in cells]
    if any("z3998:persona" in types(cell) for cell in cells):
        name, *speech = texts
        lines = [f"{name.upper().rstrip('.')}."] if name else []
        return "\n".join(lines + [text for text in speech if text])
    texts = [text for text in texts if text]
    if len(texts) == 1:
        return texts[0]
    return "\t".join(text.replace("\n", " ") for text in texts)


def blocks(element: ET.Element) -> list[str]:
    """Paragraphs, stanzas and headings of an element"""
    if element.tag in SKIPPED or types(element) & SKIPPED_TYPES:
        return []
    if element.tag in HEADINGS:
        parts = [part for part in element if part.tag in HEADINGS or part.tag == f"{XHTML}p"]
        text = "\n".join(tidy(inline(part).replace("\n", " ")) for part in parts or [element])
        return [text] if text else []
    if element.tag == f"{XHTML}tr":
        text = row(element)
        return [text] if text else []
    is_drama = any("z3998:persona" in types(cell) for cell in element.iter(f"{XHTML}td"))
    if element.tag == f"{XHTML}table" and not is_drama:
        rows = [text for child in element for text in blocks(child)]
        return ["\n".join(rows)] if rows else []
    has_blocks = any(
        child.tag in BLOCKS | HEADINGS or child.tag in CONTAINERS for child in element
    )
    if has_blocks:
        return [text for child in element for text in blocks(child)]
    text = tidy(inline(element))
    return [text] if text else []


def read(path: Path, book: str) -> str:
    """Text of the work of a book"""
    epub = path / "src" / "epub"
    package = ET.parse(epub / "content.opf").getroot()
    hrefs = {item.get("id"): item.get("href") for item in package.iter(f"{OPF}item")}
    texts = []
    for item in package.iter(f"{OPF}itemref"):
        file = epub / str(hrefs[item.get("idref")])
        page = file.read_text(encoding="utf-8").translate(TYPOGRAPHY)
        body = ET.fromstring(page).find(f"{XHTML}body")
        assert body is not None
        is_body = "bodymatter" in types(body) and file.stem != "halftitlepage"
        if is_body or file.stem in EXTRA.get(book, ()):
            texts += blocks(body)
    return "\n\n".join(texts) + "\n"


def pack(files: dict[str, bytes], archive: Path) -> None:
    """Writing the files to an archive, the same for the same files"""
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w:xz", format=tarfile.PAX_FORMAT) as tar:
        for name in sorted(files):
            info = tarfile.TarInfo(name)
            info.size, info.mode = len(files[name]), 0o644
            tar.addfile(info, io.BytesIO(files[name]))
    archive.parent.mkdir(parents=True, exist_ok=True)
    archive.write_bytes(buffer.getvalue())
    size = sum(map(len, files.values()))
    print(f"{archive}: {size / 1e6:.1f} MB of text, {archive.stat().st_size / 1e6:.1f} MB")
    print("sha256", sha256(archive.read_bytes()).hexdigest())


def main(cache: Path, output: Path) -> None:
    files: dict[str, bytes] = {}
    rows = []
    for work in WORKS:
        book, genre, key, title, year_from, year_to, country = work
        path = fetch(book, cache)
        name = f"{genre}/{key}/{book.split('_')[1]}.txt"
        files[f"{ROOT}/{name}"] = read(path, book).encode("utf-8")
        described = (genre, AUTHORS[key], title, year_from, year_to, country)
        fields = (name, *described, book, commit(path))
        rows.append(((GENRES.index(genre), key, year_from, name), "\t".join(map(str, fields))))
    lines = ["\t".join(COLUMNS), *(line for _, line in sorted(rows))]
    files[f"{ROOT}/metadata.tsv"] = ("\n".join(lines) + "\n").encode("utf-8")
    pack(files, output / f"{ROOT}.tar.xz")
    print(len(WORKS), "works,", len({work[2] for work in WORKS}), "authors")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))

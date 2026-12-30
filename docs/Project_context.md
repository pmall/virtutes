# Virtutes Herbarum — project context

Where this file and the data files disagree, the data files are right.

## The project

University research project (UCLy, research unit CONFLUENCE: Sciences et Humanités). Aim: extract from historical texts of all continents and eras every statement "plant X, prepared this way, is good for Y", keep each one tied to the page it comes from, and make plants and virtues comparable across texts, places and centuries. Long-term vision of the project lead: a database explorable by latitude, longitude and year, showing where distant cultures agree or contradict each other about a plant.

Team of four: data, AI and statistics (also partly biology); pharmacology; linguistics and anthropology; history. The project is also meant to show what AI and the university's GPU server bring to research, using small open models run locally rather than large commercial models over thousands of pages.

Pilot: six European works, worked on during 2027. Timeline of the presentation deck: launch October 2026, funding application (ANR) autumn 2027, other traditions from 2028.

Hardware: a laptop with an Intel Core Ultra 5 and no dedicated graphics card, for tests on samples; a server with an Nvidia RTX 6000 (96 GB) for bulk work.

## The catalogue

Five spreadsheets, one per continent, in [`catalogue/`](../catalogue/) (copies; the originals stay in the project's shared folder). Three rows per work: original, English translation, French translation. [`catalogue/catalogue_rows.csv`](../catalogue/catalogue_rows.csv) is the same content as one table.

| Continent | Works | With at least one open link |
|---|---|---|
| Europe | 81 | 64 |
| Asia | 71 | 35 |
| Americas | 44 | 24 |
| Africa | 20 | 16 |
| Oceania | 11 | 7 |
| **Total** | **227** | **146** |

- Scope: texts organised plant by plant that give virtues, up to 1900. Most entries are printed books, not handwritten manuscripts.
- 240 rows carry a link. The catalogue's own notes say every link remains to be verified; this has not been done.
- Ibn al-Baytar appears in three of the files.

## Three stages, and what AI brings to each

1. **Finding and obtaining the versions.** For each work, list every known edition and translation, choose the ones to use by the project's criteria, and download them.
2. **From the scans to the text.** For each chosen version, read its scans so that every line of text keeps its page and its place on the page image, and show the result in a viewer where a person checks it.
3. **From the texts to plants and virtues.** Find the plant entries, the uses, the plants' identities and the classes of virtues. Not started.

**Stage 1: an AI assistant searches and proposes.** Listing the editions of one work means searching library catalogues, bibliographies and digital libraries across the web, then checking each candidate against the criteria (complete, free of copyright, downloadable, good enough scans). This takes a person countless hours per work; an assistant does it in a fraction of that time. A search of this kind does not give the same result twice, so what makes it verifiable is what it leaves behind: the list of every version found, the rule that decided each choice, and for each downloaded file its exact address and checksum. Methods: [`Edition_mapping_method.md`](Edition_mapping_method.md), [`Version_selection_method.md`](Version_selection_method.md).

**Stage 2: one notebook per book, which anyone can run again.** The scans are read by open tools, on a laptop for a few pages, on a graphics card for a whole book: one finds the layout of each page, one reads each line. Each book then needs fixes of its own, since no two old books are laid out alike.

- **An AI assistant writes the notebook.** Fitting the steps to one book costs a person hours and is why projects usually avoid it; an assistant does it in minutes.
- **A person judges the result.** The viewer shows each page beside its text; a reading is good when a person looking at it says so.
- **Running the notebook needs no AI.** It starts from the exact files a library delivered, identified by their checksums, and the checksum of its final file is kept in git.

How this is done: [`Scan_to_viewer_flow.md`](Scan_to_viewer_flow.md); where the files are: [`Folder_structure.md`](Folder_structure.md).

## The pilot

Six works forming one lineage: Theophrastus, Dioscorides, Pliny → *Circa instans* → Mattioli → the "Petit Bauhin". They differ in form (Greek, Latin, Italian, Old and modern French; critical editions and old printings) but belong to a single tradition.

For each work, up to three versions are used: original language, English, French.

## The steps

| Step | Method | Result |
|---|---|---|
| Map every known version of a work | [`Edition_mapping_method.md`](Edition_mapping_method.md) | [`catalogue/Pilot_works_all_versions.csv`](../catalogue/Pilot_works_all_versions.csv) |
| Choose the versions to use | [`Version_selection_method.md`](Version_selection_method.md) | `catalogue/Pilot_selected_versions.csv` |
| Download them | [`Folder_structure.md`](Folder_structure.md) | The scans, in `library/<book>/source/`, and their list, in `notebooks/<book>/sources.csv` |
| Read the scans, fix what is proper to the book, make the viewer | [`Scan_to_viewer_flow.md`](Scan_to_viewer_flow.md) | In `library/<book>/`, the final file and the viewer |
| Make the book final and store it | [`library/README.txt`](../library/README.txt) | Six files, for the university's storage |
| Cut into plant entries, translate, extract the uses, identify the plants, classify the virtues, publish | Not yet defined; positions below, and [`Staub_2015_classification_summary.md`](Staub_2015_classification_summary.md) for the classification | |

## The presentation deck and the reference articles

- Deck: five aims (record, compare, trace transmission, confront with science, explore the untested). Rule: one record per use, proven by a literal quotation. Fields of a record: source; plant as written; use (part, preparation, vehicle, route, dose, indication, precautions); quotation and translation; origin of the knowledge; traceability; a separate science layer (cell, animal, clinical; validated, contradicted, discordant, not studied). Ethics: Nagoya Protocol, CARE principles, copyright. Estimate: 15,000 to 25,000 records for the pilot.
- Staub, Casu, Leonti 2016: 5,314 uses, 536 plant taxa, 924 drugs recorded by hand from Mattioli's 1568 Dioscorides; full data in its supplementary tables. Keeps the text's wording apart from the modern reading. The benchmark for the pilot.
- Staub et al. 2015: how to classify illnesses and remedies depending on the question asked. Summary and what the project takes from it: [`Staub_2015_classification_summary.md`](Staub_2015_classification_summary.md).
- Lardos et al. 2024: a method to judge which modern species a historical plant name means, worked on Dioscorides. An existing study to know and compare with, not a procedure the project follows. Summary and what the project may take from it: [`Lardos_2024_plant_identification_summary.md`](Lardos_2024_plant_identification_summary.md).
- Connelly et al. 2020: a 15th-century English medical text turned into a database, analysed as a network, then tested in the laboratory. (Not in [`references/`](../references/).)

## Positions taken in the preliminary study

Proposals, read only in part by the team; not decisions.

1. Central entity: the **use record**. Plants on three levels (name as written → plant concept → modern species, with a confidence); virtues on two (historical concept → modern category). Interpretation is stored apart from what the text says.
2. Extract from the original language; the translation is a control.
3. A record is rejected if its quotation is not found letter for letter in the text. Extraction is done twice independently; people see only the disagreements.
4. Record who copies whom, so that copies are not counted as independent agreement; weigh agreement by how specific the virtue is.
5. A record has several places and dates (composition, copy, habitat of the plant, cited source); keep them apart.
6. AI is central for reading, structuring, translating and extracting; it assists for plant identity and virtue classification. Expert time, not computer time, is the limit.
7. Small hand-made reference sets for each book, to measure quality.

## Undecided

- The exact fields of a use record. Suggestion: work one plant (wormwood) through all six works by hand first.
- Pivot language for comparison: English, French or both.
- Reference lists for species and for virtues (see the Staub 2015 summary for the virtues).
- What place and date mean on the map.
- How much validation time the specialists have.
- The database that will hold the text of the finished books, from their `text.jsonl`.
- The storage at the university for `library/`: a folder that a few people can reach, about 1.6 GB a book (projected from the demonstrations), mostly the scans. To ask for. Once its address is known, two commands are to be written: one that stores a finished book there, one that brings a book back, checks it against its `checksums.md5` in git and unpacks it, so that git and the storage together are enough to work from any computer. Whether a corrected book is stored beside the earlier one or in its place is to be decided (proposal: beside it). If the books are ever to be public, the terms of reuse of the scans are to be looked up (only their holders are recorded).
- The chapters on animals and minerals, in Dioscorides and Mattioli: to set apart from the plants.
- The death dates of editors and translators, on which the copyright rests, are from memory: not checked.

## Terms

- **Version**: one edition of a work (a distinct printing) or one manuscript, whatever its languages.
- **Slot**: one of the three places a version can fill for a work: original language, English, French.
- **Scan**: pictures of the pages of a book, as opposed to a **typed text**, a text available as characters.
- **Library**: in the documents, an institution that holds books; `library/` is the project's own folder of books.
- **Demonstration**: a few pages of a book, read to judge the result before reading the whole book.
- **Frozen book**: a finished book, whose files no longer change.
- **Final file**: `text.jsonl`, the one file that holds the text of a version, line by line, each line with its page and its place on the image.
- **Use record**: one statement that one plant, used one way, has one effect, with its quotation.
- **Emic / etic**: in the text's own terms / in modern scientific terms.
- **IIIF**: the standard interface libraries use to serve page images; a *manifest* lists the pages of one item.

# Structure

| Folder | What it holds |
| --- | --- |
| `constitution/` | The Constitution of the Republic of Liberia (1986), one file per article (`art-083.md`) |
| `codes/title-NN-<slug>/` | A title of the Liberian Code of Laws Revised, e.g. `codes/title-26-penal-law/`, `codes/title-01-civil-procedure-law/` |
| `acts/<year>/<slug>/` | A separate Act, by the year it took effect, e.g. `acts/2010/freedom-of-information-act/` |
| `executive-orders/<year>/<NNN>-<slug>/` | An Executive Order, by the year it took effect and its number |
| `regulations/<year>/<slug>/` | Regulations, rules, directives and orders of ministries, agencies, the Central Bank and the courts, by the year they took effect |
| `proclamations/<year>/<slug>/` | A Presidential proclamation with normative content |
| `resolutions/<year>/<slug>/` | A Joint Resolution of the Legislature |

Each folder holds one file per section (`sec-14-070.md` is § 14.70; `sec-012.md` is section 12), a `preamble.md` for
the text before the first section, and a `README.md` with the source and the section headings. No folder holds more
than 1,000 entries.

## Dates

Each version is one commit, dated 12:00 Africa/Monrovia (UTC+0) on the day it took effect, which its `In-force:`
trailer repeats; `In-force-basis:` says which words of the document give that day (for example an Act's "shall take
effect immediately upon publication into handbills" with the printed publication date). Before 1970, which git
cannot store, a commit is dated 1 January 1970 and the real day is in its subject and `In-force:` trailer. No date
in this repository is the day we downloaded anything; a document whose day its source does not give is held.

## Sources

The Constitution, the Penal Law, the Associations Law, the Commercial Code and the Freedom of Information Act come
from LiberLII pages read as Internet Archive copies (see REPRODUCE.md). Later additions are the PDFs Liberian
government agencies publish (the Liberia Land Authority's laws repository, the Executive Mansion, the Senate, the
Legislature, the Central Bank, the Liberia Revenue Authority, the Judiciary, regulators' and ministries' sites),
live or as Internet Archive copies of pages those sites no longer serve, and FAOLEX copies. The text is the PDF's
own text layer; for a scan without a usable one it is our own OCR (Tesseract 5.4, English), said in the commit's
`Text-source:` trailer and the folder's README, with OCR errors left as read; an OCR text below a 90% share of
known words, or with a run of garbage, is held. A copy that is not the issuer's own publication is tagged
`Source-status`.

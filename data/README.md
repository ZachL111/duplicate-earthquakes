# Data

All sources were read on 24 December 2026. The tables are plain CSV files in UTF-8.

| File | Rows | Contents |
|---|---:|---|
| `ncei_events.csv` | 6,651 | All entries of the NCEI/WDS list dated from the year 1 on: identifier, date, time (UTC), position, magnitude, deaths, place |
| `ncei_details.csv` | 20 | Detail records of the pairs tested: duplicate flag, publication flag, numbers of the cited references, comments without markup |
| `instrument_events_1929_1956.csv` | 27,002 | Events of the ISC Bulletin, and of the USGS catalogue from magnitude 5 |
| `instrument_events_later_pairs.csv` | 1,677 | USGS events around the pairs after 1955, from magnitude 4.3 |
| `pairs_by_offset.csv` | 201 | Figure 1: pairs of entries one year apart, by offset in days |
| `newspaper_counts.csv` | 3,049 | Articles found in each window of dates, by place and archive |
| `newspaper_queries.csv` | 16 | The exact search terms, and the length of the window after each date in days |
| `newspaper_pairs.csv` | 7 | The two dates compared for each place in Table 4, and what the articles after the wrong date are about |
| `contemporary_reports.csv` | 15 | The reports printed at the time, with links and the deciding words |
| `old_texts/` | 2 files | Machine-read text of the Javasche Courant of 12 July 1837 (page 1, one article) and of Sloane's letter of 1694 |

In `newspaper_counts.csv` the windows marked `event` start on one of the two dates of a pair
and have the length given in `newspaper_queries.csv`. For the 20th-century pairs every window
has 21 days and is marked `ordinary`, because the series itself starts on the listed dates.

## Sources and terms

- **NCEI/WDS Global Significant Earthquake Database**, NOAA National Centers for Environmental
  Information, [doi:10.7289/V5TD9V7K](https://doi.org/10.7289/V5TD9V7K). Unrestricted access.
- **International Seismological Centre**, On-line Bulletin,
  [doi:10.31905/D808B830](https://doi.org/10.31905/D808B830). Please cite the ISC when you use these events.
- **U.S. Geological Survey**, ANSS Comprehensive Catalog,
  [doi:10.5066/F7MS3QZH](https://doi.org/10.5066/F7MS3QZH). Public domain.
- **Delpher**, National Library of the Netherlands, [delpher.nl](https://www.delpher.nl), and
  **Papers Past**, National Library of New Zealand,
  [paperspast.natlib.govt.nz](https://paperspast.natlib.govt.nz). Only the numbers of articles are
  given here, and the text of one article of 1837.
- **H. Sloane**, letter in Philosophical Transactions 18 (1694), Early Journal Content on JSTOR,
  [archive.org/details/jstor-102439](https://archive.org/details/jstor-102439). Free to share for
  non-commercial purposes.

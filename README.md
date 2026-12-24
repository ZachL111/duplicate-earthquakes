# Nine earthquakes listed twice, one year apart, in the NCEI/WDS Global Significant Earthquake Database

**Zachary J. Lewis** | Independent researcher

[zachthinksmedia@gmail.com](mailto:zachthinksmedia@gmail.com) | December 2026

[Read the paper](duplicate-earthquakes.pdf) | [LaTeX source](duplicate-earthquakes.tex) | [Verifier](verify.py) | [Data](data/README.md)

## Result

The [Global Significant Earthquake Database](https://doi.org/10.7289/V5TD9V7K) of the
U.S. National Centers for Environmental Information lists destructive earthquakes from
antiquity to the present. Nine of its entries repeat an earthquake that is also listed
one year earlier or later. In each case the year of the first entry below is wrong and
the year of the second is right.

| Wrong entry | Listed date | Right entry | Right date | Place | Evidence |
|---|---|---|---|---|---|
| [1098](https://www.ngdc.noaa.gov/hazel/view/hazards/earthquake/event-more-info/1098) | 19 Feb 1687 | [1109](https://www.ngdc.noaa.gov/hazel/view/hazards/earthquake/event-more-info/1109) | 19 Feb 1688 | Jamaica | R |
| [1804](https://www.ngdc.noaa.gov/hazel/view/hazards/earthquake/event-more-info/1804) | 28 Nov 1837 | [6048](https://www.ngdc.noaa.gov/hazel/view/hazards/earthquake/event-more-info/6048) | 28 Nov 1836 | Bima, Sumbawa | R |
| [1989](https://www.ngdc.noaa.gov/hazel/view/hazards/earthquake/event-more-info/1989) | 22 Aug 1855 | [8153](https://www.ngdc.noaa.gov/hazel/view/hazards/earthquake/event-more-info/8153) | 22 Aug 1856 | Algeria | N |
| [3405](https://www.ngdc.noaa.gov/hazel/view/hazards/earthquake/event-more-info/3405) | 28 Jan 1930 | [3446](https://www.ngdc.noaa.gov/hazel/view/hazards/earthquake/event-more-info/3446) | 28 Jan 1931 | Korce, Albania | C, N, R |
| [3461](https://www.ngdc.noaa.gov/hazel/view/hazards/earthquake/event-more-info/3461) | 31 Mar 1930 | [3460](https://www.ngdc.noaa.gov/hazel/view/hazards/earthquake/event-more-info/3460) | 31 Mar 1931 | Managua, Nicaragua | C, N |
| [3520](https://www.ngdc.noaa.gov/hazel/view/hazards/earthquake/event-more-info/3520) | 21 May 1933 | [3489](https://www.ngdc.noaa.gov/hazel/view/hazards/earthquake/event-more-info/3489) | 21 May 1932 | El Salvador | C, N |
| [9900](https://www.ngdc.noaa.gov/hazel/view/hazards/earthquake/event-more-info/9900) | 12 Dec 1934 | [9232](https://www.ngdc.noaa.gov/hazel/view/hazards/earthquake/event-more-info/9232) | 12 Dec 1933 | Rabaul, New Britain | C, R |
| [3938](https://www.ngdc.noaa.gov/hazel/view/hazards/earthquake/event-more-info/3938) | 16 May 1950 | [3972](https://www.ngdc.noaa.gov/hazel/view/hazards/earthquake/event-more-info/3972) | 16 May 1951 | Southern Peru | C |
| [3949](https://www.ngdc.noaa.gov/hazel/view/hazards/earthquake/event-more-info/3949) | 5 Aug 1950 | [3914](https://www.ngdc.noaa.gov/hazel/view/hazards/earthquake/event-more-info/3914) | 5 Aug 1949 | Ecuador | C, N |

C: the instrumental catalogues of the International Seismological Centre and the U.S.
Geological Survey contain an earthquake at the right date and none at the wrong one.
N: newspapers report the earthquake after the right date only.
R: a report printed at the time fixes the year.

The wrong Managua entry adds 1,000 deaths to the year 1930. Three of the nine (1989, 3461
and 3949) carry a duplicate flag in the detail records of the database, without comment.
We found no earlier report that any of the other six has a wrong year.

## Files

| File | Contents |
|---|---|
| [duplicate-earthquakes.pdf](duplicate-earthquakes.pdf), [duplicate-earthquakes.tex](duplicate-earthquakes.tex) | The paper and its source |
| [verify.py](verify.py), [verification.txt](verification.txt) | Program that recomputes the counts in the paper, and its recorded output |
| [data/](data/README.md) | The list, the instrumental catalogues, the newspaper counts and the old reports, with sources and terms |
| [SHA256SUMS](SHA256SUMS) | File hashes for this copy |

## Reproduction

### Rebuild the PDF

Use Tectonic or a standard pdfLaTeX installation. Figure 1 is drawn from
`data/pairs_by_offset.csv` during the run.

```sh
tectonic duplicate-earthquakes.tex
```

or

```sh
pdflatex -halt-on-error duplicate-earthquakes.tex
pdflatex -halt-on-error duplicate-earthquakes.tex
```

### Reproduce the counts

Run the following with Python 3.9 or later (standard library only):

```sh
python3 -I -B verify.py
```

The program reads only the files in `data/`, compares the counts with the values printed in
the paper and takes a few seconds. Expected output is recorded in
[verification.txt](verification.txt).

## Status and disclosure

This is a research preprint. It has not been reviewed by a human expert, and the National
Centers for Environmental Information have not been contacted. The case for Bima rests on
one newspaper report and its reprints, and the case for Peru on the instrumental catalogues
alone. Section 8 of the paper lists the limitations.

Zachary J. Lewis is the sole author. The author credits **Claude Opus 5.6** and
**Claude Fable 5.2** (Anthropic) as AI research assistants. AI tools carried out the
archive searches, wrote the programs, and prepared the manuscript under the author's
direction. Separate AI sessions repeated the main test from the raw files and reviewed the
argument.

The code and the text are under the [MIT License](LICENSE). The data keep the terms of
their sources, see [data/README.md](data/README.md).

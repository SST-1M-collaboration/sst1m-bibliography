# SST-1M bibliography

BibTeX bibliography of publications related to the SST-1M (single-mirror small-size telescope) imaging atmospheric Cherenkov telescopes and their DigiCam camera: journal papers, conference proceedings and theses, from the CTA SST-1M prototype era to the stereoscopic system in Ondřejov.

- **[BIBLIOGRAPHY.md](BIBLIOGRAPHY.md)**: readable list grouped by theme, regenerated automatically by GitHub Actions whenever `sst1m.bib` changes.
- `latex/sst1m-bibliography.tex`: LaTeX document citing every entry; compiled in CI to check that `sst1m.bib` builds with BibTeX (the PDF is available as a workflow artifact).
- `sst1m.bib`: entries with at least one author who is or was a member of the SST-1M collaboration.
- Sources: INSPIRE-HEP, NASA ADS and the University of Geneva open archive, deduplicated by arXiv id, DOI and title.
- Entries with `note = {A VERIFIER ...}` still have incomplete metadata.

Main reference: SST-1M Collaboration, *The SST-1M imaging atmospheric Cherenkov telescope for gamma-ray astrophysics*, JCAP 02 (2025) 047, doi:10.1088/1475-7516/2025/02/047, arXiv:2409.11310.

Corrections and additions are welcome via pull request.

To force a theme for an entry, add `keywords = {observations}` (or `overview`, `telescope`, `camera`, `performance`, `prospects`, `thesis`) to it. Local build: `python tools/build_bibliography.py`.

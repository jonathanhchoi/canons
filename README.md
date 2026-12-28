# Canons and the Court: database website

A static website for exploring the canon dataset behind Jonathan H. Choi & Nina A. Mendelson, *Canons and the Court*, 136 Yale L.J. (forthcoming 2027). It is plain HTML/CSS/JavaScript with no build step and no server, hosted on GitHub Pages.

**Status:** preview. The site carries a `noindex` tag and isn't linked from anywhere public. Before the public launch:
- remove the `<meta name="robots" ...>` line in `docs/index.html`;
- remove the preview line: the `<p id="preview">` in `docs/index.html` and the code that fills it in `docs/assets/app.js`;
- fill in the paper link in `CONFIG`, at the top of `docs/assets/app.js`;
- update the license and archived release (DOI) under `data.page` in `docs/assets/copy.js`.

## Layout

| Path | What it is |
|---|---|
| `build/build_site.py` | Writes everything under `docs/data/` and `docs/downloads/` from the article's dataset. |
| `docs/index.html` | The page shell (hand-written, like the four files below). |
| `docs/assets/copy.js` | Every word on the site that is not data. Edit the text here; `{placeholders}` are filled in from `meta.json`. |
| `docs/assets/names.js` | Common names of canons ("surplusage," "Chevron deference"), used only by the search. |
| `docs/assets/app.js` | Pages, search and charts. |
| `docs/assets/style.css` | The design. |
| `docs/data/` | Generated JSON:<br>• `meta.json`, `canons.json`, `cases.json`, `justices.json`;<br>• `canon/CNxxxx.json`, the observations per canon;<br>• `case/NNN.json`, the observations per case;<br>• `detail/NNN.json`, the passage around each quotation, loaded on click. |
| `docs/downloads/` | Generated `canons.csv`, `observations.csv` and `canons.sqlite`. |

## Data

The site shows the dataset analyzed in the article: Supreme Court decisions through December 2026. The build stops if its totals differ from the article's Table 4. Inputs, all in the project folder on Google Drive under `outputs/`:

| Folder | What it supplies |
|---|---|
| `2026-12-26_dataset_freeze_v5` | The observations, the removed rows and why each was removed, and the Table 4 totals. |
| `2026-12-21_extension_2024_2026` | The text of the opinions after April 17, 2024, from the Supreme Court's website. |
| `2026-10-09_round4_v002` | The passage around each quotation, for earlier opinions. |
| `2026-12-24_public_release` | How each opinion treated each canon, and the checked links to the Court's PDFs (`code/check_opinion_links.py`). |

Only a window of about 1,800 characters around each quotation is shipped. The full opinion is a link to CourtListener or, for decisions after April 17, 2024, to the Court's website.

## Design

- The Court's words are set in TeX Gyre Schola, a free version of Century Schoolbook, the typeface the Court uses for its opinions (files and license notice in `docs/assets/fonts/`). Our words are set in Libre Franklin.
- Yellow marks what to look at: the words that reflect a canon, a search match, the current page or setting. It is the only color.
- Headings, dates and authors hang in the left margin, the text runs in one column, and statistics sit on the right. On tablets and phones the statistics fold away.

## Rebuild and preview

```bash
"/c/Users/Jon/AppData/Local/Programs/Python/Python313/python.exe" build/build_site.py
"/c/Users/Jon/AppData/Local/Programs/Python/Python313/python.exe" -m http.server 8765 --directory docs
```

Then open http://localhost:8765. To publish an update, commit and push; GitHub Pages redeploys automatically.

## Address

The site is at `https://jonathanhchoi.com/canons/`. The domain points to the `jonathanhchoi.github.io` repository, and GitHub serves every other project repository under it by name, so renaming this repository would move the site. All paths inside the site are relative.

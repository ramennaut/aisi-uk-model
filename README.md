# Do New AISIs Follow the UK Model?

This project asks whether AI safety institutes (AISIs) set up after the UK AISI copy its model. In the UK model, a technical unit tests labs' models before release but holds no legal powers over the labs. This repository holds the project's dataset, which covers 10 units up to October 31, 2026, and the code that builds the project's website.

By Jan Llenzl A. Dagohoy, mentored by Chris Schmitz, for SPAR Fall 2026.

Site: https://ramennaut.github.io/aisi-uk-model/

## Build the site

A Python script turns the data into plain HTML, CSS, and JavaScript. To build the site and preview it on your computer, install the requirements, run `build.py`, and start a local server.

```bash
pip install -r requirements.txt
python build.py
python -m http.server -d _site 8000
```

Then open http://localhost:8000. The pages also work without a server, so you can open `_site/index.html` directly.

## Repository layout

Each part of the site comes from one file or folder.

| Path | Contents | Edit it to change |
|---|---|---|
| `data/` | The dataset's 15 tables as CSV files | The data |
| `docs/codebook.md` | The codebook, shown on the site and included in the download | Column and code definitions |
| `content.toml` | The site's text, findings, and scrolling steps | The words on the site |
| `lib.py` | The code that loads the data and computes the numbers | What the site computes |
| `build.py` | The code that writes the pages and figures into `_site/` | What a page shows |
| `web/` | The stylesheet and scripts | The look and the scrolling behavior |

Every build writes `_site/` from scratch, so it is not tracked in git.

## Update the data

The charts and numbers are computed from the CSV files, so new data only needs a rebuild.

1. Replace the files in `data/`, keeping the column names.
2. Update `version` and `data_as_of` in `content.toml`, and edit any finding that changed.
3. Run `python build.py`.

## License

`LICENSE-DATA` puts the data in `data/` and the codebook under CC BY 4.0. You can reuse them if you credit the project. `LICENSE` puts the code under the MIT License.

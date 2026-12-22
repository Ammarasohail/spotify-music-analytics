# Track Notes | Spotify music analytics

[![Launch interactive dashboard](launch.svg)](https://track-notes-ammara.linendugong16.chatgpt.site)

**Version 2.0** · [Open Track Notes in your browser](https://track-notes-ammara.linendugong16.chatgpt.site)

The hosted edition runs in JavaScript and processes CSVs locally. To explore offline, download and extract the repository, then open browser/index.html. Keep the two JavaScript files beside it. The Python edition below includes a separate energy scatter plot and annual ranking chart.

**Ammara Sohail** · Python · pandas · SQLite · Streamlit

How did track length vary across decades? Which artists scored above their genre average? This interactive portfolio project extends my MSc Programming for Data Science work with a new dashboard, repeatable data preparation and a consistent ranking method.

![Mean length of tracks in the 2000s and 2010s](length.svg)

In the Spotify coursework sample, tracks from 2010–2019 averaged **21 seconds less** than tracks from 2000–2009. This describes the selected tracks only. Changes in genre mix or sample selection could account for some of the difference.

## Run the Python edition locally

Use Python 3.12 in a fresh virtual environment. Open a terminal in the project folder.

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

The app opens with **240 fictional tracks**. No account, API key or external database is required. Try changing the year range, comparing an artist with the genre average and checking how the top five change when the original study filters are enabled. Download the current selection from **Track data**.

## Reproduce the analysis

The source is the 2,000-row Spotify songs.csv supplied for module 24COP504, covering 1998–2020. The original CSV and coursework database are excluded. The demo illustrates the interface and will produce different results. If you have an authorised copy, select it in the Streamlit sidebar while running locally. Uploaded files are processed by the Streamlit server.

Required CSV fields are artist, song, genre, year, popularity, duration_ms, danceability, energy and speechiness. Use comma-separated genre tags within a quoted field, popularity from 0 to 100 and audio features from 0 to 1.

1. Trim text and exclude incomplete or invalid rows. Remove duplicates across the nine analysis fields. The supplied file yielded 1,941 records after removing 59 repeats, with 835 distinct artist labels.
2. Leave the study filters off. Select all genres and compare mean length for 2000–2009 and 2010–2019 separately. The chart uses track-level means, so years with more tracks contribute more.
3. Restore the full year range and enable study filters. Popularity above 50, speechiness from 0.33 through 0.66 and danceability above 0.20 leave 81 distinct records from 82 qualifying rows.
4. Genre comparisons count a track once per tag. Artist rankings use the unexpanded track records. A new in-memory SQLite database on each calculation prevents repeated imports from inflating counts.

## What makes an artist rank highly?

For each active year, the score is **0.70 × mean popularity + 30 × (artist track count / largest artist track count that year)**. Both contributions are bounded. The weights are a design choice favouring popularity. Duration is displayed separately because longer songs need not be more successful.

The top five have the highest mean scores across active years. Ties favour more active years, then more tracks. The yearly comparison line averages the selected leaders active that year. Check the Years column because a single strong year can outrank a long career.

## Project files

- app.py contains the dashboard and CSV export.
- analysis.py contains validation, genre handling and SQLite aggregation.
- demo.csv contains only fictional examples.
- test_analysis.py covers duplicate imports, missing columns, filter boundaries, multi-genre tracks and scoring. Run `python -m unittest -v` from this folder.

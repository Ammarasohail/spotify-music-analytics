"""Song analysis with an isolated SQLite database per selection."""
import sqlite3
from contextlib import closing
import pandas as pd

COLUMNS = 'artist song genre year popularity duration_ms danceability energy speechiness'.split()


def clean(raw):
    missing = set(COLUMNS) - set(raw)
    if missing:
        raise ValueError("Missing columns: " + ", ".join(sorted(missing)))
    data = raw[COLUMNS].copy()
    for key in COLUMNS[:3]:
        data[key] = data[key].astype('string').str.strip().replace('', pd.NA)
    for key in COLUMNS[3:]:
        data[key] = pd.to_numeric(data[key], errors='coerce')
    valid = (data.year.between(1900, 2100) & (data.year % 1 == 0)
             & data.popularity.between(0, 100) & data.duration_ms.between(1, 86400000))
    for key in ['danceability', 'energy', 'speechiness']:
        valid &= data[key].between(0, 1)
    data = data[valid].dropna()
    if data.empty:
        raise ValueError('No valid tracks remain. Check the CSV fields and ranges.')
    duplicates = int(data.duplicated().sum())
    data = data.drop_duplicates().reset_index(drop=True)
    data.year = data.year.astype(int)
    data['seconds'] = data.duration_ms / 1000
    return data, duplicates


def subset(data):
    return data[(data.popularity > 50) & data.speechiness.between(.33, .66)
                & (data.danceability > .2)]


def tags(data):
    expanded = data.assign(tag=data.genre.str.split(',')).explode('tag')
    expanded.tag = expanded.tag.str.strip()
    return expanded[expanded.tag != ''].drop_duplicates(['artist','song','year','tag',
                                                          'popularity','duration_ms',
                                                          'danceability','energy','speechiness'])


def ranking(data):
    with closing(sqlite3.connect(':memory:')) as db:
        data.to_sql('tracks', db, index=False)
        annual = pd.read_sql_query("""
            SELECT artist, year, COUNT(*) AS tracks, AVG(popularity) AS popularity
            FROM tracks GROUP BY artist, year
        """, db)
    annual['score'] = (.7 * annual.popularity + 30 * annual.tracks /
                       annual.groupby('year').tracks.transform('max'))
    summary = annual.groupby('artist').agg(
        Score=('score', 'mean'), Years=('year', 'size'), Tracks=('tracks', 'sum'))
    return summary.sort_values(['Score','Years','Tracks'], ascending=False), annual

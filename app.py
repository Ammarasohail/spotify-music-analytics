from pathlib import Path
import pandas as pd
import streamlit as st
from analysis import clean, subset, ranking, tags

st.set_page_config(page_title="Track Notes • Ammara Sohail", layout="wide")
st.markdown("""<style>
.block-container{padding-top:3.5rem;max-width:1450px}
.hero{padding:26px 32px;border-radius:18px;background:linear-gradient(112deg,#102440,#164952);color:white}
.hero b{color:#88edd5;font-size:12px;letter-spacing:3px}
.hero h1{color:white;font-size:44px;letter-spacing:-2px;padding:6px 0}
.hero span{color:#e1edf7}
</style>""", unsafe_allow_html=True)
st.markdown('''<div class="hero"><b>AMMARA SOHAIL　 /　 MUSIC ANALYTICS</b>
<h1>Track Notes</h1><span>Explore how sound, popularity and artist rankings vary by year.</span></div>''',
            unsafe_allow_html=True)
side = st.sidebar
side.header('Explore tracks')
file = side.file_uploader('Use your own songs.csv', type='csv')
try:
    raw = pd.read_csv(file if file is not None else Path(__file__).with_name('demo.csv'))
    data, duplicates = clean(raw)
except (ValueError, UnicodeError, pd.errors.ParserError) as error:
    st.error(str(error))
    st.stop()
side.caption('Uploaded CSV' if file else 'Fictional demo • 240 tracks')
lo, hi = int(data.year.min()), int(data.year.max())
a, b = side.slider('Release years', lo, hi, (lo, hi)) if lo < hi else (lo, hi)
view = data[data.year.between(a, b)]
if side.checkbox('Apply original study filters'):
    view = subset(view)
side.caption('Study filters use popularity > 50, speechiness 0.33–0.66 and danceability > 0.20.')
expanded = tags(view)
genre = side.selectbox('Genre', ['All genres'] + sorted(expanded.tag.unique()))
if genre != 'All genres':
    view = view.loc[expanded[expanded.tag == genre].index.unique()]
    expanded = expanded[expanded.tag == genre]
side.divider()
side.caption(f'{len(raw):,} rows read · {duplicates} duplicates removed · {len(raw)-len(data)-duplicates} invalid rows excluded')
st.caption(('Uploaded data' if file else 'Synthetic demo data') + f'   /   {a}–{b}   /   {genre}')
if view.empty or expanded.empty:
    st.info('No matching tracks. Widen the years or clear the study filters.')
    st.stop()
for box, label, value in zip(st.columns(4), ['Tracks','Artists','Mean popularity','Mean length'],
                              [len(view), view.artist.nunique(), f'{view.popularity.mean():.1f} / 100',
                               f'{view.seconds.mean():.0f} sec']):
    box.metric(label, value, border=True)
overview, artists, leaders, records = st.tabs(['Trends','Artist comparison','Top five','Track data'])
with overview:
    left, right = st.columns([3,2])
    with left:
        feature = st.selectbox('Annual average', ['danceability','energy','popularity','seconds'])
        series = view.groupby('year')[feature].mean().rename('Mean '+feature)
        series.index = series.index.astype(str)
        st.bar_chart(series, color='#108679', height=285)
        st.caption('Only years with matching tracks are shown. Each track has equal weight.')
    with right:
        st.subheader('Tracks by genre')
        counts = expanded.tag.value_counts().head(8).rename('Tracks')
        st.bar_chart(counts, horizontal=True, color='#5663C4', height=285)
        st.caption('Up to eight genres. A track may appear in multiple genres.')
    st.subheader('Energy and popularity')
    st.scatter_chart(view, x='energy', y='popularity', color='#108679')
    st.caption('Each point represents a track. Overlapping points can hide repeated values.')
with artists:
    name = st.selectbox('Artist', sorted(view.artist.unique()))
    own = expanded[expanded.artist == name].groupby('tag').popularity.agg(['mean','size'])
    own.columns = ['Artist','Tracks']
    own['Genre average'] = expanded.groupby('tag').popularity.mean()
    own['Difference'] = own.Artist - own['Genre average']
    st.bar_chart(own[['Artist','Genre average']], stack=False, color=['#108679','#5663C4'])
    st.dataframe(own.round(2))
    st.caption('Popularity is averaged across tracks. The genre average includes this artist.')
with leaders:
    summary, annual = ranking(view)
    st.subheader('Highest average annual scores')
    st.caption('70% popularity and 30% relative track count. Only active years count, so one-year artists can lead.')
    top = summary.head(5)
    st.dataframe(top.round(2))
    lines = annual.pivot(index='year', columns='artist', values='score')[top.index]
    lines['Top five mean'] = lines.mean(axis=1)
    lines.index = lines.index.astype(str)
    st.line_chart(lines, x_label='Year', y_label='Score')
    st.dataframe(lines.round(2))
with records:
    st.dataframe(view, hide_index=True)
    st.download_button('Download selection', view.to_csv(index=False), 'selection.csv', 'text/csv')

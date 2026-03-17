import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="OTT Analysis", layout="wide")

# ------------------ TITLE ------------------
st.title("📺 OTT Platform Analysis")

st.markdown("""
## 📊 Objective
Analyze and compare content strategies of Netflix, Amazon Prime, and Disney+.
""")
st.info("📌 Use filters on the left to explore content trends across platforms and years.")

# ------------------ LOAD DATA ------------------
netflix = pd.read_csv("data/netflix.csv")
amazon = pd.read_csv("data/amazon.csv")
disney = pd.read_csv("data/disney.csv")

# Add platform column
netflix['platform'] = 'Netflix'
amazon['platform'] = 'Amazon Prime'
disney['platform'] = 'Disney+'

# Combine datasets
df = pd.concat([netflix, amazon, disney], ignore_index=True)

# ------------------ DATA CLEANING ------------------
df.fillna("Unknown", inplace=True)
df['date_added'] = pd.to_datetime(df['date_added'], errors='coerce')
df['year_added'] = df['date_added'].dt.year

# Remove rows with missing year
df = df[df['year_added'].notna()]

# ------------------ SIDEBAR FILTERS ------------------
st.sidebar.header("Filters")

selected_platform = st.sidebar.multiselect(
    "Select Platform",
    df['platform'].unique(),
    default=list(df['platform'].unique())
)

year = st.sidebar.slider("Select Year", 2008, 2025, (2015, 2020))

# Apply filters (IMPORTANT: all at once)
filtered_df = df[
    (df['platform'].isin(selected_platform)) &
    (df['year_added'] >= year[0]) &
    (df['year_added'] <= year[1])
]

# If no data
if filtered_df.empty:
    st.warning("⚠️ No data available for selected filters. Try different filters.")
    st.stop()
st.subheader("📊 Key Metrics")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Content", len(filtered_df))
col2.metric("Movies", len(filtered_df[filtered_df['type'] == 'Movie']))
col3.metric("TV Shows", len(filtered_df[filtered_df['type'] == 'TV Show']))
col4.metric("Countries", filtered_df['country'].nunique())
# ------------------ GRAPH 1 ------------------
col1, col2 = st.columns(2)

with col1:
    st.subheader("Content Distribution")
    fig1 = px.histogram(filtered_df, x='platform', color='platform')
    st.plotly_chart(fig1)

    # Dynamic insight
    platform_counts = filtered_df['platform'].value_counts()
    top_platform = platform_counts.idxmax()
    st.write(f"{top_platform} has the highest content.")

with col2:
    st.subheader("Movies vs TV Shows")
    fig2 = px.histogram(filtered_df, x='type', color='platform', barmode='group')
    st.plotly_chart(fig2)

    type_counts = filtered_df.groupby(['platform', 'type']).size().reset_index(name='count')
    top_type = type_counts.loc[type_counts['count'].idxmax()]
    st.write(f"{top_type['platform']} has the most {top_type['type']}.")
# ------------------ GRAPH 3 ------------------
st.subheader("Content Growth Over Time")

growth = filtered_df.groupby(['year_added', 'platform']).size().reset_index(name='count')

fig3 = px.line(growth, x='year_added', y='count', color='platform')
st.plotly_chart(fig3)

latest_year = growth['year_added'].max()
st.write(f"Content peaked around {int(latest_year)} in selected range.")
# ------------------ GRAPH 4 ------------------
st.subheader("Top Genres")

df_genre = filtered_df.copy()
df_genre['listed_in'] = df_genre['listed_in'].str.split(',')
df_genre = df_genre.explode('listed_in')

top_genres = df_genre['listed_in'].value_counts().head(10)

fig4 = px.bar(
    x=top_genres.index.tolist(),
    y=top_genres.values.tolist(),
    labels={'x': 'Genre', 'y': 'Count'}
)
st.plotly_chart(fig4)

# ✅ Dynamic insight
if not top_genres.empty:
    top_genre = top_genres.index[0]
    st.write(f"Most popular genre is {top_genre}.")

# ------------------ GRAPH 5 ------------------
st.subheader("Top Countries")

df_country = filtered_df.copy()
df_country['country'] = df_country['country'].str.split(',')
df_country = df_country.explode('country')

top_countries = df_country['country'].value_counts().head(10)

fig5 = px.bar(
    x=top_countries.index.tolist(),
    y=top_countries.values.tolist(),
    labels={'x': 'Country', 'y': 'Count'}
)
st.plotly_chart(fig5)

# ✅ Dynamic insight
if not top_countries.empty:
    top_country = top_countries.index[0]
    st.write(f"Most content is produced in {top_country}.")
# ------------------ GRAPH 6 ------------------
st.subheader("Release Year Distribution")

fig6 = px.box(filtered_df, x='platform', y='release_year')
st.plotly_chart(fig6)

st.write("Recent years show higher content production.")
# ------------------ END ------------------
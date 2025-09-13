import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from wordcloud import WordCloud

# -------------------------
# Load and clean data
# -------------------------
@st.cache_data
def load_data():
    try:
        df = pd.read_csv("metadata.csv")

        # If publish_time exists, use it to create 'year'
        if "publish_time" in df.columns:
            df['publish_time'] = pd.to_datetime(df['publish_time'], errors='coerce')
            df['year'] = df['publish_time'].dt.year
        else:
            # fallback if no publish_time column
            st.warning("⚠️ No 'publish_time' column found. Using index as year.")
            df['year'] = pd.Series([2020] * len(df))  # dummy year

        # If abstract exists, calculate word count
        if "abstract" in df.columns:
            df['abstract_word_count'] = df['abstract'].fillna("").apply(lambda x: len(x.split()))
        else:
            df['abstract_word_count'] = 0

        return df

    except pd.errors.EmptyDataError:
        st.error("⚠️ The file `metadata.csv` is empty or invalid.")
        return pd.DataFrame()

df = load_data()

# -------------------------
# Streamlit UI
# -------------------------
st.title("📊 CORD-19 Data Explorer")
st.write("A simple Streamlit app for exploring COVID-19 research papers metadata.")

if not df.empty:
    # Year filter with single-year fix
    min_year, max_year = int(df['year'].min()), int(df['year'].max())

    if min_year == max_year:
        st.info(f"📅 All papers are from the year {min_year}.")
        filtered = df
    else:
        year_range = st.slider("Select Year Range", min_year, max_year, (min_year, max_year))
        filtered = df[(df['year'] >= year_range[0]) & (df['year'] <= year_range[1])]

    # -------------------------
    # Visualizations
    # -------------------------
    # Publications over time
    st.subheader("Publications Over Time")
    year_counts = filtered['year'].value_counts().sort_index()
    fig, ax = plt.subplots()
    sns.barplot(x=year_counts.index, y=year_counts.values, color="skyblue", ax=ax)
    plt.xticks(rotation=45)
    st.pyplot(fig)

    # Top journals
    if "journal" in df.columns:
        st.subheader("Top Journals")
        top_journals = filtered['journal'].value_counts().head(10)
        st.bar_chart(top_journals)
    else:
        st.info("No 'journal' column found in dataset.")

    # Word cloud of titles
    if "title" in df.columns:
        st.subheader("Word Cloud of Paper Titles")
        text = " ".join(filtered['title'].dropna().astype(str))
        if text:
            wordcloud = WordCloud(width=800, height=400, background_color="white").generate(text)
            fig, ax = plt.subplots(figsize=(10, 5))
            ax.imshow(wordcloud, interpolation="bilinear")
            ax.axis("off")
            st.pyplot(fig)
        else:
            st.write("No titles available for selected range.")
    else:
        st.info("No 'title' column found in dataset.")

    # Show sample data
    st.subheader("Sample Data")
    st.dataframe(filtered.head(10))
else:
    st.stop()

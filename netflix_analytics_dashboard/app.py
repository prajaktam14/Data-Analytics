import streamlit as st
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from io import BytesIO
import openpyxl

# --- Sidebar Branding ---
st.sidebar.image("images/netflix_logo.png", width=180)   # Logo at top of sidebar
st.sidebar.header("Filters")

# --- Main Page Header ---
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    st.image("images/netflix_logo.png", width=200)  # Logo centered above title

st.markdown(
    "<h1 style='text-align:center; color:black;'>Netflix Analytics Dashboard</h1>",
    unsafe_allow_html=True
)
st.write("Welcome! Explore insights into Netflix data with a clean, professional design.")

# --- Load Dataset with Caching ---
@st.cache_data
def load_data():
    return pd.read_csv("data/cleaned_netflix.csv")

df = load_data()

# --- Sidebar Filters ---
content_type = st.sidebar.multiselect("Select Type", df['type'].unique())
year_range = st.sidebar.slider(
    "Select Year Range",
    int(df['year_added'].min()),
    int(df['year_added'].max()),
    (2015, 2020)
)

# Apply filters
filtered_df = df.copy()
if content_type:
    filtered_df = filtered_df[filtered_df['type'].isin(content_type)]
filtered_df = filtered_df[
    (filtered_df['year_added'] >= year_range[0]) &
    (filtered_df['year_added'] <= year_range[1])
]

# Search bar
st.sidebar.header("Search")
search_query = st.sidebar.text_input("Search by Title or Director")
if search_query:
    filtered_df = filtered_df[
        filtered_df['title'].str.contains(search_query, case=False, na=False) |
        filtered_df['director'].str.contains(search_query, case=False, na=False)
    ]

# --- Visualizations ---
st.subheader("Movies vs TV Shows")
fig, ax = plt.subplots()
sns.countplot(data=filtered_df, x='type', palette='Set2', ax=ax)
plt.tight_layout()
st.pyplot(fig)

st.subheader("Titles Added Over Time")
fig, ax = plt.subplots()
filtered_df['year_added'].value_counts().sort_index().plot(kind='line', marker='o', ax=ax)
plt.tight_layout()
st.pyplot(fig)

st.subheader("Top 10 Genres")
fig, ax = plt.subplots()
filtered_df['listed_in'].value_counts().head(10).plot(kind='barh', color='skyblue', ax=ax)
plt.tight_layout()
st.pyplot(fig)

st.subheader("Top 10 Countries")
fig, ax = plt.subplots()
filtered_df['country'].value_counts().head(10).plot(kind='bar', color='orange', ax=ax)
plt.xticks(rotation=45)
plt.tight_layout()
st.pyplot(fig)

st.subheader("Ratings Distribution")
fig, ax = plt.subplots()
sns.countplot(
    data=filtered_df,
    x='rating',
    order=filtered_df['rating'].value_counts().index,
    palette='coolwarm',
    ax=ax
)
plt.xticks(rotation=45)
plt.tight_layout()
st.pyplot(fig)

# --- Export Filtered Data ---
st.subheader("Download Filtered Data")

# CSV export
csv = filtered_df.to_csv(index=False).encode('utf-8')
st.download_button(
    label="Download as CSV",
    data=csv,
    file_name="filtered_netflix.csv",
    mime="text/csv"
)

# Excel export (in-memory, no disk writes)
buffer = BytesIO()
with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
    filtered_df.to_excel(writer, index=False)
st.download_button(
    label="Download as Excel",
    data=buffer.getvalue(),
    file_name="filtered_netflix.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)

# --- Footer ---
st.markdown("<hr style='border:1px solid #E50914;'>", unsafe_allow_html=True)
st.markdown(
    "<p style='text-align:center; color:gray;'>© 2026 Netflix Analytics Dashboard | Built by <b>Prajakta Murade</b></p>",
    unsafe_allow_html=True
)
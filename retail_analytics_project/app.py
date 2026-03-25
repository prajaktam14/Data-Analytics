import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# -------------------------------
# Apply Seaborn Styling Globally
# -------------------------------
sns.set_theme(style="whitegrid", font_scale=1.1)
brand_colors = ["#008080", "#FF7F0E", "#4C4C4C", "#1F77B4", "#2CA02C"]
sns.set_palette(sns.color_palette(brand_colors))

# -------------------------------
# Load Data
# -------------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("data/Sample - Superstore.csv", encoding="latin1")
    df['Order Date'] = pd.to_datetime(df['Order Date'])
    return df

df = load_data()

# -------------------------------
# Sidebar Filters
# -------------------------------
st.sidebar.header("Filters")

region_options = ["All"] + list(df['Region'].unique())
selected_region = st.sidebar.selectbox("Select Region", region_options)

category_options = ["All"] + list(df['Category'].unique())
selected_category = st.sidebar.selectbox("Select Category", category_options)

min_date = df['Order Date'].min()
max_date = df['Order Date'].max()
selected_dates = st.sidebar.date_input("Select Date Range", [min_date, max_date])

# Apply filters
filtered_df = df.copy()
if selected_region != "All":
    filtered_df = filtered_df[filtered_df['Region'] == selected_region]
if selected_category != "All":
    filtered_df = filtered_df[filtered_df['Category'] == selected_category]
if isinstance(selected_dates, list) and len(selected_dates) == 2:
    start_date, end_date = selected_dates
    filtered_df = filtered_df[
        (filtered_df['Order Date'] >= pd.to_datetime(start_date)) &
        (filtered_df['Order Date'] <= pd.to_datetime(end_date))
    ]

# -------------------------------
# Sidebar Navigation
# -------------------------------
st.sidebar.title("Navigation")
page = st.sidebar.radio("Go to", ["Overview", "Trends", "Products", "Profitability"])

# -------------------------------
# Overview Page
# -------------------------------
if page == "Overview":
    st.title("📊 Retail Sales Overview")
    st.metric("Total Sales", f"${filtered_df['Sales'].sum():,.0f}")
    st.metric("Total Profit", f"${filtered_df['Profit'].sum():,.0f}")
    st.metric("Total Orders", f"{filtered_df.shape[0]}")

# -------------------------------
# Trends Page (Line Chart)
# -------------------------------
elif page == "Trends":
    st.title("📈 Sales Trends")
    monthly_sales = filtered_df.groupby(filtered_df['Order Date'].dt.to_period("M"))['Sales'].sum().reset_index()
    monthly_sales['Order Date'] = monthly_sales['Order Date'].dt.to_timestamp()

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(monthly_sales['Order Date'], monthly_sales['Sales'], marker='o')
    ax.set_title("Monthly Sales Trend")
    ax.set_xlabel("Month")
    ax.set_ylabel("Sales")
    plt.xticks(rotation=45)
    plt.tight_layout()
    st.pyplot(fig)

# -------------------------------
# Products Page (Bar Chart)
# -------------------------------
elif page == "Products":
    st.title("🛒 Top Products")
    top_products = filtered_df.groupby("Sub-Category")["Sales"].sum().sort_values(ascending=False).head(10)

    fig, ax = plt.subplots(figsize=(10, 5))
    top_products.plot(kind="bar", ax=ax)
    ax.set_title("Top 10 Products by Sales")
    ax.set_xlabel("Sub-Category")
    ax.set_ylabel("Sales")
    plt.xticks(rotation=45)
    plt.tight_layout()
    st.pyplot(fig)

# -------------------------------
# Profitability Page (Scatter Plot)
# -------------------------------
elif page == "Profitability":
    st.title("💰 Profit vs Discount")
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.scatterplot(x="Discount", y="Profit", data=filtered_df, ax=ax)
    ax.set_title("Profit vs Discount")
    plt.tight_layout()
    st.pyplot(fig)
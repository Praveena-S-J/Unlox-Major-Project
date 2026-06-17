import streamlit as st
import pandas as pd
import plotly.express as px

# =====================================================
# PAGE CONFIG
# =====================================================

st.set_page_config(
    page_title="Retail Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Retail Sales Analytics & AI-Powered Sales Forecasting System")

# =====================================================
# LOAD DATA
# =====================================================

try:
    df = pd.read_excel("Retail_Sales_Dataset.xlsx")

    # Clean column names
    df.columns = (
        df.columns
        .str.strip()
        .str.replace(" ", "_")
    )

except FileNotFoundError:
    st.error("❌ Retail_Sales_Data.xlsx file not found.")
    st.info("Place the Excel file in the same folder as app.py")
    st.stop()

except Exception as e:
    st.error(f"❌ Error loading file: {e}")
    st.stop()

# =====================================================
# REQUIRED COLUMNS CHECK
# =====================================================

required_columns = [
    "Date",
    "Store_Location",
    "Product_Category",
    "Revenue",
    "Units_Sold",
    "Store_Rating",
    "Promotion_Applied",
    "Payment_Mode",
    "Brand"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    st.error(
        f"❌ Missing columns in dataset: {', '.join(missing_columns)}"
    )
    st.write("Available Columns:")
    st.write(df.columns.tolist())
    st.stop()

# =====================================================
# DATA PREPROCESSING
# =====================================================

df["Date"] = pd.to_datetime(
    df["Date"],
    errors="coerce"
)

df = df.dropna(subset=["Date"])

# =====================================================
# SIDEBAR FILTERS
# =====================================================

st.sidebar.header("🔍 Filters")

store = st.sidebar.selectbox(
    "Select Store",
    ["All"] + sorted(df["Store_Location"].dropna().unique().tolist())
)

category = st.sidebar.selectbox(
    "Select Category",
    ["All"] + sorted(df["Product_Category"].dropna().unique().tolist())
)

# =====================================================
# FILTER DATA
# =====================================================

filtered_df = df.copy()

if store != "All":
    filtered_df = filtered_df[
        filtered_df["Store_Location"] == store
    ]

if category != "All":
    filtered_df = filtered_df[
        filtered_df["Product_Category"] == category
    ]

if filtered_df.empty:
    st.warning("⚠️ No data available for selected filters.")
    st.stop()

# =====================================================
# KPI SECTION
# =====================================================

st.subheader("📌 Key Performance Indicators")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "💰 Total Revenue",
        f"₹{filtered_df['Revenue'].sum():,.0f}"
    )

with col2:
    st.metric(
        "📦 Units Sold",
        f"{filtered_df['Units_Sold'].sum():,.0f}"
    )

with col3:
    st.metric(
        "⭐ Average Store Rating",
        f"{filtered_df['Store_Rating'].mean():.2f}"
    )

# =====================================================
# REVENUE BY STORE
# =====================================================

st.subheader("🏪 Revenue by Store")

store_sales = (
    filtered_df.groupby("Store_Location")["Revenue"]
    .sum()
    .reset_index()
)

fig1 = px.bar(
    store_sales,
    x="Store_Location",
    y="Revenue",
    text_auto=".2s",
    title="Revenue by Store"
)

st.plotly_chart(fig1, use_container_width=True)

# =====================================================
# CATEGORY CONTRIBUTION
# =====================================================

st.subheader("🛒 Product Category Contribution")

category_sales = (
    filtered_df.groupby("Product_Category")["Revenue"]
    .sum()
    .reset_index()
)

fig2 = px.pie(
    category_sales,
    names="Product_Category",
    values="Revenue",
    hole=0.4
)

st.plotly_chart(fig2, use_container_width=True)

# =====================================================
# MONTHLY SALES TREND
# =====================================================

st.subheader("📈 Monthly Revenue Trend")

filtered_df["Month"] = (
    filtered_df["Date"]
    .dt.to_period("M")
    .astype(str)
)

monthly_sales = (
    filtered_df.groupby("Month")["Revenue"]
    .sum()
    .reset_index()
)

fig3 = px.line(
    monthly_sales,
    x="Month",
    y="Revenue",
    markers=True,
    title="Monthly Revenue Trend"
)

st.plotly_chart(fig3, use_container_width=True)

# =====================================================
# PROMOTION IMPACT
# =====================================================

st.subheader("🎯 Promotion Impact")

promo_sales = (
    filtered_df.groupby("Promotion_Applied")["Revenue"]
    .mean()
    .reset_index()
)

fig4 = px.bar(
    promo_sales,
    x="Promotion_Applied",
    y="Revenue",
    text_auto=".2s",
    title="Average Revenue by Promotion"
)

st.plotly_chart(fig4, use_container_width=True)

# =====================================================
# PAYMENT MODE ANALYSIS
# =====================================================

st.subheader("💳 Payment Mode Analysis")

payment_sales = (
    filtered_df.groupby("Payment_Mode")["Revenue"]
    .sum()
    .reset_index()
)

fig5 = px.bar(
    payment_sales,
    x="Payment_Mode",
    y="Revenue",
    text_auto=".2s",
    title="Revenue by Payment Mode"
)

st.plotly_chart(fig5, use_container_width=True)

# =====================================================
# TOP 10 BRANDS
# =====================================================

st.subheader("🏆 Top 10 Brands")

brand_sales = (
    filtered_df.groupby("Brand")["Revenue"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
    .reset_index()
)

fig6 = px.bar(
    brand_sales,
    x="Brand",
    y="Revenue",
    text_auto=".2s",
    title="Top 10 Brands by Revenue"
)

st.plotly_chart(fig6, use_container_width=True)

# =====================================================
# DATASET PREVIEW
# =====================================================

st.subheader("📄 Dataset Preview")

st.dataframe(
    filtered_df.head(20),
    use_container_width=True
)

# =====================================================
# DOWNLOAD FILTERED DATA
# =====================================================

csv = filtered_df.to_csv(index=False)

st.download_button(
    label="⬇ Download Filtered Data",
    data=csv,
    file_name="filtered_retail_data.csv",
    mime="text/csv"
)

# =====================================================
# FOOTER
# =====================================================

st.markdown("---")

st.success(
    "✅ Retail Analytics Dashboard Successfully Loaded"
)
import streamlit as st
import pandas as pd

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="Battery Model Finder", page_icon="🔋", layout="wide")


@st.cache_data
def load_data(file_path):
    df_raw = pd.read_excel(file_path, sheet_name="Table 1")

    parsed = []
    current_brand = "General"

    for _, row in df_raw.iterrows():
        val0 = str(row.iloc[0]).strip() if pd.notna(row.iloc[0]) else ""
        val1 = str(row.iloc[1]).strip() if pd.notna(row.iloc[1]) else ""
        val2 = str(row.iloc[2]).strip() if pd.notna(row.iloc[2]) else ""
        val3 = str(row.iloc[3]).strip() if pd.notna(row.iloc[3]) else ""
        val4 = str(row.iloc[4]).strip() if pd.notna(row.iloc[4]) else ""
        val5 = str(row.iloc[5]).strip() if pd.notna(row.iloc[5]) else ""

        if not val0 and not val1 and not val2:
            continue
        if "POLYMER BATTERY" in val0 or "MOB -->" in val0 or "S. NO." in val0:
            continue

        # Detect Brand category headers
        if val0 != "" and val1 == "" and val2 == "":
            current_brand = val0
            continue

        # Detect valid battery rows
        if val1 != "" and val1.upper() != "MODEL":
            parsed.append({
                "Brand": current_brand,
                "Model": val1,
                "Battery Code": val2 if val2 not in ["nan", ""] else "-",
                "Capacity (mAh)": val3 if val3 not in ["nan", ""] else "-",
                "Rate (₹)": val4 if val4 not in ["nan", "0.0", "0", ""] else "-",
                "Retail Price (₹)": val5 if val5 not in ["nan", "0.0", "0", ""] else "-"
            })

    return pd.DataFrame(parsed)


# --- LOAD DATA ---
# Ensure your Excel file is in the same directory as this script
FILE_NAME = "1-AANK PRICE LIST UPDATE AUGUST-2026 (Recovered)(AutoRecovered).xlsx"

try:
    df = load_data(FILE_NAME)
except Exception:
    st.info("Upload your price list Excel file to get started:")
    uploaded_file = st.file_uploader("Choose the Excel file", type=["xlsx", "xls"])
    if uploaded_file:
        df = load_data(uploaded_file)
    else:
        st.stop()

# --- HEADER & METRICS ---
st.title("🔋 Mobile Battery Finder & Price List")
st.caption("Search across 550+ models, check compatible battery codes, power capacity, and prices.")

col1, col2, col3 = st.columns(3)
col1.metric("Total Battery Models", len(df))
col2.metric("Total Brands", df["Brand"].nunique())
col3.metric("Top Brand", df["Brand"].value_counts().index[0])

st.divider()

# --- SEARCH & FILTER CONTROLS ---
search_col, brand_col = st.columns([2, 1])

with search_col:
    search_query = st.text_input("🔍 Search by Model Name or Battery Code:",
                                 placeholder="e.g. Note 8, Poco F1, BN48, iPhone 11...")

with brand_col:
    brands = ["All Brands"] + sorted(df["Brand"].unique().tolist())
    selected_brand = st.selectbox("🏷️ Filter by Brand:", brands)

# --- FILTERING LOGIC ---
filtered_df = df.copy()

if selected_brand != "All Brands":
    filtered_df = filtered_df[filtered_df["Brand"] == selected_brand]

if search_query:
    q = search_query.strip().lower()
    filtered_df = filtered_df[
        filtered_df["Model"].str.lower().str.contains(q, na=False) |
        filtered_df["Battery Code"].str.lower().str.contains(q, na=False) |
        filtered_df["Brand"].str.lower().str.contains(q, na=False)
        ]

# --- DISPLAY RESULTS ---
st.subheader(f"Results ({len(filtered_df)} found)")

if filtered_df.empty:
    st.warning("No battery models matched your search. Try adjusting your query or brand filter.")
else:
    st.dataframe(
        filtered_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Brand": st.column_config.TextColumn("Brand", width="medium"),
            "Model": st.column_config.TextColumn("Device Model", width="large"),
            "Battery Code": st.column_config.TextColumn("Battery Code", width="medium"),
            "Capacity (mAh)": st.column_config.TextColumn("Capacity (mAh)", width="small"),
            "Rate (₹)": st.column_config.TextColumn("Rate (₹)", width="small"),
            "Retail Price (₹)": st.column_config.TextColumn("Price (₹)", width="small"),
        }
    )
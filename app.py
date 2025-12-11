import streamlit as st
import pandas as pd

# -----------------------------------
# PAGE SETTINGS
# -----------------------------------
st.set_page_config(
    page_title="123 Pollachi AC - SIR 2002 Search",
    layout="wide"
)

# Mobile CSS
st.markdown("""
    <style>
        .block-container { padding-top: 1rem; padding-left: 0.5rem; padding-right: 0.5rem; }
        input[type="text"] { font-size: 1.1rem; }
        button[kind="secondary"] { width: 100%; }
    </style>
""", unsafe_allow_html=True)

# -----------------------------------
# PAGE TITLES
# -----------------------------------
st.title("🗳️ 123 பொள்ளாச்சி சட்டமன்ற தொகுதி (Pollachi Assembly Constituency)")
st.subheader("🔍 வாக்காளர் விவரம் - 2002 (Voter Details - 2002)")

# -----------------------------------
# LOAD DATA
# -----------------------------------
@st.cache_data(show_spinner=True)
def load_data():
    try:
        df = pd.read_excel("old_data.xlsx")
    except Exception as e:
        st.error(f"Excel கோப்பை ஏற்ற முடியவில்லை (Failed to load Excel file): {e}")
        return pd.DataFrame()

    df["FM_NAME_V2"] = df["FM_NAME_V2"].astype(str).str.strip()
    df["RLN_FM_NM_V2"] = df["RLN_FM_NM_V2"].astype(str).str.strip()
    df["2002 AC No"] = df["2002 AC No"].astype(str).str.strip()
    df["2002 Part No"] = df["2002 Part No"].astype(str).str.strip()

    return df

df = load_data()
if df.empty:
    st.stop()

# -----------------------------------
# INPUT SECTION
# -----------------------------------
st.markdown("### 📝 விவரங்களை உள்ளிடவும் (Enter Details)")

voter_name = st.text_input("வாக்காளர் பெயர் (Tamil Only)")
relation_name = st.text_input("தந்தை / கணவர் பெயர் (Tamil Only)")

old_ac = st.text_input("📌 பழைய சட்டமன்ற எண் (Old Assembly No - 2002 AC No)")
old_part = st.text_input("📌 பழைய பகுதி எண் (Old Part Number - 2002 Part No)")

current_age = st.number_input("🎂 தற்போதைய வயது (Current Age)", min_value=1, max_value=120, step=1)

# -----------------------------------
# SEARCH OPERATION
# -----------------------------------
if st.button("🔍 தேடு (Search)"):

    results = df.copy()

    def safe_contains(series, value):
        return series.astype(str).str.contains(value, case=False, na=False, regex=False)

    # FILTER BASED ON INPUTS
    if voter_name.strip():
        results = results[safe_contains(results["FM_NAME_V2"], voter_name.strip())]

    if relation_name.strip():
        results = results[safe_contains(results["RLN_FM_NM_V2"], relation_name.strip())]

    if old_ac.strip():
        results = results[safe_contains(results["2002 AC No"], old_ac.strip())]

    if old_part.strip():
        results = results[safe_contains(results["2002 Part No"], old_part.strip())]

    # AGE CALCULATION: Convert current age → expected age in 2002
    if current_age:
        expected_age_2002 = current_age - 23  # 2025 - 2002 = 23 years difference
        results["AGE_DIFF"] = (results["age"].astype(float) - expected_age_2002).abs()
    else:
        results["AGE_DIFF"] = 9999

    # -----------------------------------
    # DISPLAY RESULTS
    # -----------------------------------
    if results.empty:
        st.error("❌ பொருந்தும் பதிவுகள் இல்லை (No matching records found).")
        st.stop()

    st.success(f"✔ {len(results)} பதிவுகள் கிடைத்தன (record(s) found).")
    st.dataframe(results, use_container_width=True)

    # -----------------------------------
    # ⭐ BEST MATCH ALGORITHM
    # -----------------------------------
    st.markdown("## ⭐ சிறந்த பொருத்தம் (Best Match)")

    results["MATCH_SCORE"] = 0

    # Weightage System
    if voter_name.strip():
        results["MATCH_SCORE"] += results["FM_NAME_V2"].str.contains(voter_name.strip()).astype(int) * 30

    if relation_name.strip():
        results["MATCH_SCORE"] += results["RLN_FM_NM_V2"].str.contains(relation_name.strip()).astype(int) * 20

    if old_ac.strip():
        results["MATCH_SCORE"] += (results["2002 AC No"] == old_ac.strip()).astype(int) * 20

    if old_part.strip():
        results["MATCH_SCORE"] += (results["2002 Part No"] == old_part.strip()).astype(int) * 20

    if current_age:
        results["MATCH_SCORE"] += (100 - results["AGE_DIFF"]).clip(lower=0)

    # SELECT BEST MATCH
    best = results.sort_values("MATCH_SCORE", ascending=False).head(1)

    st.success("🎯 மிகச் சரியான பொருத்தமான பதிவு கீழே கொடுக்கப்பட்டுள்ளது:")
    st.dataframe(best, use_container_width=True)

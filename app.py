from pathlib import Path
import pandas as pd
import streamlit as st
from src.nlp_engine import answer_question_ai, set_llm_api_key

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "assets.csv"
REQUIRED_COLUMNS = ["Asset ID", "Asset", "Centre", "Status", "Value (RM)"]

st.set_page_config(
    page_title="ADiLE | AI Asset Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
    .main { background-color: #f6f8fc; }
    .block-container { max-width: 1250px; padding-top: 2rem; padding-bottom: 3rem; }
    .hero {
        background: linear-gradient(120deg, #102a43, #185adb);
        padding: 32px; border-radius: 18px; color: white; margin-bottom: 24px;
    }
    .hero h1 { color: white; font-size: 34px; margin-bottom: 8px; }
    .hero p { color: #dbeafe; font-size: 15px; }
    div[data-testid="stMetric"] {
        background: white; border: 1px solid #e2e8f0; padding: 16px; border-radius: 12px;
    }
    .small-muted { color: #64748b; font-size: 13px; }

    /* Fix metric card visibility on dark backgrounds */
    div[data-testid="stMetric"] {
        background: white !important;
        border: 1px solid #e2e8f0 !important;
    }
    div[data-testid="stMetric"] label,
    div[data-testid="stMetricLabel"],
    div[data-testid="stMetricLabel"] p,
    div[data-testid="stMetricLabel"] div {
        color: #334155 !important;
    }
    div[data-testid="stMetricValue"],
    div[data-testid="stMetricValue"] div,
    div[data-testid="stMetricValue"] p {
        color: #0f172a !important;
    }
    div[data-testid="stMetricDelta"],
    div[data-testid="stMetricDelta"] div {
        color: #334155 !important;
    }

</style>
""", unsafe_allow_html=True)


def load_data():
    if not DATA_FILE.exists():
        raise FileNotFoundError(f"Dataset not found: {DATA_FILE}")
    df = pd.read_csv(DATA_FILE)
    if list(df.columns) != REQUIRED_COLUMNS:
        raise ValueError(f"Dataset must contain these columns: {REQUIRED_COLUMNS}")
    return validate_data(df)


def validate_data(df):
    df = df.copy()
    if list(df.columns) != REQUIRED_COLUMNS:
        raise ValueError("The dataset has an invalid column structure.")
    for column in ["Asset ID", "Asset", "Centre", "Status"]:
        df[column] = df[column].astype("string").str.strip()
        if df[column].isna().any() or df[column].eq("").any():
            raise ValueError(f"{column} cannot contain empty values.")
    if not df["Asset ID"].str.fullmatch(r"A\d{3}", na=False).all():
        raise ValueError("Asset IDs must follow the format A001.")
    if df["Asset ID"].duplicated().any():
        raise ValueError("Asset IDs must be unique.")
    df["Value (RM)"] = pd.to_numeric(df["Value (RM)"], errors="raise")
    if df["Value (RM)"].isna().any():
        raise ValueError("Asset values cannot be empty.")
    if not (df["Value (RM)"] >= 0).all():
        raise ValueError("Asset values cannot be negative.")
    return df


def save_data(df):
    validated = validate_data(df)
    temp_file = DATA_FILE.with_suffix(".tmp")
    validated.to_csv(temp_file, index=False)
    temp_file.replace(DATA_FILE)


try:
    df = load_data()
    # Configure optional Gemini fallback
    try:
        set_llm_api_key(st.secrets.get("GEMINI_API_KEY"))
    except Exception:
        set_llm_api_key(None)
except Exception as error:
    st.error(f"Unable to load asset data: {error}")
    st.stop()

st.markdown("""
<div class="hero">
    <h1>ADiLE</h1>
    <p>AI-Powered Asset Query & Reporting</p>
    <p>Intelligent asset discovery, evidence-based reporting and natural-language data analysis.</p>
    <span style="background: rgba(255,255,255,0.15); padding: 7px 12px; border-radius: 20px; font-size: 12px;">
        ● LOCAL PROTOTYPE
    </span>
</div>
""", unsafe_allow_html=True)

st.subheader("Asset Overview")
total_assets = len(df)
available = int((df["Status"].str.lower() == "available").sum())
maintenance = int((df["Status"].str.lower() == "maintenance").sum())
total_value = int(df["Value (RM)"].sum())

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Assets", total_assets)
c2.metric("Available", available)
c3.metric("Maintenance", maintenance)
c4.metric("Acquisition Value", f"RM {total_value:,.2f}")

st.divider()
st.subheader("Ask Your Asset Data")
st.caption("Ask questions in everyday English. Answers are calculated from the current asset dataset.")

with st.form("asset_query_form"):
    question = st.text_input("Your question", placeholder="Example: How many laptops are at the Johor centre?")
    submitted = st.form_submit_button("Analyze Query", type="primary", width='stretch')

st.markdown("**Try these example questions:**")
examples = [
    "How many laptops are at the Johor centre?",
    "Which assets need maintenance?",
    "What is the total acquisition value in Kuala Lumpur?",
    "Which projectors are available?",
    "When does the warranty for A001 expire?",
]
example_columns = st.columns(2)
for index, example in enumerate(examples):
    with example_columns[index % 2]:
        if st.button(example, key=f"example_{index}", width='stretch'):
            st.session_state["selected_question"] = example

if "selected_question" in st.session_state:
    selected = st.session_state.pop("selected_question")
    st.info(f"Selected question: {selected}")
    question = selected
    submitted = True

if submitted:
    if not question.strip():
        st.warning("Please enter a question first.")
    else:
        with st.spinner("Interpreting your question..."):
            response = answer_question_ai(question, df)

        st.divider()
        st.subheader("Query Results")

        if not response["success"]:
            st.warning(response["message"])
            if response["interpretation"]["intent"] == "unsupported":
                st.caption("The requested information is not included in the available asset fields.")
        else:
            result = response["result"]
            records = response["records"]
            intent = response["interpretation"]["intent"]
            st.success(f"**{response['message']}**")

            if not records.empty:
                st.markdown("### Supporting Evidence")
                asset_ids = ", ".join(records["Asset ID"].astype(str).tolist())
                st.info(f"Matching Asset IDs: {asset_ids}")
                st.dataframe(records, width='stretch', hide_index=True)

                if intent == "sum":
                    st.markdown("### Calculation")
                    calculation = " + ".join(f"RM {int(value):,}" for value in records["Value (RM)"])
                    st.code(f"{calculation} = RM {result:,}", language="text")
                elif intent == "count":
                    st.caption(f"Calculation: {len(records)} matching records counted from the dataset.")
            else:
                st.info("No records matched your query.")

            with st.expander("View NLP Interpretation"):
                interpretation = response["interpretation"]
                source = interpretation.get("source", "tfidf")
                source_label = "Groq fallback" if source in ("groq", "llm", "gemini") else "TF-IDF"
                st.caption(f"Answered by: {source_label}")
                st.write("**Detected intent:**", interpretation["intent"])
                st.write("**Confidence score:**", interpretation["confidence"])
                st.json(interpretation["filters"])

st.divider()

st.divider()
st.subheader("Upload New Dataset (CSV)")
st.caption("Upload a CSV with the schema: `Asset ID, Asset, Centre, Status, Value (RM)`. Max 500 MB.")

uploaded = st.file_uploader(
    "Drag and drop a CSV file here",
    type=["csv"],
    accept_multiple_files=False,
    key="asset_csv_uploader",
)

if uploaded is not None:
    if st.button("Replace current dataset with uploaded CSV", type="primary"):
        import pandas as pd
        try:
            df_new = pd.read_csv(uploaded)
            required = {"Asset ID", "Asset", "Centre", "Status", "Value (RM)"}
            missing = required - set(df_new.columns)
            if missing:
                st.error(f"CSV is missing required columns: {sorted(missing)}")
            else:
                # Save using existing storage function
                saved = False
                try:
                    from src.storage import save_dataframe
                    save_dataframe(df_new)
                    saved = True
                except (ImportError, AttributeError):
                    try:
                        from src.storage import replace_data
                        replace_data(df_new)
                        saved = True
                    except (ImportError, AttributeError):
                        df_new.to_csv("data/assets.csv", index=False)
                        saved = True
                if not saved:
                    raise RuntimeError("Could not find a save function in src/storage.py")
                try:
                    from api.services import asset_service
                    asset_service.refresh_cache()
                except Exception:
                    pass
                st.success(f"✓ Replaced dataset with {len(df_new):,} rows.")
                st.rerun()
        except Exception as e:
            st.error(f"Upload failed: {e}")

st.subheader("Asset Records Management")
st.caption("Edit asset information below. Changes are applied to the local CSV only after you select Save Changes.")

edited_df = st.data_editor(
    df, width='stretch', num_rows="dynamic", hide_index=True, key="asset_editor",
    column_config={
        "Asset ID": st.column_config.TextColumn("Asset ID", required=True),
        "Asset": st.column_config.TextColumn("Asset", required=True),
        "Centre": st.column_config.TextColumn("Centre", required=True),
        "Status": st.column_config.TextColumn("Status", required=True),
        "Value (RM)": st.column_config.NumberColumn("Value (RM)", min_value=0, step=100, format="RM %d", required=True),
    },
)

save_col, download_col = st.columns(2)
with save_col:
    if st.button("Save Changes", type="primary", width='stretch'):
        try:
            save_data(edited_df)
            st.success("Dataset successfully updated.")
            st.rerun()
        except Exception as error:
            st.error(f"Could not save changes: {error}")

with download_col:
    st.download_button(
        "Download Asset CSV",
        data=edited_df.to_csv(index=False),
        file_name="adile_assets.csv",
        mime="text/csv",
        width='stretch',
    )

st.divider()
st.markdown("""
<div style="text-align:center; padding:12px;">
    <p style="font-weight:600;">ADiLE — AI & Digital Solutions</p>
    <p class="small-muted">Prototype using fictional synthetic asset records. Values are in Malaysian Ringgit (RM).</p>
    <p class="small-muted">NLP: Scikit-learn TF-IDF + Cosine Similarity. Data: Local CSV. No external AI API.</p>
</div>
""", unsafe_allow_html=True)

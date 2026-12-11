
# HyperLens | CMP7005 - Hypertension Research Dashboard

from pathlib import Path
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go


# Dashboard settings
st.set_page_config(page_title="HyperLens", page_icon="🫀", layout="wide")

# Dark theme and custom styling
st.markdown("""
<style>
    /* Page background and layout */
    :root { color-scheme: dark; }

    [data-testid="stAppViewContainer"],
    [data-testid="stApp"],
    [data-testid="stHeader"] {
        background: #0B1120; color: #F1F5F9;
    }

    .block-container { max-width: 1440px; padding-top: 2.5rem; }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: #101A2C; border-right: 1px solid #304159;
        color: #F1F5F9;
    }

    /* Text colours for dark mode */
    [data-testid="stMarkdownContainer"] :is(p,h1,h2,h3,h4,li),
    [data-testid="stWidgetLabel"] p,
    [data-testid="stMetricLabel"] p,
    [data-testid="stExpander"] summary p {
        color: #F1F5F9 !important;
    }

    [data-testid="stCaptionContainer"],
    [data-testid="stCaptionContainer"] p {
        color: #B8C7DA !important; opacity: 1;
    }

    /* Dashboard banner */
    .hero {
        position: relative; overflow: hidden;
        background: linear-gradient(115deg,#162238 35%,#123C43);
        border: 1px solid #34556A; border-left: 5px solid #2DD4BF;
        border-radius: 20px; padding: 32px;
        margin-bottom: 12px; color: #F1F5F9;
    }

    .hero small { color: #5EEAD4; letter-spacing: 2px; font-weight: 700; }
    .hero h1 {
        font-size: 3rem; letter-spacing: -2px;
        margin: 10px 0; color: #F1F5F9 !important;
    }
    .hero p { color: #C4D9E4 !important; margin: 0; }

    /* Metric cards and charts */
    [data-testid="stMetric"] {
        background: #162238; border: 1px solid #304159;
        border-top: 3px solid #2DD4BF;
        padding: 20px; border-radius: 14px;
    }

    [data-testid="stMetricValue"] {
        color: #F1F5F9 !important; font-weight: 700;
    }

    [data-testid="stMetricLabel"] p { color: #B8C7DA !important; }

    [data-testid="stPlotlyChart"] {
        background: #162238; border: 1px solid #304159;
        border-radius: 16px; padding: 10px;
    }

    /* Navigation tabs */
    [data-testid="stTabs"] [role="tablist"] {
        gap: 6px; background: #101A2C;
        padding: 6px; border-radius: 12px;
    }

    [data-testid="stTabs"] [role="tab"] {
        color: #C4D1E2 !important; padding: 8px 12px;
        border-radius: 8px; font-weight: 600;
    }

    [data-testid="stTabs"] [role="tab"] p { color: inherit !important; }

    [data-testid="stTabs"] [role="tab"][aria-selected="true"] {
        background: #21434B; color: #5EEAD4 !important;
    }

    [data-baseweb="tab-highlight"] { background: #2DD4BF !important; }

    /* Cohort filters */
    .st-key-cohort_filters {
        background: #162238; border: 1px solid #304159;
        border-radius: 16px; padding: 14px;
    }

    .st-key-cohort_filters [data-testid="stCheckbox"] {
        background: #1D2C43; border-radius: 8px; padding: 6px 10px;
    }

    .st-key-cohort_filters [role="slider"] {
        background: #2DD4BF !important;
        border-color: #2DD4BF !important;
    }

    hr { border-color: #304159 !important; }

    .cohort-heading { font-size: 20px; font-weight: 700; color: #F1F5F9; }
    .cohort-description { font-size: 12px; color: #B8C7DA; }

    .cohort-result {
        background: #123C43; border: 1px solid #36766F;
        border-radius: 12px; padding: 14px;
        text-align: center; color: #99F6E4;
    }

    /* Download button */
    [data-testid="stDownloadButton"] button {
        background: #2DD4BF; border: 1px solid #2DD4BF;
        color: #0B1120; font-weight: 700;
    }

    [data-testid="stDownloadButton"] button p {
        color: #0B1120 !important;
    }
</style>
""", unsafe_allow_html=True)


# Load the processed dataset from the same folder
@st.cache_data
def load_data():
    csv_path = Path(__file__).parent / "hypertension_processed_pres.csv"
    return pd.read_csv(csv_path, keep_default_na=False, na_values=[""])


df = load_data()

# Colours used throughout the dashboard
TEAL = "#2DD4BF"
GOLD = "#FBBF24"
COLORS = {"Yes": GOLD, "No": TEAL}


# Reusable functions

# Calculate records, cases and prevalence for each group
def summary(data, column):
    result = data.groupby(column, observed=True)["HTN_Flag"].agg(
        Records="count", Cases="sum", Prevalence="mean"
    ).reset_index()

    result["Prevalence"] *= 100
    return result


# Keep the appearance of all charts consistent
def chart(fig):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#162238",
        plot_bgcolor="#162238",
        margin=dict(l=30, r=25, t=65, b=40),
        font=dict(color="#F1F5F9", family="Arial, sans-serif", size=13),
        legend_title_text="",
        title_font=dict(color="#F1F5F9", size=18),
        legend=dict(font=dict(color="#F1F5F9")),
        hoverlabel=dict(bgcolor="#162238", font_color="#F1F5F9")
    )

    axis_style = dict(
        tickfont=dict(color="#C4D1E2"),
        title_font=dict(color="#F1F5F9", family="Arial, sans-serif", size=13),
        gridcolor="#304159",
        linecolor="#52647D"
    )

    fig.update_xaxes(**axis_style)
    fig.update_yaxes(**axis_style)

    fig.update_coloraxes(colorbar=dict(
        tickfont=dict(color="#C4D1E2"),
        title=dict(font=dict(color="#F1F5F9"))
    ))

    st.plotly_chart(fig, use_container_width=True, theme=None)


# Bar chart for comparing prevalence
def bars(data, column, title, order=()):
    results = summary(data, column)

    fig = px.bar(
        results, x=column, y="Prevalence",
        text_auto=".1f", hover_data=["Records", "Cases"],
        title=title, color_discrete_sequence=[TEAL],
        category_orders={column: list(order)}
    )

    fig.update_yaxes(range=[0, 100], title="Recorded hypertension (%)")
    fig.update_xaxes(title=None)
    chart(fig)
    return results


# Donut chart showing hypertension status
def donut(data, title):
    counts = data["Hypertension"].value_counts().rename_axis(
        "Status"
    ).reset_index(name="Records")

    fig = px.pie(
        counts, names="Status", values="Records",
        hole=0.65, title=title, color="Status",
        color_discrete_map=COLORS
    )
    chart(fig)


# Display the three main figures
def metrics(data):
    col1, col2, col3 = st.columns(3)

    col1.metric("Records", f"{len(data):,}")
    col2.metric("Recorded cases", f"{int(data['HTN_Flag'].sum()):,}")
    col3.metric("Prevalence", f"{data['HTN_Flag'].mean() * 100:.1f}%")


# Add a short explanation below the charts
def note(meaning, limit, next_step):
    st.markdown("**What this means** — " + meaning)
    st.caption(f"Caveat: {limit}  •  Next investigation: {next_step}")


# Sidebar and cohort filters
st.sidebar.title("🫀 HyperLens")
st.sidebar.caption("RESEARCH ANALYTICS / CMP7005")
st.sidebar.divider()

with st.sidebar.container(key="cohort_filters"):
    st.markdown("""
        <div class="cohort-heading">Cohort filters</div>
        <div class="cohort-description">Customise your research cohort</div>
    """, unsafe_allow_html=True)

    st.markdown("**01 · Age range**")

    min_age = int(df["Age"].min())
    max_age = int(df["Age"].max())

    ages = st.slider(
        "Age range", min_age, max_age,
        (min_age, max_age), label_visibility="collapsed"
    )

    st.divider()
    st.markdown("**02 · Gender**")

    genders = [
        gender for gender in sorted(df["Gender"].unique())
        if st.checkbox(str(gender), value=True, key=f"gender_{gender}")
    ]

    st.divider()
    st.markdown("**03 · BMI group**")

    bmis = [
        bmi for bmi in sorted(df["BMI_Group"].unique())
        if st.checkbox(str(bmi), value=True, key=f"bmi_{bmi}")
    ]

    # Apply the selected filters
    filtered_data = df[
        df["Age"].between(*ages)
        & df["Gender"].isin(genders)
        & df["BMI_Group"].isin(bmis)
    ].copy()

    st.markdown(f"""
        <div class="cohort-result">
            <div style="font-size:11px; letter-spacing:1px;">SELECTED COHORT</div>
            <div style="font-size:26px; font-weight:700;">{len(filtered_data):,}</div>
            <div style="font-size:12px;">of {len(df):,} total records</div>
        </div>
    """, unsafe_allow_html=True)


# Main dashboard heading
st.markdown("""
<div class="hero">
    <small>HYPERLENS / CLINICAL RESEARCH STUDIO</small>
    <h1>HyperLens</h1>
    <p>Beyond blood pressure · Explore patterns, not predictions</p>
</div>
""", unsafe_allow_html=True)

st.caption(
    "Empty selections may show blank charts or nan "
    "(no available percentage). "
    "Expand the sidebar filters to see more records."
)


# Dashboard tabs
tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
    "Executive Overview",
    "Hidden Hypertension",
    "Sleep & Hypertension",
    "Beyond Family History",
    "Lifestyle Explorer",
    "Clinical Insights",
    "Data Explorer"
])


# TAB 1: Executive Overview
with tab1:
    metrics(filtered_data)
    col1, col2 = st.columns(2)

    with col1:
        donut(filtered_data, "Recorded hypertension status")

    with col2:
        bars(
            filtered_data, "Age_Group", "Prevalence across age groups",
            ["Under 40", "40-49", "50-59", "60-69", "70+"]
        )

    bars(filtered_data, "Gender", "Prevalence by gender")

    prevalence = filtered_data["HTN_Flag"].mean() * 100

    note(
        f"Among this selection of people, the prevalence of recorded "
        f"hypertension is {prevalence:.1f}%. To identify sub-populations "
        "of interest, use the demographic comparisons provided.",
        "This is not prevalence of the population as a whole.",
        "Look at age and gender jointly."
    )


# TAB 2: Hidden Hypertension
with tab2:
    st.subheader("RQ1 · Can younger adults have hypertension even with a normal BMI?")

    # Select people under 40 with a normal BMI
    young_adults = filtered_data[
        (filtered_data["Age"] < 40)
        & (filtered_data["BMI_Group"] == "Normal")
    ]

    metrics(young_adults)
    col1, col2 = st.columns(2)

    with col1:
        donut(young_adults, "Under 40 · Normal BMI")

    with col2:
        comparison = pd.DataFrame({
            "Cohort": ["Under 40 / normal BMI", "All selected records"],
            "Prevalence": [
                young_adults["HTN_Flag"].mean() * 100,
                filtered_data["HTN_Flag"].mean() * 100
            ]
        })

        fig = px.bar(
            comparison, x="Cohort", y="Prevalence",
            text_auto=".1f", range_y=[0, 100],
            color_discrete_sequence=[TEAL],
            title="Context comparison (%)"
        )
        chart(fig)

    young_cases = int(young_adults["HTN_Flag"].sum())

    note(
        f"{young_cases} out of {len(young_adults)} individuals of "
        "younger age and with normal body mass index have recorded "
        "hypertension. The purpose of analyzing this subset of "
        "individuals is to determine whether young age and BMI "
        "exclude the diagnosis of hypertension.",
        "The comparison group in this analysis is the total study group "
        "including this subset.",
        "Look into other factors such as salt and family history of "
        "hypertension in this subgroup."
    )


# TAB 3: Sleep and Hypertension
with tab3:
    st.subheader("RQ2 · Do people who sleep less have higher prevalence?")

    # Exclude missing sleep values and create sleep groups
    sleep_data = filtered_data.dropna(subset=["Sleep_Hours"]).copy()
    sleep_labels = ["Under 7", "7 to under 9", "9+"]

    sleep_data["Sleep band"] = pd.cut(
        sleep_data["Sleep_Hours"],
        bins=[0, 7, 9, float("inf")],
        labels=sleep_labels, right=False
    )

    excluded = len(filtered_data) - len(sleep_data)
    st.caption(f"{excluded} records excluded for missing sleep hours.")

    sleep_summary = bars(
        sleep_data, "Sleep band",
        "Hypertension by sleep duration", sleep_labels
    )

    st.dataframe(sleep_summary.round(2), hide_index=True)

    note(
        "Look at the percent counts and sample sizes in the table. "
        "Changes in sleep may be of interest for blood pressure.",
        "This could be due to age, stress or unequal group sizes.",
        "Look at sleep groups by age band."
    )


# TAB 4: Beyond Family History
with tab4:
    st.subheader("RQ3 · How common is hypertension without family history?")

    no_family_history = filtered_data[
        filtered_data["Family_History_HTN"] == "No"
    ]

    metrics(no_family_history)
    col1, col2 = st.columns(2)

    with col1:
        donut(no_family_history, "No recorded family history")

    with col2:
        bars(
            filtered_data, "Family_History_HTN",
            "Family history comparison", ["No", "Yes"]
        )

    prevalence = no_family_history["HTN_Flag"].mean() * 100

    note(
        f"Hypertension is prevalent in {prevalence:.1f}% "
        "of persons with no family history of hypertension.",
        "The absence of family history does not rule out the "
        "diagnosis of hypertension.",
        "Analyze lifestyle factors in this sub group."
    )


# TAB 5: Lifestyle Explorer
with tab5:
    st.subheader("RQ4 · Does prevalence rise with accumulated lifestyle factors?")

    lifestyle_columns = ["Physical_Activity", "Salt_Intake", "Smoking_Status"]

    # Remove missing and unknown lifestyle information
    lifestyle_data = filtered_data.dropna(subset=lifestyle_columns).copy()
    lifestyle_data = lifestyle_data[
        ~lifestyle_data[lifestyle_columns].eq("Unknown").any(axis=1)
    ].copy()

    excluded = len(filtered_data) - len(lifestyle_data)
    st.caption(f"{excluded} records excluded for unknown or missing lifestyle information.")

    # Give one point for each lifestyle factor
    lifestyle_data["Sedentary"] = (
        lifestyle_data["Physical_Activity"] == "Sedentary"
    ).astype(int)

    lifestyle_data["High / very high salt"] = (
        lifestyle_data["Salt_Intake"].isin(["High", "Very High"])
    ).astype(int)

    lifestyle_data["Current smoking"] = (
        lifestyle_data["Smoking_Status"] == "Current"
    ).astype(int)

    lifestyle_flags = [
        "Sedentary", "High / very high salt", "Current smoking"
    ]

    lifestyle_data["Lifestyle_Score"] = lifestyle_data[lifestyle_flags].sum(axis=1)
    lifestyle_summary = summary(lifestyle_data, "Lifestyle_Score")

    # Overall prevalence for each score
    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=lifestyle_summary["Lifestyle_Score"],
        y=lifestyle_summary["Prevalence"],
        mode="lines+markers+text",
        text=lifestyle_summary["Prevalence"].round(1).astype(str) + "%",
        textposition="top center",
        name="Overall",
        line=dict(color=TEAL, width=4),
        customdata=lifestyle_summary[["Records", "Cases"]],
        hovertemplate=(
            "Score %{x}<br>"
            "Prevalence %{y:.1f}%<br>"
            "Records %{customdata[0]}<br>"
            "Cases %{customdata[1]}<extra></extra>"
        )
    ))

    # Add a separate line for each lifestyle factor
    line_colors = ["#93C5FD", "#FBBF24", "#F9A8D4"]

    for factor, color in zip(lifestyle_flags, line_colors):
        factor_data = lifestyle_data[lifestyle_data[factor] == 1]
        factor_summary = summary(factor_data, "Lifestyle_Score")

        fig.add_trace(go.Scatter(
            x=factor_summary["Lifestyle_Score"],
            y=factor_summary["Prevalence"],
            mode="lines+markers",
            name=factor,
            line=dict(color=color, dash="dash"),
            customdata=factor_summary["Records"],
            hovertemplate="%{y:.1f}% · n=%{customdata}<extra></extra>"
        ))

    fig.update_layout(
        title="Lifestyle factor accumulation",
        xaxis=dict(
            tickvals=[0, 1, 2, 3],
            ticktext=["None", "Any one", "Any two", "All three"]
        ),
        yaxis=dict(range=[0, 100], title="Hypertension prevalence (%)")
    )

    chart(fig)
    st.dataframe(lifestyle_summary.round(2), hide_index=True)

    st.caption(
        "One point per selected factor. Subgroup lines overlap "
        "and meet at score 3 by definition."
    )

    # Explore lifestyle factors individually
    st.subheader("Explore each factor")

    selected_factor = st.selectbox("Lifestyle variable", lifestyle_columns)

    bars(
        filtered_data, selected_factor,
        "Prevalence by " + selected_factor.replace("_", " ")
    )

    # Build names for the different factor combinations
    lifestyle_data["Combination"] = ""

    for factor in lifestyle_flags:
        lifestyle_data.loc[
            lifestyle_data[factor] == 1, "Combination"
        ] += factor + " + "

    lifestyle_data["Combination"] = lifestyle_data["Combination"].str.rstrip(" +")
    lifestyle_data.loc[lifestyle_data["Combination"] == "", "Combination"] = "None"

    with st.expander("Exact combinations and sample sizes"):
        combination_summary = summary(lifestyle_data, "Combination")
        st.dataframe(combination_summary.round(2), hide_index=True)

    min_prevalence = lifestyle_summary["Prevalence"].min()
    max_prevalence = lifestyle_summary["Prevalence"].max()

    note(
        f"Observed prevalence ranges from {min_prevalence:.1f}% "
        f"to {max_prevalence:.1f}% across available scores. "
        "The score explores accumulated behaviours.",
        "Equal weighting is not clinically validated; subgroup "
        "membership overlaps and confounding is possible.",
        "Compare exact combinations and their sample sizes."
    )


# TAB 6: Clinical Insights
with tab6:
    clinical_columns = [
        "BMI", "Waist_Circumference_cm",
        "Fasting_Glucose_mg_dL", "Cholesterol_mg_dL",
        "Creatinine_mg_dL", "Sleep_Hours"
    ]

    selected_measurement = st.selectbox(
        "Clinical measurement", clinical_columns
    )

    # Compare the selected measurement by hypertension status
    fig = px.box(
        filtered_data, x="Hypertension",
        y=selected_measurement, color="Hypertension",
        color_discrete_map=COLORS,
        title=selected_measurement.replace("_", " ") + " by status"
    )

    chart(fig)

    clinical_summary = filtered_data.groupby("Hypertension")[
        selected_measurement
    ].agg(["count", "mean", "median", "std"])

    st.dataframe(clinical_summary.round(2))

    # Blood pressure is excluded because it relates to the outcome
    correlation_columns = ["Age"] + clinical_columns + ["HTN_Flag"]
    correlation_matrix = filtered_data[correlation_columns].corr()

    fig = px.imshow(
        correlation_matrix, text_auto=".2f",
        zmin=-1, zmax=1,
        color_continuous_scale="RdBu_r",
        title="Correlation · independent measurements"
    )

    chart(fig)

    note(
        "Clinical distributions and correlations describe "
        "differences between recorded status groups.",
        "Missing measurements and confounding can affect results. "
        "Blood pressure fields are excluded from correlation "
        "because they directly relate to the outcome definition.",
        "Investigate associations after accounting for age and BMI."
    )


# TAB 7: Data Explorer
with tab7:
    st.subheader("Selected cohort records")
    st.dataframe(filtered_data, hide_index=True)

    # Download the filtered records as a CSV file
    st.download_button(
        label="Download selected cohort",
        data=filtered_data.to_csv(index=False),
        file_name="hyperlens_cohort.csv",
        mime="text/csv"
    )

    st.subheader("Data quality · full processed dataset")

    # Check missing, unknown and duplicate records
    data_quality = pd.DataFrame({
        "Missing": df.isna().sum(),
        "Unknown": df.eq("Unknown").sum()
    })

    st.dataframe(data_quality)
    st.write("Exact duplicate rows:", int(df.duplicated().sum()))

    st.caption(
        "Missing and Unknown are reported separately. "
        "Original missingness cannot be fully reconstructed "
        "from processed data."
    )


# Dashboard footer
st.divider()

st.caption(
    "HyperLens · CMP7005 · Educational exploratory analytics only. "
    "Not a diagnostic or clinical risk prediction tool. "
    "Associations do not establish causation."
)

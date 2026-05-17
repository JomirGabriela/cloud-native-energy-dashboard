import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Energy Cloud Dashboard",
    page_icon="⚡",
    layout="wide"
)

st.markdown("""
<style>
.main-title {
    font-size: 40px;
    font-weight: 800;
    color: #1e293b;
}
.subtitle {
    font-size: 17px;
    color: #64748b;
    margin-bottom: 25px;
}
.section-title {
    font-size: 26px;
    font-weight: 700;
    color: #1e293b;
    margin-top: 25px;
}
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_data():
    df = pd.read_excel("Energie.xlsx")
    df.columns = df.columns.astype(str).str.strip()

    for col in df.columns:
        if col not in ["date"]:
            df[col] = (
                df[col]
                .astype(str)
                .str.replace(",", ".", regex=False)
            )
            df[col] = pd.to_numeric(df[col], errors="ignore")

    df["pret_energie (lei)"] = pd.to_numeric(
        df["pret_energie (lei)"].astype(str).str.replace(",", ".", regex=False),
        errors="coerce"
    )

    df["date"] = pd.to_datetime(
        df["year"].astype(str) + "-" + df["month"].astype(str) + "-01",
        errors="coerce"
    )

    df["import_share"] = df["import"] / df["consum_final_brut"] * 100
    df["production_share"] = df["producere"] / df["consum_final_brut"] * 100

    df["solar_potential_index"] = (
        df["ALLSKY_SFC_SW_DWN"] / df["ALLSKY_SFC_SW_DWN"].max() * 100
    )

    df["wind_potential_index"] = (
        df["WS50M"] / df["WS50M"].max() * 100
    )

    df["renewable_potential_index"] = (
        df["solar_potential_index"] * 0.55 +
        df["wind_potential_index"] * 0.45
    )

    df["risk_score"] = (
        df["import_share"].fillna(0) * 0.45 +
        df["pret_energie (lei)"].fillna(0) * 12 +
        (100 - df["production_share"].fillna(0)) * 0.25
    )

    df["risk_level"] = pd.cut(
        df["risk_score"],
        bins=[-1, 45, 70, 999],
        labels=["Scăzut", "Mediu", "Ridicat"]
    )

    return df


df = load_data()

st.markdown('<div class="main-title">⚡ Energy Cloud Dashboard</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="subtitle">Aplicație cloud-native pentru analiza consumului energetic, importului, producerii locale și riscului investițional.</div>',
    unsafe_allow_html=True
)

with st.sidebar:
    st.header("Filtre analiză")

    years = sorted(df["year"].dropna().unique())
    selected_years = st.multiselect("Ani", years, default=years)

    months = sorted(df["month"].dropna().unique())
    selected_months = st.multiselect("Luni", months, default=months)

filtered = df[
    df["year"].isin(selected_years) &
    df["month"].isin(selected_months)
].copy()

tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Energie",
    "🌱 Regenerabile",
    "⚠️ Risc investițional",
    "📋 Date aplicație"
])

with tab1:
    st.markdown('<div class="section-title">Indicatori energetici principali</div>', unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Consum total", f"{filtered['consum_final_brut'].sum():,.0f}")
    c2.metric("Producere locală", f"{filtered['producere'].sum():,.0f}")
    c3.metric("Import total", f"{filtered['import'].sum():,.0f}")
    c4.metric("Preț mediu", f"{filtered['pret_energie (lei)'].mean():.2f} lei")

    chart_data = filtered.melt(
        id_vars=["date"],
        value_vars=["consum_final_brut", "producere", "import"],
        var_name="Indicator",
        value_name="Valoare"
    )

    fig = px.line(
        chart_data,
        x="date",
        y="Valoare",
        color="Indicator",
        markers=True,
        title="Evoluția consumului, producerii și importului"
    )
    fig.update_layout(height=500, title_x=0.02)
    st.plotly_chart(fig, use_container_width=True)

    annual = filtered.groupby("year", as_index=False)[
        ["consum_final_brut", "producere", "import"]
    ].sum()

    fig_bar = px.bar(
        annual,
        x="year",
        y=["consum_final_brut", "producere", "import"],
        barmode="group",
        title="Comparație anuală între consum, producere și import"
    )
    fig_bar.update_layout(height=480, title_x=0.02)
    st.plotly_chart(fig_bar, use_container_width=True)


with tab2:
    st.markdown('<div class="section-title">Potențial estimat pentru energie regenerabilă</div>', unsafe_allow_html=True)

    c1, c2, c3 = st.columns(3)
    c1.metric("Radiație solară medie", f"{filtered['ALLSKY_SFC_SW_DWN'].mean():.2f}")
    c2.metric("Viteză medie vânt", f"{filtered['WS50M'].mean():.2f} m/s")
    c3.metric("Indice regenerabil mediu", f"{filtered['renewable_potential_index'].mean():.2f}%")

    annual_renewable = filtered.groupby("year", as_index=False)[
        ["solar_potential_index", "wind_potential_index", "renewable_potential_index"]
    ].mean()

    fig_renewable = px.line(
        annual_renewable,
        x="year",
        y=["solar_potential_index", "wind_potential_index", "renewable_potential_index"],
        markers=True,
        title="Evoluția anuală a potențialului solar și eolian estimat"
    )
    fig_renewable.update_layout(height=500, title_x=0.02)
    st.plotly_chart(fig_renewable, use_container_width=True)

    fig_month = px.box(
        filtered,
        x="month",
        y="renewable_potential_index",
        title="Distribuția potențialului regenerabil pe luni"
    )
    fig_month.update_layout(height=450, title_x=0.02)
    st.plotly_chart(fig_month, use_container_width=True)

    st.info(
        "Indicele regenerabil este calculat pe baza radiației solare și a vitezei vântului. "
        "Acesta nu reprezintă producția reală, ci o estimare comparativă a potențialului energetic."
    )


with tab3:
    st.markdown('<div class="section-title">Analiza riscului investițional energetic</div>', unsafe_allow_html=True)

    c1, c2, c3 = st.columns(3)
    c1.metric("Scor mediu risc", f"{filtered['risk_score'].mean():.2f}")
    c2.metric("Pondere medie import", f"{filtered['import_share'].mean():.2f}%")
    c3.metric("Pondere producere locală", f"{filtered['production_share'].mean():.2f}%")

    annual_risk = filtered.groupby("year", as_index=False)[
        ["risk_score", "import_share", "production_share"]
    ].mean()

    fig_risk = px.line(
        annual_risk,
        x="year",
        y="risk_score",
        markers=True,
        title="Evoluția scorului de risc investițional"
    )
    fig_risk.update_layout(height=450, title_x=0.02)
    st.plotly_chart(fig_risk, use_container_width=True)

    risk_count = filtered["risk_level"].value_counts().reset_index()
    risk_count.columns = ["Nivel risc", "Număr luni"]

    fig_risk_bar = px.bar(
        risk_count,
        x="Nivel risc",
        y="Număr luni",
        title="Distribuția lunilor după nivelul de risc"
    )
    fig_risk_bar.update_layout(height=420, title_x=0.02)
    st.plotly_chart(fig_risk_bar, use_container_width=True)

    st.subheader("Top luni cu risc investițional ridicat")

    high_risk = filtered[
        ["year", "month", "consum_final_brut", "import", "import_share", "pret_energie (lei)", "risk_score", "risk_level"]
    ].sort_values("risk_score", ascending=False).head(10)

    st.dataframe(high_risk, use_container_width=True)


with tab4:
    st.markdown('<div class="section-title">Date și stare aplicație</div>', unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Rânduri analizate", len(filtered))
    c2.metric("Coloane dataset", len(filtered.columns))
    c3.metric("Framework", "Streamlit")
    c4.metric("Status", "Healthy")

    st.success("Aplicația rulează local și este pregătită pentru containerizare, Kubernetes și CI/CD.")

    st.subheader("Previzualizare date")
    st.dataframe(filtered, use_container_width=True)

    st.subheader("Informații tehnice")
    st.code("""
Aplicație: Energy Cloud Dashboard
Framework: Streamlit
Date: Energie.xlsx
Scop: aplicație cloud-native pentru Docker, Kubernetes și CI/CD
Status: Healthy
""")
"""
MERIDIAN Terminal — thème visuel partagé.

Ce module ne contient QUE de la présentation : configuration de page,
CSS, en-tête, style Matplotlib et petits composants d'affichage.
Aucune donnée, aucun calcul, aucun modèle.

Usage (première ligne Streamlit de chaque page) :
    from meridian_theme import apply_theme, PALETTE, kpi_row
    apply_theme("FORECASTING", "Monte Carlo · Logistic regression")
"""
import matplotlib as mpl
import streamlit as st

# ---------------------------------------------------------------- palette
PALETTE = {
    "bg":        "#0B0F14",   # fond principal
    "panel":     "#11161D",   # cartes / graphiques
    "border":    "#1F2A36",
    "grid":      "#1C2530",
    "text":      "#D7DEE6",
    "muted":     "#7D8B99",
    "accent":    "#F5A623",   # ambre « terminal »
    "up":        "#26C281",   # hausse
    "down":      "#E5484D",   # baisse
    "series":    ["#4C9AFF", "#F5A623", "#26C281", "#B07CFF", "#E5484D"],
    "band":      "#4C9AFF",
}
MONO = "'JetBrains Mono', 'IBM Plex Mono', Consolas, monospace"


def _css():
    p = PALETTE
    return f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=Inter:wght@400;500;600&display=swap');

.stApp {{ background: {p['bg']}; color: {p['text']}; font-family: Inter, sans-serif; }}
.block-container {{ padding-top: 1.2rem; max-width: 1400px; }}
header[data-testid="stHeader"] {{ background: transparent; }}

/* Sidebar */
section[data-testid="stSidebar"] {{ background: {p['panel']}; border-right: 1px solid {p['border']}; }}
section[data-testid="stSidebar"] a span {{ font-family: {MONO}; letter-spacing: .06em; text-transform: uppercase; font-size: .8rem; color: {p['text']} !important; }}
section[data-testid="stSidebar"] a[aria-current="page"] {{ border-left: 2px solid {p['accent']}; }}

/* Titres de section façon terminal */
h2, h3 {{ font-family: {MONO} !important; font-weight: 600 !important; font-size: .95rem !important;
          letter-spacing: .12em; text-transform: uppercase; color: {p['accent']} !important;
          border-bottom: 1px solid {p['border']}; padding-bottom: .35rem; margin-top: 1.4rem; }}

/* Cartes KPI (st.metric) */
[data-testid="stMetric"] {{ background: {p['panel']}; border: 1px solid {p['border']};
                            border-left: 3px solid {p['accent']}; border-radius: 4px; padding: 12px 16px; }}
[data-testid="stMetricLabel"] p {{ font-family: {MONO}; font-size: .72rem; letter-spacing: .1em;
                                  text-transform: uppercase; color: {p['muted']}; }}
[data-testid="stMetricValue"] {{ font-family: {MONO}; color: {p['text']}; font-size: 1.6rem; }}

/* Widgets */
div[data-baseweb="select"] > div {{ background: {p['panel']}; border: 1px solid {p['border']}; border-radius: 4px; font-family: {MONO}; }}
label p {{ font-family: {MONO}; font-size: .72rem !important; letter-spacing: .1em; text-transform: uppercase; color: {p['muted']} !important; }}

/* Graphiques */
[data-testid="stImage"], [data-testid="stPyplot"] {{ border: 1px solid {p['border']}; border-radius: 4px; }}

/* En-tête */
.mt-header {{ display:flex; justify-content:space-between; align-items:flex-end;
              border-bottom: 1px solid {p['border']}; padding-bottom:.6rem; margin-bottom:1rem; }}
.mt-brand {{ font-family:{MONO}; font-size:1.5rem; font-weight:600; letter-spacing:.18em; color:{p['accent']}; }}
.mt-sub   {{ font-family:{MONO}; font-size:.72rem; letter-spacing:.14em; color:{p['muted']}; text-transform:uppercase; }}
.mt-page  {{ font-family:{MONO}; font-size:.8rem; letter-spacing:.14em; color:{p['text']}; text-align:right; }}

/* KPI HTML (kpi_row) */
.mt-kpi {{ background:{p['panel']}; border:1px solid {p['border']}; border-radius:4px; padding:12px 16px; }}
.mt-kpi .l {{ font-family:{MONO}; font-size:.72rem; letter-spacing:.1em; color:{p['muted']}; text-transform:uppercase; }}
.mt-kpi .v {{ font-family:{MONO}; font-size:1.6rem; font-weight:600; }}
</style>
"""


def _matplotlib_style():
    p = PALETTE
    mpl.rcParams.update({
        "figure.facecolor": p["panel"], "axes.facecolor": p["panel"],
        "savefig.facecolor": p["panel"],
        "axes.edgecolor": p["border"], "axes.labelcolor": p["muted"],
        "axes.titlecolor": p["text"], "axes.grid": True,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.prop_cycle": mpl.cycler(color=p["series"]),
        "grid.color": p["grid"], "grid.linewidth": 0.8, "grid.alpha": 1.0,
        "xtick.color": p["muted"], "ytick.color": p["muted"],
        "xtick.labelsize": 9, "ytick.labelsize": 9, "axes.labelsize": 9,
        "text.color": p["text"], "font.family": "monospace",
        "font.monospace": ["JetBrains Mono", "IBM Plex Mono", "Consolas", "DejaVu Sans Mono"],
        "legend.frameon": False, "legend.fontsize": 8, "legend.labelcolor": p["text"],
        "lines.linewidth": 1.6, "figure.dpi": 110,
    })


def apply_theme(page_name: str, subtitle: str = "Equity markets · Analytics · Risk monitoring"):
    """À appeler une seule fois, en tout début de page (remplace set_page_config + CSS + titre)."""
    st.set_page_config(page_title=f"MERIDIAN · {page_name.title()}", page_icon="◆",
                       layout="wide", initial_sidebar_state="expanded")
    st.markdown(_css(), unsafe_allow_html=True)
    _matplotlib_style()
    st.markdown(
        f"""<div class="mt-header">
              <div><div class="mt-brand">◆ MERIDIAN TERMINAL</div>
                   <div class="mt-sub">{subtitle}</div></div>
              <div class="mt-page">{page_name.upper()}</div>
            </div>""",
        unsafe_allow_html=True,
    )


def kpi_row(items):
    """Affiche une rangée de cartes. items = [(label, valeur_float, format, signe_coloré: bool), ...]"""
    cols = st.columns(len(items))
    for col, (label, value, fmt, signed) in zip(cols, items):
        color = PALETTE["text"]
        if signed:
            color = PALETTE["up"] if value > 0 else PALETTE["down"]
        with col:
            st.markdown(
                f"<div class='mt-kpi'><div class='l'>{label}</div>"
                f"<div class='v' style='color:{color}'>{format(value, fmt)}</div></div>",
                unsafe_allow_html=True,
            )

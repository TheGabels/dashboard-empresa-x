"""
Dashboard Streamlit — Empresa X (luvas de exame · produção automatizada · inspeção 100%)
Dados sintéticos reprodutíveis (numpy seed 42) · Jun 2025 a Mai 2026 (ref. 26 Mai 2026)
"""

import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
from pathlib import Path
import shutil
import os
import json
import html
import re
import warnings

warnings.filterwarnings("ignore")

APP_DIR = Path(__file__).resolve().parent
STATIC_DIR = APP_DIR / "static"

# Fallback CDN para GLBs no Streamlit Cloud (/app/static/ pode falhar com ficheiros grandes)
GLB_CDN_BASE = os.environ.get(
    "GLB_CDN_BASE",
    "https://raw.githubusercontent.com/TheGabels/dashboard-empresa-x/main/static",
)

# Catálogo de modelos 3D (ficheiros em static/ → servidos em /app/static/)
GLB_MODELS = [
    {"file": "azuis.glb", "label": "Luvas azuis", "accent": "#63b3ed"},
    {"file": "laranjas.glb", "label": "Luvas laranja", "accent": "#ed8936"},
]

NAV_PAGES = [
    "Produção",
    "Manutenção Preditiva",
    "Qualidade & Regulamentar",
    "Comercial & Parceiros",
    "KPIs & Anomalias",
    "Saúde dos Dados",
    "Processos (BPM)",
    "Satisfação Parceiros (VoC)",
]


def _nav_icon(*paths: str) -> str:
    inner = "".join(paths)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
        f'stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{inner}</svg>'
    )


NAV_MODULES = [
    {
        "title": NAV_PAGES[0],
        "short": "Produção",
        "blurb": "Lotes · AQL · inspeção 100%",
        "accent": "#63b3ed",
        "icon": _nav_icon(
            '<path d="M2 20a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V8l-7 5V8l-7 5V4a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2Z"/>',
            '<path d="M17 18h1"/><path d="M12 18h1"/><path d="M7 18h1"/>',
        ),
    },
    {
        "title": NAV_PAGES[1],
        "short": "Manutenção",
        "blurb": "Preditiva · sensores IoT · alertas de falha",
        "accent": "#68d391",
        "icon": _nav_icon(
            '<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/>',
        ),
    },
    {
        "title": NAV_PAGES[2],
        "short": "Qualidade",
        "blurb": "CAPAs · certificações · reclamações regulatórias",
        "accent": "#b794f4",
        "icon": _nav_icon(
            '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10"/>',
            '<path d="m9 12 2 2 4-4"/>',
        ),
    },
    {
        "title": NAV_PAGES[3],
        "short": "Comercial",
        "blurb": "Pipeline · receita por mercado",
        "accent": "#f6ad55",
        "icon": _nav_icon(
            '<path d="M3 3v18h18"/>',
            '<path d="m19 9-5 5-4-4-3 3"/>',
        ),
    },
    {
        "title": NAV_PAGES[4],
        "short": "KPIs",
        "blurb": "Anomalias · séries temporais · saúde global",
        "accent": "#fc8181",
        "icon": _nav_icon(
            '<path d="M22 12h-2.48a2 2 0 0 0-1.93 1.46l-2.35 8.36a.25.25 0 0 1-.48 0L9.24 2.18a.25.25 0 0 0-.48 0l-2.35 8.36A2 2 0 0 1 4.49 12H2"/>',
        ),
    },
    {
        "title": NAV_PAGES[5],
        "short": "Dados",
        "blurb": "Freshness · qualidade · incidentes de pipeline",
        "accent": "#f687b3",
        "icon": _nav_icon(
            '<ellipse cx="12" cy="5" rx="9" ry="3"/>',
            '<path d="M3 5V19A9 3 0 0 0 21 19V5"/>',
            '<path d="M3 12A9 3 0 0 0 21 12"/>',
        ),
    },
    {
        "title": NAV_PAGES[6],
        "short": "Processos",
        "blurb": "BPM · SLAs · fluxos inter-departamentais",
        "accent": "#ecc94b",
        "icon": _nav_icon(
            '<line x1="6" x2="6" y1="3" y2="15"/>',
            '<circle cx="18" cy="6" r="3"/>',
            '<circle cx="6" cy="18" r="3"/>',
            '<path d="M18 9a9 9 0 0 1-9 9"/>',
        ),
    },
    {
        "title": NAV_PAGES[7],
        "short": "Parceiros",
        "blurb": "NPS · CSAT · voz do cliente B2B",
        "accent": "#76e4f7",
        "icon": _nav_icon(
            '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/>',
            '<circle cx="9" cy="7" r="4"/>',
            '<path d="M22 21v-2a4 4 0 0 0-3-3.87"/>',
            '<path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
        ),
    },
]

st.set_page_config(
    page_title="Empresa X — Dashboard Operacional",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    :root {
        --bg-app: #0e0a18;
        --bg-glass: rgba(28, 24, 38, 0.55);
        --border-glass: rgba(183, 148, 244, 0.18);
        --accent: #b794f4;
        --accent-glow: rgba(183, 148, 244, 0.45);
        --neon-purple: #d6bcfa;
        --text-primary: #e2e8f0;
        --text-muted: #718096;
        --ease-out: cubic-bezier(0.22, 1, 0.36, 1);
        --uq-ease: cubic-bezier(0.65, 0, 0.35, 1);
        --uq-duration: 0.9s;
    }

    html, body, [class*="css"] {
        font-family: 'Inter', system-ui, sans-serif !important;
    }

    .stApp {
        background: transparent !important;
        position: relative;
    }

    [data-testid="stAppViewContainer"] {
        background: transparent !important;
    }

    [data-testid="stMainBlockContainer"],
    [data-testid="stMain"] {
        background: transparent !important;
    }

    /* Grelha estática substituída pela cortina interactiva (danielsantos.co) */
    .stApp::before {
        display: none;
    }

    .stApp [data-testid="stAppViewContainer"],
    .stApp [data-testid="stHeader"],
    section[data-testid="stSidebar"] {
        position: relative;
        z-index: 2;
    }

    .stDeployButton,
    [data-testid="stDeployButton"],
    .stAppDeployButton,
    [data-testid="stAppDeployButton"] {
        display: none !important;
    }

    /* Ocultar barra superior do Streamlit (menu / header vazio) */
    header[data-testid="stHeader"],
    [data-testid="stHeader"],
    [data-testid="stToolbar"],
    [data-testid="stToolbarActions"],
    [data-testid="stDecoration"] {
        display: none !important;
        height: 0 !important;
        min-height: 0 !important;
        max-height: 0 !important;
        visibility: hidden !important;
        overflow: hidden !important;
        pointer-events: none !important;
    }

    /* Botão nativo Streamlit — substituído pelo colapsar Ops Apex (session state) */
    button[data-testid="stSidebarCollapsedControl"],
    [data-testid="collapsedControl"],
    [data-testid="stSidebarCollapseButton"],
    section[data-testid="stSidebar"] [data-testid="stSidebarHeader"] {
        display: none !important;
        visibility: hidden !important;
        height: 0 !important;
        min-height: 0 !important;
        max-height: 0 !important;
        overflow: hidden !important;
        pointer-events: none !important;
        margin: 0 !important;
        padding: 0 !important;
    }

    /* Colaboração sidebar — anti-FOUC no refresh (CSS crítico antes da sidebar) */
    section[data-testid="stSidebar"] .collab-inbox-sync-zone {
        display: none !important;
    }
    section[data-testid="stSidebar"] [data-testid="stVerticalBlock"]:has(.collab-inbox-sync-zone):not(
        :has([data-testid="stVerticalBlock"]:has(.collab-inbox-sync-zone))
    ) {
        position: absolute !important;
        width: 1px !important;
        height: 1px !important;
        padding: 0 !important;
        margin: -1px !important;
        overflow: hidden !important;
        clip: rect(0, 0, 0, 0) !important;
        white-space: nowrap !important;
        border: 0 !important;
        opacity: 0 !important;
        pointer-events: none !important;
    }
    section[data-testid="stSidebar"] [class*="st-key-collab_jump"] {
        position: absolute !important;
        width: 1px !important;
        height: 1px !important;
        padding: 0 !important;
        margin: -1px !important;
        overflow: hidden !important;
        clip: rect(0, 0, 0, 0) !important;
        opacity: 0 !important;
        pointer-events: none !important;
        border: 0 !important;
    }
    .collab-inbox-stack__nav {
        display: none !important;
    }
    .collab-inbox-stack__stage {
        position: relative;
        min-height: 120px;
    }
    .collab-inbox-stack__item {
        position: absolute;
        inset: 0;
        opacity: 0;
        pointer-events: none;
        z-index: 1;
    }
    .collab-inbox-stack__item.is-active {
        opacity: 1;
        z-index: 5;
        pointer-events: auto;
    }
    .collab-inbox-stack__item.is-prev {
        opacity: 0.72;
        z-index: 3;
    }
    .collab-inbox-stack__item.is-next {
        opacity: 0.82;
        z-index: 4;
    }
    .collab-inbox-stack__item.is-far,
    .collab-inbox-stack__item:not(.is-active):not(.is-prev):not(.is-next) {
        opacity: 0 !important;
        visibility: hidden !important;
    }

    section[data-testid="stSidebar"] {
        transition:
            width 0.4s cubic-bezier(0.22, 1, 0.36, 1),
            min-width 0.4s cubic-bezier(0.22, 1, 0.36, 1),
            max-width 0.4s cubic-bezier(0.22, 1, 0.36, 1) !important;
    }

    .agent-expand-wrap {
        position: fixed;
        top: 14px;
        left: 14px;
        z-index: 99990;
    }

    .agent-expand-wrap button {
        border-radius: 10px !important;
        border: 1px solid rgba(183, 148, 244, 0.28) !important;
        background: rgba(12, 8, 20, 0.92) !important;
        color: rgba(255, 255, 255, 0.9) !important;
        font-size: 12px !important;
        font-weight: 600 !important;
        letter-spacing: 0.04em !important;
        padding: 0.45rem 0.75rem !important;
        box-shadow: 0 8px 28px rgba(0, 0, 0, 0.35) !important;
    }

    .agent-collapse-btn button {
        min-width: 2rem !important;
        padding: 0.2rem 0.45rem !important;
        border-radius: 8px !important;
        border: 1px solid rgba(183, 148, 244, 0.22) !important;
        background: rgba(26, 20, 38, 0.7) !important;
        color: rgba(255, 255, 255, 0.75) !important;
        font-size: 14px !important;
        line-height: 1 !important;
    }

    @media (max-width: 900px) {
        section[data-testid="stSidebar"].agent-panel-open {
            width: 100% !important;
            min-width: 100% !important;
            max-width: 100% !important;
        }
    }

    [data-testid="stAppViewContainer"] {
        top: 0 !important;
    }

    section[data-testid="stMain"] > div {
        padding-top: 0 !important;
    }

    div[data-testid="stHtml"]:has(iframe[height="0"]) {
        height: 0 !important;
        margin: 0 !important;
        padding: 0 !important;
        overflow: hidden !important;
        border: none !important;
    }
    div[data-testid="stHtml"]:has(iframe[height="0"]) iframe {
        height: 0 !important;
        border: none !important;
        display: block !important;
    }

    .block-container {
        position: relative;
        z-index: 1;
        padding-top: 0.5rem !important;
        max-width: 100% !important;
    }

    /* Hero + curtain reveal — insp. danielsantos.co / voxr.ai */
    .hero-wrap {
        position: relative;
        margin: 0 0 8px 0;
        padding: 28px 32px 24px;
        border-radius: 16px;
        overflow: hidden;
        border: 1px solid var(--border-glass);
        background: linear-gradient(135deg, rgba(26,31,46,0.85) 0%, rgba(14,17,23,0.95) 100%);
        backdrop-filter: blur(20px) saturate(160%);
        -webkit-backdrop-filter: blur(20px) saturate(160%);
        box-shadow: 0 0 40px rgba(183,148,244,0.08), inset 0 1px 0 rgba(255,255,255,0.06);
        animation: heroReveal 0.9s var(--ease-out) both;
    }
    .hero-wrap::after {
        content: "";
        position: absolute;
        inset: 0;
        background: linear-gradient(105deg, transparent 40%, rgba(183,148,244,0.06) 50%, transparent 60%);
        animation: heroScan 4s ease-in-out infinite;
        pointer-events: none;
    }
    .hero-title {
        font-size: clamp(28px, 3vw, 38px);
        font-weight: 800;
        letter-spacing: 0.04em;
        background: linear-gradient(90deg, #b794f4, #d6bcfa, #9f7aea);
        -webkit-background-clip: text;
        background-clip: text;
        color: transparent;
        animation: titleGlow 3s ease-in-out infinite alternate;
    }
    .hero-sub {
        font-size: 11px;
        color: var(--text-muted);
        letter-spacing: 0.28em;
        margin-top: 8px;
        text-transform: uppercase;
    }
    .hero-badges {
        display: flex;
        gap: 10px;
        flex-wrap: wrap;
        justify-content: center;
        margin-top: 14px;
    }
    .hero-badge {
        font-size: 10px;
        font-weight: 600;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        padding: 5px 12px;
        border-radius: 999px;
        color: var(--accent);
        border: 1px solid var(--border-glass);
        background: rgba(183,148,244,0.08);
        backdrop-filter: blur(8px);
    }

    @keyframes heroReveal {
        from { opacity: 0; transform: translateY(-12px); clip-path: inset(0 0 100% 0); }
        to { opacity: 1; transform: translateY(0); clip-path: inset(0 0 0 0); }
    }
    @keyframes heroScan {
        0%, 100% { transform: translateX(-30%); opacity: 0; }
        50% { transform: translateX(30%); opacity: 1; }
    }
    @keyframes titleGlow {
        from { filter: drop-shadow(0 0 8px rgba(183,148,244,0.3)); }
        to { filter: drop-shadow(0 0 16px rgba(214,188,250,0.45)); }
    }

    /* Logo Empresa X — insp. astroshock.com (wireframe + iluminação) */
    div[data-testid="stHtml"]:has(.ex-brand-host) {
        background: transparent !important;
        border: none !important;
        padding: 0 !important;
        margin: 0 0 4px 0 !important;
    }
    div[data-testid="stHtml"]:has(.ex-brand-host) iframe {
        border: none !important;
        background: transparent !important;
    }

    div[data-testid="stHtml"]:has(.liso-wrap) {
        background: transparent !important;
        border: none !important;
        padding: 0 !important;
    }
    div[data-testid="stHtml"]:has(.liso-wrap) iframe {
        border: none !important;
        background: transparent !important;
    }

    div[data-testid="stHtml"]:has(.bklit-sankey-wrap) {
        background: transparent !important;
        border: none !important;
        padding: 0 !important;
    }
    div[data-testid="stHtml"]:has(.bklit-sankey-wrap) iframe {
        border: none !important;
        background: transparent !important;
    }

    @keyframes panelFadeIn {
        from { opacity: 0; transform: translateY(14px); }
        to { opacity: 1; transform: translateY(0); }
    }

    /* Scroll reveals — insp. upperquad.com (ScrollMagic + GSAP power2) */
    .uq-pending {
        opacity: 0 !important;
        transform: translateY(32px) !important;
        transition: none !important;
        animation: none !important;
    }
    .uq-visible {
        opacity: 1 !important;
        transform: translateY(0) !important;
        transition:
            opacity var(--uq-duration) var(--uq-ease),
            transform var(--uq-duration) var(--uq-ease) !important;
    }
    .section-title.uq-pending {
        clip-path: inset(0 100% 0 0);
        transform: translateY(12px) !important;
    }
    .section-title.uq-visible {
        clip-path: inset(0 0 0 0);
        transition:
            clip-path 1.05s var(--uq-ease),
            opacity var(--uq-duration) var(--uq-ease),
            transform var(--uq-duration) var(--uq-ease) !important;
    }

    @keyframes metricIn {
        from { opacity: 0; transform: translateY(10px) scale(0.98); }
        to { opacity: 1; transform: translateY(0) scale(1); }
    }

    /* Liquid glass metrics — insp. wabi.ai / linear.app */
    div[data-testid="stMetric"] {
        background: var(--bg-glass) !important;
        backdrop-filter: blur(16px) saturate(180%) !important;
        -webkit-backdrop-filter: blur(16px) saturate(180%) !important;
        border-radius: 14px !important;
        padding: 16px 18px !important;
        border: 1px solid var(--border-glass) !important;
        box-shadow: 0 4px 24px rgba(0,0,0,0.25), inset 0 1px 0 rgba(255,255,255,0.05) !important;
        transition: transform 0.45s var(--uq-ease), box-shadow 0.45s var(--uq-ease), border-color 0.45s var(--uq-ease) !important;
    }
    div[data-testid="stMetric"]:hover {
        transform: translateY(-3px);
        border-color: rgba(183,148,244,0.45) !important;
        box-shadow: 0 8px 32px rgba(183,148,244,0.15), inset 0 1px 0 rgba(255,255,255,0.08) !important;
    }

    /* Sidebar — colaboração (reservada) */
    section[data-testid="stSidebar"] {
        background: rgba(12, 8, 20, 0.78) !important;
        border-right: 1px solid rgba(183, 148, 244, 0.14) !important;
        backdrop-filter: blur(8px);
    }
    section[data-testid="stSidebar"] > div:first-child {
        background-image: none;
        padding-top: 0.5rem;
    }
    section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {
        padding-top: 0 !important;
    }

    .agent-header {
        margin: 0 0 14px 0;
        padding: 0 2px;
    }
    .agent-title-row {
        display: flex;
        align-items: center;
        gap: 10px;
        flex-wrap: wrap;
    }
    .agent-title {
        font-size: 18px;
        font-weight: 800;
        color: var(--text-primary);
        letter-spacing: -0.02em;
        margin: 0;
    }
    .agent-badge {
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        padding: 3px 8px;
        border-radius: 6px;
        background: rgba(183, 148, 244, 0.15);
        color: #90cdf4;
        border: 1px solid rgba(183, 148, 244, 0.35);
    }
    .agent-quick-label {
        font-size: 10px;
        font-weight: 600;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: var(--text-muted);
        margin: 0 0 6px 0;
    }

    .agent-insights {
        margin: 0 0 14px 0;
        padding: 10px 11px;
        border-radius: 12px;
        border: 1px solid rgba(183, 148, 244, 0.18);
        background: linear-gradient(145deg, rgba(183, 148, 244, 0.08) 0%, rgba(12, 8, 20, 0.55) 100%);
    }
    .agent-insights__head {
        display: flex;
        align-items: center;
        gap: 7px;
        margin: 0 0 8px 0;
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: #d6bcfa;
    }
    .agent-insights__spark {
        width: 7px;
        height: 7px;
        border-radius: 999px;
        background: #b794f4;
        box-shadow: 0 0 10px rgba(183, 148, 244, 0.75);
    }
    .agent-insight {
        padding: 8px 0;
        border-top: 1px solid rgba(255, 255, 255, 0.06);
    }
    .agent-insight:first-of-type { border-top: none; padding-top: 0; }
    .agent-insight__tag {
        display: inline-block;
        font-size: 9px;
        font-weight: 700;
        letter-spacing: 0.05em;
        text-transform: uppercase;
        padding: 2px 6px;
        border-radius: 4px;
        margin-bottom: 4px;
    }
    .agent-insight__tag.alert { background: rgba(252, 129, 129, 0.15); color: #fc8181; }
    .agent-insight__tag.trend { background: rgba(99, 179, 237, 0.15); color: #63b3ed; }
    .agent-insight__tag.opportunity { background: rgba(104, 211, 145, 0.15); color: #68d391; }
    .agent-insight__title {
        font-size: 12px;
        font-weight: 600;
        color: rgba(255, 255, 255, 0.92);
        margin: 0 0 3px 0;
        line-height: 1.35;
    }
    .agent-insight__body {
        font-size: 11px;
        line-height: 1.45;
        color: var(--text-muted);
        margin: 0;
    }

    .agent-brief-row [data-testid="column"] button[kind="secondary"] {
        font-size: 11px !important;
        font-weight: 600 !important;
    }

    /* Chart panels — insp. neon.com */
    .stPlotlyChart {
        background: #131415 !important;
        border: 1px solid #494B50 !important;
        border-radius: 4px !important;
        padding: 12px !important;
        box-shadow: none !important;
        transition: border-color 0.2s ease !important;
    }
    .stPlotlyChart:hover {
        border-color: #61646B !important;
        box-shadow: none !important;
    }

    div[data-testid="stDataFrame"] {
        background: #131415 !important;
        border: 1px solid #494B50 !important;
        border-radius: 4px !important;
        overflow: hidden;
    }

    .tab-header {
        font-size: 24px;
        font-weight: 400;
        letter-spacing: -0.02em;
        color: #FFFFFF;
        margin-bottom: 4px;
    }
    .tab-subheader {
        font-size: 13px;
        color: #94979E;
        margin-bottom: 20px;
        line-height: 1.5;
    }
    .section-title {
        font-family: ui-monospace, "Geist Mono", monospace;
        font-size: 11px;
        font-weight: 500;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: #94979E;
        margin: 18px 0 10px 0;
        padding-left: 12px;
        border-left: 3px solid #73bf69;
        text-shadow: none;
    }

    /* Notificações top-right — posição aplicada via JS (Safari-safe) */
    #empresa-x-notif-host {
        display: none !important;
    }
    #empresa-x-notif.ex-notif-wrap {
        position: fixed;
        box-sizing: border-box;
        overflow: hidden;
        pointer-events: none;
        z-index: 99990;
        margin: 0;
        contain: layout style paint;
    }
    #empresa-x-notif .ex-notif-stack {
        width: 100% !important;
        max-width: 100% !important;
    }
    #empresa-x-notif .ex-notif-card,
    #empresa-x-notif .ex-notif-item {
        width: 100% !important;
        max-width: 100% !important;
        box-sizing: border-box !important;
    }
    #empresa-x-notif .ex-notif-row {
        min-width: 0 !important;
    }
    #empresa-x-notif .ex-notif-copy {
        flex: 1 !important;
        min-width: 0 !important;
        overflow: hidden !important;
    }
    #empresa-x-notif .ex-notif-title,
    #empresa-x-notif .ex-notif-body {
        overflow-wrap: anywhere !important;
        word-break: break-word !important;
    }
    #empresa-x-notif .ex-notif-list {
        width: 100% !important;
        max-width: 100% !important;
        overflow-x: hidden !important;
        box-sizing: border-box !important;
    }

</style>
""",
    unsafe_allow_html=True,
)

DARK_TEMPLATE = "plotly_dark"

# Paleta Neon — insp. https://neon.com (Grafana-dark, emerald accent)
NEON = {
    "surface": "#131415",
    "surface_deep": "#18191B",
    "border": "#494B50",
    "grid": "#2d3139",
    "text": "#E4E5E7",
    "text_muted": "#94979E",
    "axis": "#9fa0a3",
    "legend": "#d8d9da",
    "primary": "#73bf69",
    "accent": "#00E599",
    "blue": "#259df4",
    "orange": "#e8912d",
    "yellow": "#f0f075",
    "purple": "#aa99ff",
    "alert": "#ff4c79",
    "degradation": "#ef4444",
}
NEON_SERIES = ["#73bf69", "#00E599", "#259df4", "#aa99ff", "#ffa64c", "#ff4c79"]
NEON_HEATMAP = ["#2C6D4C", "#1E8A58", "#28B875", "#38DC95", "#6DF8BF"]
_MONTH_ABBR_PT = {
    1: "Jan", 2: "Fev", 3: "Mar", 4: "Abr", 5: "Mai", 6: "Jun",
    7: "Jul", 8: "Ago", 9: "Set", 10: "Out", 11: "Nov", 12: "Dez",
}
TODAY = datetime(2026, 5, 26)
DATE_END = TODAY
DATES_MONTHLY = pd.date_range(end=datetime(TODAY.year, TODAY.month, 1), periods=12, freq="MS")
DATE_START = pd.Timestamp(DATES_MONTHLY[0]).to_pydatetime()
DATES_DAILY = pd.date_range(start=DATE_START, end=DATE_END, freq="D")
MONTHS_PT = [_MONTH_ABBR_PT[d.month] for d in DATES_MONTHLY]
DATA_VERSION = "2026-05-26-collab6"
MARKETS_MAIN = ["Portugal", "Espanha", "França", "Reino Unido", "Alemanha", "Escandinávia"]
MARKETS_EXPANSION = ["Itália", "Grécia", "Bálticos", "Médio Oriente", "Japão", "EUA"]
MARKETS_ALL = MARKETS_MAIN + MARKETS_EXPANSION

PROCESS_TYPES_BPM = [
    "Aprovação Documental",
    "Change Control",
    "Submissão Regulamentar",
    "Onboarding Parceiro",
    "Reclamação",
]
PROCESS_STATUS_BPM = ["Em curso", "Concluído", "Em atraso", "Escalado"]

# Bklit Studio — presets violet + lime + warm (+ acentos extra para 9 matizes únicos)
BK_PRESET_VIOLET = ["#c084fc", "#67e8f9", "#a78bfa", "#22d3ee", "#6366f1"]
BK_PRESET_LIME = ["#bef264", "#a3e635", "#84cc16", "#65a30d", "#4d7c0f"]
BK_PRESET_WARM = ["#fcd34d", "#fb923c", "#f97316", "#ea580c", "#c2410c"]
BK_PRESET_ACCENT = ["#818cf8", "#38bdf8", "#2dd4bf", "#f472b6", "#ef4444", "#eab308"]

# 9 cores distintas — sem repetir famílias verde/laranja entre nós
BK_SANKEY_BPM_COLORS = {
    "Aprovação Documental": BK_PRESET_VIOLET[0],    # violet
    "Change Control": BK_PRESET_ACCENT[0],          # indigo
    "Submissão Regulamentar": BK_PRESET_WARM[0],    # gold
    "Onboarding Parceiro": BK_PRESET_VIOLET[3],     # cyan
    "Reclamação": BK_PRESET_ACCENT[3],              # rose
    "Em curso": BK_PRESET_ACCENT[1],                # sky blue
    "Concluído": BK_PRESET_LIME[2],                 # verde (único)
    "Em atraso": BK_PRESET_ACCENT[5],               # amarelo âmbar
    "Escalado": BK_PRESET_ACCENT[4],                # vermelho
}

# Fallback genérico (ordem: 5 origem + 4 destino)
BK_SANKEY_NODE_COLORS = list(BK_SANKEY_BPM_COLORS.values())
BK_SANKEY_COLORS = BK_PRESET_VIOLET + BK_PRESET_LIME[:2] + BK_PRESET_WARM[:2]

# Paleta consistente para os 6 mercados principais (+ cores extra para expansão em gráficos longos)
MKT_COLORS_MAIN = NEON_SERIES[: len(MARKETS_MAIN)]
MKT_COLORS_ALL = MKT_COLORS_MAIN + ["#47D18C", "#34D59A", "#39A57D", "#61646B", "#797D86", "#94979E"][: len(MARKETS_EXPANSION)]

ISO_COUNTRY = {
    "Portugal": "PRT",
    "Espanha": "ESP",
    "França": "FRA",
    "Reino Unido": "GBR",
    "Alemanha": "DEU",
    "Escandinávia": "SWE",
    "Itália": "ITA",
    "Grécia": "GRC",
    "Bálticos": "EST",
    "Médio Oriente": "ARE",
    "Japão": "JPN",
    "EUA": "USA",
}

MARKET_GEO = {
    "Portugal": {"lat": 38.7, "lon": -9.1},
    "Espanha": {"lat": 40.4, "lon": -3.7},
    "França": {"lat": 46.6, "lon": 2.2},
    "Reino Unido": {"lat": 53.5, "lon": -2.5},
    "Alemanha": {"lat": 51.2, "lon": 10.4},
    "Escandinávia": {"lat": 62.0, "lon": 15.0},
    "Itália": {"lat": 42.8, "lon": 12.5},
    "Grécia": {"lat": 39.0, "lon": 22.0},
    "Bálticos": {"lat": 56.5, "lon": 24.0},
    "Médio Oriente": {"lat": 25.2, "lon": 55.3},
    "Japão": {"lat": 36.2, "lon": 138.3},
    "EUA": {"lat": 39.8, "lon": -98.6},
}

MARKET_SPREAD = {
    "Portugal": 5.5,
    "Espanha": 7.5,
    "França": 7.0,
    "Reino Unido": 6.0,
    "Alemanha": 6.5,
    "Escandinávia": 11.0,
    "Itália": 6.0,
    "Grécia": 5.0,
    "Bálticos": 7.0,
    "Médio Oriente": 12.0,
    "Japão": 6.5,
    "EUA": 14.0,
}


@st.cache_data
def generate_data(_version=DATA_VERSION):
    np.random.seed(42)
    data = {}
    n_days = len(DATES_DAILY)

    # ── TAB 1: PRODUÇÃO (MES) ───────────────────────────────────────────────
    base_prod = 50000
    trend = np.linspace(0, 2000, n_days)
    seasonal = 3000 * np.sin(np.linspace(0, 4 * np.pi, n_days))
    noise = np.random.normal(0, 1500, n_days)
    daily_prod = np.clip(base_prod + trend + seasonal + noise, 32000, 62000).astype(int)
    daily_defect_pct = np.clip(
        0.85 + 0.25 * np.sin(np.linspace(0, 2 * np.pi, n_days)) + np.random.normal(0, 0.08, n_days),
        0.35,
        2.0,
    )

    data["daily_production"] = pd.DataFrame(
        {"data": DATES_DAILY, "producao": daily_prod, "target": 50000, "defeito_pct": daily_defect_pct}
    )

    lines = ["Linha A", "Linha B", "Linha C", "Linha D"]
    defect_base = np.array([0.9, 1.1, 0.7, 1.3])
    defect_matrix = np.clip(defect_base[:, None] + np.random.normal(0, 0.15, (4, 12)), 0.3, 2.5)
    data["defect_heatmap"] = pd.DataFrame(defect_matrix, index=lines, columns=MONTHS_PT)

    n_batches_month = 12
    statuses = []
    rng_batch = np.random.RandomState(42)
    for _ in range(12):
        apr = int(np.clip(rng_batch.normal(18, 2), 12, 22))
        rej = max(0, int(rng_batch.poisson(1)))
        pend = max(0, 20 - apr - rej)
        statuses.append({"Aprovado": apr, "Pendente": pend, "Rejeitado": rej})
    data["batch_status"] = pd.DataFrame(statuses, index=MONTHS_PT)

    lots = []
    rs = np.random.RandomState(43)
    n_lots = 10
    batch_base = 4120
    for i in range(n_lots):
        qty = int(np.clip(rs.normal(185000, 8000), 160000, 210000))
        defects = int(rs.poisson(2 + (i % 3)))
        aql = round(defects / qty * 1000, 3)
        status = "Aprovado" if aql < 1.5 else ("Pendente" if aql < 2.5 else "Rejeitado")
        days_ago = (n_lots - 1 - i) * 3
        ts_day = (DATE_END - timedelta(days=days_ago)).replace(hour=0, minute=0, second=0, microsecond=0)
        ts_dt = ts_day.replace(hour=int(rs.randint(6, 21)), minute=int(rs.randint(0, 59)))
        lots.append(
            {
                "Lote": f"LOT-2026-{batch_base + i}",
                "Quantidade": qty,
                "Defeitos": defects,
                "AQL": aql,
                "Estado": status,
                "Timestamp": ts_dt.strftime("%Y-%m-%d %H:%M"),
            }
        )
    data["batches"] = pd.DataFrame(lots).sort_values("Timestamp", ascending=False).reset_index(drop=True)
    data["aql_score"] = 0.82
    data["uptime_pct"] = float(np.clip(97.2 + np.random.normal(0, 0.35), 96.0, 99.2))

    # ── TAB 2: MANUTENÇÃO PREDITIVA ──────────────────────────────────────────
    equipment = ["Conveyor", "Inspection Camera", "Packaging Machine", "Quality Scanner"]
    health_scores = list(np.clip(np.array([76, 92, 64, 89]) + np.random.normal(0, 2, 4), 45, 100))
    days_since_maint = [42, 14, 71, 28]
    maint_costs_equip = [3400, 920, 5600, 1550]

    data["equipment"] = pd.DataFrame(
        {
            "equipamento": equipment,
            "health": health_scores,
            "dias_manut": days_since_maint,
            "custo": maint_costs_equip,
        }
    )

    maint_types = ["Preventiva", "Corretiva", "Preditiva"]
    t_m = np.arange(12)
    preventiva = 7500 + 200 * np.sin(t_m / 2) + np.random.normal(0, 350, 12)
    preditiva = 1200 + t_m * 260 + np.random.normal(0, 200, 12)
    corretiva = 5200 - t_m * 280 + np.random.normal(0, 400, 12)
    corretiva = np.clip(corretiva, 900, 6500)
    preditiva = np.clip(preditiva, 800, 4800)

    data["maint_costs"] = pd.DataFrame(
        {"Preventiva": preventiva, "Corretiva": corretiva, "Preditiva": preditiva}, index=MONTHS_PT
    )

    alerts = []
    sev_list = ["Crítico", "Alto", "Médio", "Baixo"]
    actions = [
        "Substituir rolamento prioritariamente",
        "Agendar limpeza do sensor óptico",
        "Verificar calibração ISO",
        "Lubrificação programada",
        "Inspeção termográfica ampliada",
        "Ajustar pressão pneumática",
    ]
    r_al = np.random.RandomState(44)
    for i in range(8):
        fail_d = DATE_END + timedelta(days=int(r_al.randint(5, 40)))
        alerts.append(
            {
                "Equipamento": equipment[r_al.randint(0, 4)],
                "Severidade": r_al.choice(sev_list, p=[0.12, 0.28, 0.38, 0.22]),
                "Falha Prevista": fail_d.strftime("%Y-%m-%d"),
                "Ação Recomendada": r_al.choice(actions),
            }
        )
    data["alerts"] = pd.DataFrame(alerts)

    rf = np.random.RandomState(45)
    pred_failures = np.maximum(0, (1.4 + 0.08 * np.arange(12) + rf.normal(0, 0.35, 12)).round(1))
    actual_failures = np.maximum(0, pred_failures + rf.normal(0, 0.45, 12))
    data["failures"] = pd.DataFrame(
        {"mes": MONTHS_PT, "previsto": pred_failures.round(1), "real": actual_failures.round(1)}
    )

    # ── TAB 3: QUALIDADE & REGULAMENTAR ─────────────────────────────────────
    data["capa_status"] = {
        "Aberta": 8,
        "Em investigação": 11,
        "Ação corretiva": 10,
        "Fechada": 33,
    }

    complaints = {}
    r_q = np.random.RandomState(46)
    bases = {"Portugal": 3, "Espanha": 5, "França": 4, "Reino Unido": 6, "Alemanha": 4, "Escandinávia": 2}
    for mkt, base in bases.items():
        complaints[mkt] = np.clip(r_q.poisson(base, 12), 0, 18)
    data["complaints"] = pd.DataFrame(complaints, index=MONTHS_PT)

    cert_types = ["CE", "FDA", "ISO 13485", "MDSAP"]
    certs = []
    r_c = np.random.RandomState(47)
    anchor = DATE_END
    for mkt in MARKETS_MAIN:
        for ct in cert_types:
            days_left = int(r_c.uniform(35, 900))
            exp = anchor + timedelta(days=days_left)
            if days_left > 180:
                urgency = ">6 meses"
            elif days_left > 90:
                urgency = "3–6 meses"
            else:
                urgency = "<3 meses"
            certs.append(
                {
                    "Mercado": mkt,
                    "Certificação": ct,
                    "Início": (exp - timedelta(days=365 * 3 + r_c.randint(0, 120))).strftime("%Y-%m-%d"),
                    "Expira": exp.strftime("%Y-%m-%d"),
                    "Dias Restantes": days_left,
                    "Estado": urgency,
                }
            )
    data["certifications"] = pd.DataFrame(certs)

    complaint_types = {
        "Defeito de produto": {"Crítico": 12, "Alto": 28, "Médio": 35, "Baixo": 15},
        "Embalagem": {"Crítico": 3, "Alto": 11, "Médio": 22, "Baixo": 18},
        "Entrega": {"Crítico": 1, "Alto": 8, "Médio": 19, "Baixo": 24},
        "Documentação": {"Crítico": 0, "Alto": 4, "Médio": 12, "Baixo": 31},
    }
    treemap_rows = []
    for ctype, sevs in complaint_types.items():
        for sev, val in sevs.items():
            treemap_rows.append({"Tipo": ctype, "Severidade": sev, "Contagem": val})
    data["complaint_treemap"] = pd.DataFrame(treemap_rows)

    # ── TAB 4: COMERCIAL & PARCEIROS ─────────────────────────────────────────
    rev_base = {
        "Portugal": 185000,
        "Espanha": 325000,
        "França": 288000,
        "Reino Unido": 418000,
        "Alemanha": 378000,
        "Escandinávia": 198000,
        "Itália": 48000,
        "Grécia": 19000,
        "Bálticos": 12500,
        "Médio Oriente": 36000,
        "Japão": 29000,
        "EUA": 58000,
    }
    rev_monthly = {}
    r_cm = np.random.RandomState(48)
    for mkt, base in rev_base.items():
        if mkt in MARKETS_MAIN:
            growth = np.linspace(1.0, 1.11, 12)
        else:
            growth = np.linspace(0.35, 1.55, 12)
        rev_monthly[mkt] = (base * growth * r_cm.normal(1, 0.045, 12)).astype(int)
    data["revenue_monthly"] = pd.DataFrame(rev_monthly, index=MONTHS_PT)

    pipeline_stages = ["Lead", "Qualificado", "Proposta", "Negociação", "Fechado"]
    pipeline_values = [862000, 635000, 402000, 228000, 132000]
    data["pipeline"] = pd.DataFrame({"Fase": pipeline_stages, "Valor": pipeline_values})

    partner_names = [
        "MedSupply Iberia",
        "Nordic HealthTech",
        "UK MedTrade",
        "Franco-Med",
        "Deutsche Klinik",
        "Benelux Care",
        "ItalMed Dist.",
        "HellasMed",
        "Baltic Health",
        "Gulf Medical Co.",
    ]
    partners = []
    r_p = np.random.RandomState(49)
    for i, name in enumerate(partner_names):
        partners.append(
            {
                "Parceiro": name,
                "Receita": int(r_p.uniform(65000, 520000)),
                "Satisfação": round(float(r_p.uniform(3.3, 4.95)), 1),
                "Anos": int(r_p.uniform(1, 11)),
            }
        )
    data["partners"] = pd.DataFrame(partners).sort_values("Receita", ascending=False)

    # ── TAB 5: KPIs & ANOMALIAS ───────────────────────────────────────────────
    kpi_names = ["Produção Diária", "Taxa Defeito", "Receita Mensal", "SLA Compliance", "Queixas"]
    kpi_data = {}
    r_k = np.random.RandomState(50)
    for idx, kpi in enumerate(kpi_names):
        base_val = 62 + idx * 6 + r_k.normal(0, 2)
        trend_k = np.linspace(0, r_k.uniform(-4, 8), n_days)
        series = base_val + trend_k + r_k.normal(0, 2.8, n_days)
        for _ in range(r_k.randint(3, 6)):
            start_idx = r_k.randint(14, n_days - 25)
            duration = r_k.randint(4, 14)
            direction = r_k.choice([-1, 1])
            series[start_idx : start_idx + duration] += direction * r_k.uniform(14, 26)
        kpi_data[kpi] = series
    data["kpi_timeseries"] = pd.DataFrame(kpi_data, index=DATES_DAILY)

    weeks = pd.date_range(DATE_START, DATE_END, freq="W-MON")
    week_labels = [f"S{k+1}" for k in range(len(weeks))]
    r_w = np.random.RandomState(51)
    week_heat = []
    for i_k, _kpi in enumerate(kpi_names):
        lam_vec = np.clip(0.5 + 0.12 * i_k + 0.25 * np.sin(np.linspace(0, 5, len(weeks))), 0.15, 6)
        row = r_w.poisson(lam_vec)
        week_heat.append(row)
    data["anomaly_by_kpi_week"] = pd.DataFrame(week_heat, index=kpi_names, columns=week_labels)

    anomaly_counts = {
        "Produção": [2, 1, 3, 1, 2, 0, 1, 3, 2, 1, 2, 1],
        "Comercial": [1, 0, 1, 2, 1, 0, 0, 1, 1, 2, 1, 0],
        "Qualidade": [1, 2, 1, 0, 1, 1, 2, 1, 0, 1, 1, 2],
        "Logística": [0, 1, 0, 1, 2, 1, 0, 1, 0, 1, 1, 0],
        "Financeiro": [1, 0, 0, 1, 0, 0, 1, 0, 1, 0, 0, 1],
    }
    data["anomaly_counts"] = pd.DataFrame(anomaly_counts, index=MONTHS_PT)

    scatter_anomalies = []
    r_s = np.random.RandomState(52)
    cats = list(anomaly_counts.keys())
    for _ in range(42):
        scatter_anomalies.append(
            {
                "Severidade": float(r_s.uniform(1, 10)),
                "Tempo Resolução (h)": float(r_s.exponential(12) + 0.5),
                "Categoria": r_s.choice(cats),
            }
        )
    data["anomaly_scatter"] = pd.DataFrame(scatter_anomalies)

    # ── TAB 6: SAÚDE DOS DADOS ────────────────────────────────────────────────
    datasets = [
        "producao.diaria",
        "producao.lotes",
        "producao.defeitos",
        "comercial.oportunidades",
        "comercial.parceiros",
        "comercial.receita",
        "qualidade.capas",
        "qualidade.reclamacoes",
        "qualidade.certificados",
        "logistica.envios",
        "logistica.stocks",
        "financeiro.contabilidade",
        "iot.sensores_linha_a",
        "iot.sensores_linha_b",
    ]
    r_d = np.random.RandomState(53)
    freshness = np.clip(r_d.normal(72, 18, len(datasets)), 15, 100)
    data["data_freshness"] = pd.DataFrame(
        {
            "Dataset": datasets,
            "Freshness": freshness,
            "Cor": ["green" if f > 80 else ("orange" if f > 50 else "red") for f in freshness],
        }
    ).sort_values("Freshness")

    dq_scores = {}
    r_dq = np.random.RandomState(54)
    for metric in ["Volume", "Frescura", "Schema", "Distribuição"]:
        base_q = 82 + r_dq.uniform(-3, 8)
        trend_q = np.linspace(0, r_dq.uniform(-4, 6), 12)
        dq_scores[metric] = np.clip(base_q + trend_q + r_dq.normal(0, 1.8, 12), 55, 99)
    data["data_quality"] = pd.DataFrame(dq_scores, index=MONTHS_PT)

    incident_sources = {
        "Produção": {"Crítico": 2, "Alto": 5, "Médio": 9},
        "Comercial": {"Crítico": 1, "Alto": 4, "Médio": 6},
        "Qualidade": {"Crítico": 0, "Alto": 2, "Médio": 5},
        "Logística": {"Crítico": 1, "Alto": 4, "Médio": 8},
    }
    inc_rows = []
    for src, sevs in incident_sources.items():
        for sev, cnt in sevs.items():
            inc_rows.append({"Sistema": src, "Severidade": sev, "Contagem": cnt})
    data["incident_treemap"] = pd.DataFrame(inc_rows)

    incident_types = [
        "Anomalia de volume",
        "Mudança de schema",
        "Alerta de frescura",
        "Desvio de distribuição",
    ]
    incidents_table = []
    r_i = np.random.RandomState(55)
    for i in range(12):
        incidents_table.append(
            {
                "Tabela": r_i.choice(datasets),
                "Tipo": r_i.choice(incident_types),
                "Severidade": r_i.choice(["Crítico", "Alto", "Médio", "Baixo"]),
                "Estado": r_i.choice(["Aberto", "Em análise", "Resolvido"]),
                "Timestamp": (DATE_END - timedelta(days=i * 2)).strftime("%Y-%m-%d %H:%M"),
            }
        )
    data["incidents_table"] = pd.DataFrame(incidents_table)

    # ── TAB 7: BPM ──────────────────────────────────────────────────────────
    sankey_flows = []
    r_b = np.random.RandomState(56)
    for ptype in PROCESS_TYPES_BPM:
        for status in PROCESS_STATUS_BPM:
            w = int(np.clip(r_b.normal(12, 6), 2, 35))
            sankey_flows.append({"Processo": ptype, "Estado": status, "Valor": w})
    data["sankey_flows"] = pd.DataFrame(sankey_flows)

    avg_days = {
        "Aprovação Documental": 4.1,
        "Change Control": 17.8,
        "Submissão Regulamentar": 47.2,
        "Onboarding Parceiro": 21.3,
        "Reclamação": 7.9,
    }
    sla_target = {
        "Aprovação Documental": 5,
        "Change Control": 20,
        "Submissão Regulamentar": 60,
        "Onboarding Parceiro": 30,
        "Reclamação": 10,
    }
    data["process_times"] = pd.DataFrame(
        {
            "Processo": list(avg_days.keys()),
            "Média (dias)": list(avg_days.values()),
            "SLA Target": list(sla_target.values()),
        }
    )

    sla_trend = np.clip(np.linspace(83, 93.5, 12) + r_b.normal(0, 1.8, 12), 74, 98)
    data["sla_trend"] = pd.DataFrame({"Mês": MONTHS_PT, "SLA (%)": sla_trend})

    departments = ["Qualidade", "Regulamentar", "Comercial", "Produção"]
    dept_data = {}
    r_dep = np.random.RandomState(57)
    for dept in departments:
        dept_data[dept] = {
            st: int(np.clip(r_dep.normal(10, 4), 2, 28)) for st in PROCESS_STATUS_BPM
        }
    data["dept_processes"] = pd.DataFrame(dept_data).T

    # ── TAB 8: VoC ───────────────────────────────────────────────────────────
    nps_data = {}
    r_n = np.random.RandomState(58)
    for mkt in MARKETS_MAIN:
        promoters = int(np.clip(r_n.normal(58, 8), 38, 75))
        detractors = int(np.clip(r_n.normal(11, 4), 4, 22))
        passives = max(5, 100 - promoters - detractors)
        nps_data[mkt] = {"Promotores": promoters, "Passivos": passives, "Detratores": detractors}
    data["nps_by_market"] = pd.DataFrame(nps_data).T

    base_csat_mk = {
        "Portugal": 4.05,
        "Espanha": 3.95,
        "França": 4.15,
        "Reino Unido": 3.88,
        "Alemanha": 4.22,
        "Escandinávia": 4.35,
    }
    csat_monthly = {}
    for mkt in MARKETS_MAIN:
        base_csat = base_csat_mk[mkt]
        walk = np.cumsum(r_n.normal(0, 0.08, 12))
        csat_monthly[mkt] = np.clip(base_csat + np.linspace(0, 0.35, 12) + walk, 2.8, 5.0)
    data["csat_monthly"] = pd.DataFrame(csat_monthly, index=MONTHS_PT)

    themes = [
        "Qualidade do produto",
        "Prazo de entrega",
        "Suporte técnico",
        "Documentação",
        "Preço / condições",
        "Embalagem",
        "Comunicação",
        "Rastreabilidade",
    ]
    r_th = np.random.RandomState(59)
    theme_freq = sorted(
        [{"Tema": t, "Frequência": int(r_th.uniform(28, 142))} for t in themes],
        key=lambda x: x["Frequência"],
    )
    data["feedback_themes"] = pd.DataFrame(theme_freq)

    partner_voc = []
    for pv_i, (_, row) in enumerate(data["partners"].iterrows()):
        r_pv = np.random.RandomState(200 + pv_i)
        sat = round(float(row["Satisfação"] + r_pv.normal(0, 0.25)), 1)
        sat = float(np.clip(sat, 2.0, 5.0))
        partner_voc.append(
            {
                "Parceiro": row["Parceiro"],
                "Satisfação": sat,
                "Receita": row["Receita"],
                "Em risco": r_pv.choice([True, False], p=[0.18, 0.82]),
            }
        )
    data["partner_voc"] = pd.DataFrame(partner_voc)

    all_p = sum(int(v["Promotores"]) for v in nps_data.values())
    all_d = sum(int(v["Detratores"]) for v in nps_data.values())
    total = sum(
        int(v["Promotores"]) + int(v["Passivos"]) + int(v["Detratores"]) for v in nps_data.values()
    )
    data["global_nps"] = int(round((all_p - all_d) / total * 100))

    # ── COLABORAÇÃO: TRIAGEM INTELIGENTE ────────────────────────────────────
    data["team_members"] = [
        {"id": "ana", "name": "Ana Ribeiro", "initials": "AR", "team": "Qualidade"},
        {"id": "joao", "name": "João Silva", "initials": "JS", "team": "Produção"},
        {"id": "maria", "name": "Maria Costa", "initials": "MC", "team": "Regulamentar"},
        {"id": "pedro", "name": "Pedro Nunes", "initials": "PN", "team": "Manutenção"},
        {"id": "sofia", "name": "Sofia Mendes", "initials": "SM", "team": "Dados"},
        {"id": "emil", "name": "Emil Kozlov", "initials": "EK", "team": "Dados"},
    ]

    triage_queue = [
        {
            "id": "OPS-2401",
            "title": "Taxa de defeito Linha C acima do AQL por 3 turnos",
            "source": "Slack · produção",
            "module": "Produção",
            "priority": "Alto",
            "created_hours": 1,
        },
        {
            "id": "OPS-2402",
            "title": "Dashboard mobile demora a abrir após idle prolongado",
            "source": "Integração · Zendesk",
            "module": "Dados",
            "priority": "Médio",
            "created_hours": 4,
        },
        {
            "id": "OPS-2403",
            "title": "Schema sales_orders_v2 alterado sem aviso à equipa BI",
            "source": "Pipeline · alerta automático",
            "module": "Dados",
            "priority": "Alto",
            "created_hours": 6,
        },
        {
            "id": "OPS-2404",
            "title": "CAPA #882 aberta há 12 dias sem owner atribuído",
            "source": "Qualidade · BPM",
            "module": "Qualidade",
            "priority": "Crítico",
            "created_hours": 8,
        },
        {
            "id": "OPS-2405",
            "title": "Falha prevista no Conveyor — janela em 9 dias",
            "source": "IoT · manutenção preditiva",
            "module": "Manutenção",
            "priority": "Alto",
            "created_hours": 12,
        },
        {
            "id": "OPS-2406",
            "title": "Reclamação Espanha — lote LOT-2026-4123 (embalagem)",
            "source": "VoC · parceiro",
            "module": "Comercial",
            "priority": "Médio",
            "created_hours": 18,
        },
    ]

    triage_intel = {
        "OPS-2401": {
            "assignee": {
                "name": "Ana Ribeiro",
                "initials": "AR",
                "why": [
                    "3 CAPAs abertas em Qualidade com SLA esta semana",
                    "Resolveu OPS-2380 (heatmap Linha C) em 48 h",
                ],
                "alternatives": [
                    {"name": "Maria Costa", "initials": "MC"},
                    {"name": "Sofia Mendes", "initials": "SM"},
                ],
            },
            "team": {
                "name": "Qualidade",
                "why": [
                    "Origem IoT + métrica AQL abaixo do alvo",
                    "Regra: desvios de produção → equipa QA",
                ],
                "alternatives": [{"name": "Produção"}, {"name": "Manutenção"}],
            },
            "labels": [
                {
                    "name": "Bug",
                    "applied": True,
                    "why": ["Spike de defeito detectado na Linha C", "Padrão similar a OPS-2380"],
                    "alternatives": [{"name": "CAPA"}, {"name": "Produção"}],
                },
                {
                    "name": "Produção",
                    "applied": False,
                    "why": ["Módulo de origem = Produção", "Impacto em throughput diário"],
                    "alternatives": [{"name": "Bug"}, {"name": "AQL"}],
                },
            ],
            "duplicate": None,
            "related": [
                {"id": "OPS-2380", "title": "Heatmap Linha C — pico em Março", "status": "done"},
            ],
        },
        "OPS-2402": {
            "assignee": {
                "name": "Emil Kozlov",
                "initials": "EK",
                "why": [
                    "Owner do pipeline de dados mobile",
                    "Corrigiu 2 issues de performance no último sprint",
                ],
                "alternatives": [
                    {"name": "Sofia Mendes", "initials": "SM"},
                    {"name": "Sara Almeida", "initials": "SA"},
                ],
            },
            "team": {
                "name": "Dados",
                "why": ["Stack trace aponta para API de integração", "Freshness ab abaixo de 80%"],
                "alternatives": [{"name": "Mobile"}, {"name": "Comercial"}],
            },
            "labels": [
                {
                    "name": "Performance",
                    "applied": True,
                    "why": ["Spinner > 8 s no arranque", "Latência P95 acima do SLO"],
                    "alternatives": [{"name": "Integração"}, {"name": "Mobile"}],
                },
                {
                    "name": "Mobile",
                    "applied": True,
                    "why": ["Relatado em build iOS e Android", "Duplicado provável com OPS-2395"],
                    "alternatives": [{"name": "Performance"}],
                },
            ],
            "duplicate": {
                "id": "OPS-2388",
                "title": "Loading spinner keeps running on startup",
                "status": "in_progress",
            },
            "related": [
                {"id": "OPS-2395", "title": "Mobile app takes a long time to open", "status": "todo"},
            ],
        },
        "OPS-2403": {
            "assignee": {
                "name": "Sofia Mendes",
                "initials": "SM",
                "why": [
                    "Mantém contratos schema sales_orders",
                    "On-call de integração esta semana",
                ],
                "alternatives": [
                    {"name": "Emil Kozlov", "initials": "EK"},
                    {"name": "Sara Almeida", "initials": "SA"},
                ],
            },
            "team": {
                "name": "Dados",
                "why": ["Erro de schema na ingestão ERP→lake", "Dataset sales_orders afectado"],
                "alternatives": [{"name": "Regulamentar"}, {"name": "Comercial"}],
            },
            "labels": [
                {
                    "name": "Integração",
                    "applied": True,
                    "why": ["Falha na sync incremental 03:00 UTC", "Campo order_date inconsistente"],
                    "alternatives": [{"name": "Schema"}, {"name": "Freshness"}],
                },
                {
                    "name": "Schema",
                    "applied": False,
                    "why": ["Breaking change no source ODBC", "Validação dbt falhou"],
                    "alternatives": [{"name": "Integração"}],
                },
            ],
            "duplicate": None,
            "related": [
                {"id": "OPS-2371", "title": "Freshness sales_orders abaixo de 80%", "status": "in_progress"},
            ],
        },
        "OPS-2404": {
            "assignee": {
                "name": "Maria Costa",
                "initials": "MC",
                "why": [
                    "Lead de CAPA e auditorias ISO",
                    "Trata SLA regulamentar há 18 meses",
                ],
                "alternatives": [
                    {"name": "Ana Ribeiro", "initials": "AR"},
                    {"name": "Pedro Nunes", "initials": "PN"},
                ],
            },
            "team": {
                "name": "Regulamentar",
                "why": ["Certificação ISO 9001 em janela de renovação", "Documentação CAPA pendente"],
                "alternatives": [{"name": "Qualidade"}, {"name": "Comercial"}],
            },
            "labels": [
                {
                    "name": "CAPA",
                    "applied": True,
                    "why": ["Non-conformidade identificada em auditoria interna", "Prazo legal 30 dias"],
                    "alternatives": [{"name": "SLA"}, {"name": "ISO"}],
                },
                {
                    "name": "SLA",
                    "applied": True,
                    "why": ["Resposta regulatória com deadline 15/06", "Prioridade Alta no inbox"],
                    "alternatives": [{"name": "CAPA"}],
                },
            ],
            "duplicate": None,
            "related": [],
        },
        "OPS-2405": {
            "assignee": {
                "name": "Pedro Nunes",
                "initials": "PN",
                "why": [
                    "Técnico sénior Conveyor Belt A",
                    "Histórico de rolamentos e vibração",
                ],
                "alternatives": [
                    {"name": "Inês Costa", "initials": "IC"},
                    {"name": "João Ferreira", "initials": "JF"},
                ],
            },
            "team": {
                "name": "Manutenção",
                "why": ["Sensor IoT de vibração acima do limiar", "Equipamento crítico na Linha A"],
                "alternatives": [{"name": "Produção"}, {"name": "Qualidade"}],
            },
            "labels": [
                {
                    "name": "Preditiva",
                    "applied": True,
                    "why": ["Modelo ML previu falha em 72 h", "Correlação com OPS-2362"],
                    "alternatives": [{"name": "Correctiva"}, {"name": "IoT"}],
                },
            ],
            "duplicate": None,
            "related": [
                {"id": "OPS-2362", "title": "Conveyor — rolamento com vibração elevada", "status": "in_progress"},
            ],
        },
        "OPS-2406": {
            "assignee": {
                "name": "João Silva",
                "initials": "JS",
                "why": [
                    "Account manager Espanha + Portugal",
                    "Trata reclamações VoC embalagem",
                ],
                "alternatives": [
                    {"name": "Miguel Santos", "initials": "MS"},
                    {"name": "Rita Mendes", "initials": "RM"},
                ],
            },
            "team": {
                "name": "Comercial",
                "why": ["Reclamação parceiro tier-1", "Impacto NPS região ES"],
                "alternatives": [{"name": "Qualidade"}, {"name": "Produção"}],
            },
            "labels": [
                {
                    "name": "VoC",
                    "applied": False,
                    "why": ["NPS parceiro 6.2 (−1.4 pp)", "Verbatim menciona embalagem"],
                    "alternatives": [{"name": "Embalagem"}, {"name": "Reclamação"}],
                },
                {
                    "name": "Embalagem",
                    "applied": True,
                    "why": ["3 tickets similares em Abril–Maio", "Lote L-4421 referenciado"],
                    "alternatives": [{"name": "VoC"}, {"name": "Produção"}],
                },
            ],
            "duplicate": None,
            "related": [
                {"id": "OPS-2390", "title": "Reclamações Espanha — tendência Março", "status": "todo"},
            ],
        },
    }
    data["triage_queue"] = triage_queue
    data["triage_intelligence"] = triage_intel
    data["triage_responsibility"] = {
        "member": "Ana Ribeiro",
        "initials": "AR",
        "window": "09:00 – 18:00 WET",
        "source": "Escala manual",
        "next_rotation": "Pedro Nunes · amanhã",
    }

    return data


def ensure_static_glb_file(source: Path) -> bool:
    """Garante GLB em static/ — symlinks são rejeitados pelo Streamlit."""
    STATIC_DIR.mkdir(exist_ok=True)
    dest = STATIC_DIR / source.name

    if dest.exists() and not dest.is_symlink() and dest.stat().st_size > 0:
        return True

    if not source.exists():
        return False

    if dest.exists() or dest.is_symlink():
        if dest.is_symlink():
            dest.unlink()
        elif dest.stat().st_size == source.stat().st_size:
            return True
        else:
            dest.unlink()

    try:
        os.link(source, dest)
    except OSError:
        shutil.copy2(source, dest)
    return dest.exists() and dest.stat().st_size > 0


def ensure_all_static_glbs(models: list[dict]) -> list[dict]:
    ready = []
    for m in models:
        name = m["file"]
        static_path = STATIC_DIR / name
        root_path = APP_DIR / name
        src = root_path if root_path.exists() else static_path
        if ensure_static_glb_file(src):
            ready.append(m)
    return ready


def _js_app_window_block() -> str:
    """Resolve o documento da app Streamlit a partir de um component iframe (Cloud-safe)."""
    return """
          const win = (function () {
            function hasApp(w) {
              try {
                return !!(w && w.document && w.document.querySelector('[data-testid="stApp"]'));
              } catch (e) {
                return false;
              }
            }
            try {
              if (hasApp(window.parent)) return window.parent;
            } catch (e) { /* cross-origin */ }
            if (hasApp(window)) return window;
            try {
              return window.parent;
            } catch (e) {
              return window;
            }
          })();
          const doc = win.document;
          if (!doc || !doc.body) return;
"""


def _js_static_url_helpers(glb_cdn_base: str = GLB_CDN_BASE) -> str:
    cdn = json.dumps((glb_cdn_base or "").rstrip("/"))
    return f"""
          const __GLB_CDN_BASE = {cdn};
          function __staticUrlCandidates(file) {{
            const out = [];
            const roots = [];
            try {{ roots.push(window.parent); }} catch (e) {{ /* ignore */ }}
            roots.push(window);
            roots.forEach(function (root) {{
              try {{
                const origin = root.location.origin;
                const path = root.location.pathname || "";
                const base = path.replace(/\\/[^/]*$/, "").replace(/\\/+$/, "");
                ["/app/static/", base + "/app/static/"].forEach(function (prefix) {{
                  out.push(origin + prefix + file);
                }});
              }} catch (e) {{ /* ignore */ }}
            }});
            if (__GLB_CDN_BASE) out.push(__GLB_CDN_BASE + "/" + file);
            return out.filter(function (v, i, a) {{ return v && a.indexOf(v) === i; }});
          }}
          function __isGlbBuffer(buf) {{
            if (!buf || buf.byteLength < 12) return false;
            try {{
              return new TextDecoder().decode(new Uint8Array(buf, 0, 4)) === "glTF";
            }} catch (e) {{
              return false;
            }}
          }}
          async function __ensureModelViewerReady() {{
            if (customElements.get("model-viewer")) return;
            await Promise.race([
              customElements.whenDefined("model-viewer"),
              new Promise(function (resolve) {{ setTimeout(resolve, 12000); }}),
            ]);
          }}
          async function __loadGlbIntoModelViewer(mv, file) {{
            await __ensureModelViewerReady();
            const candidates = __staticUrlCandidates(file);
            for (const url of candidates) {{
              try {{
                const res = await fetch(url);
                if (!res.ok) continue;
                const ct = (res.headers.get("content-type") || "").toLowerCase();
                if (ct.includes("text/html")) continue;
                const buf = await res.arrayBuffer();
                if (!__isGlbBuffer(buf)) continue;
                if (mv.__glbBlobUrl) URL.revokeObjectURL(mv.__glbBlobUrl);
                const blobUrl = URL.createObjectURL(new Blob([buf], {{ type: "model/gltf-binary" }}));
                mv.__glbBlobUrl = blobUrl;
                mv.src = blobUrl;
                return true;
              }} catch (e) {{ /* next */ }}
            }}
            return false;
          }}
          async function __resolveStaticUrl(file) {{
            const candidates = __staticUrlCandidates(file);
            for (const url of candidates) {{
              try {{
                const head = await fetch(url, {{ method: "HEAD" }});
                if (head.ok) {{
                  const ct = (head.headers.get("content-type") || "").toLowerCase();
                  if (!ct.includes("text/html")) return url;
                }}
              }} catch (e) {{ /* try GET */ }}
              try {{
                const probe = await fetch(url, {{ method: "GET", headers: {{ Range: "bytes=0-31" }} }});
                if (!probe.ok) continue;
                const ct = (probe.headers.get("content-type") || "").toLowerCase();
                if (ct.includes("text/html")) continue;
                const buf = await probe.arrayBuffer();
                if (buf.byteLength >= 4) return url;
              }} catch (e) {{ /* next */ }}
            }}
            return null;
          }}
"""


def render_revenue_globe(rev_rows: list[dict], height: int = 400) -> None:
    """Globo 3D de receita por mercado — insp. visitors.now realtime globe."""
    points = []
    for row in rev_rows:
        market = row["Mercado"]
        geo = MARKET_GEO.get(market)
        if not geo:
            continue
        points.append(
            {
                "market": market,
                "revenue": int(row["Receita"]),
                "lat": geo["lat"],
                "lon": geo["lon"],
                "spread": MARKET_SPREAD.get(market, 7.0),
                "expansion": market in MARKETS_EXPANSION,
            }
        )
    points_json = json.dumps(points, ensure_ascii=False)
    n_markets = len(points)

    components.html(
        f"""
        <style>
          html, body {{
            margin: 0;
            padding: 0;
            width: 100%;
            height: {height}px;
            overflow: hidden;
            background: transparent;
          }}
          .vn-globe-wrap {{
            width: 100%;
            height: {height}px;
            border-radius: 14px;
            overflow: hidden;
            border: 1px solid #3d4450;
            background: radial-gradient(ellipse 130% 90% at 50% 115%, #0a1220 0%, #060810 42%, #020308 100%);
            position: relative;
            font-family: Inter, system-ui, sans-serif;
            box-sizing: border-box;
          }}
          .vn-globe-wrap::before {{
            content: "";
            position: absolute;
            inset: 0;
            z-index: 1;
            pointer-events: none;
            background: linear-gradient(
              180deg,
              transparent 62%,
              rgba(14, 17, 23, 0.18) 88%,
              rgba(14, 17, 23, 0.42) 100%
            );
          }}
          .vn-globe-wrap::after {{
            content: "";
            position: absolute;
            left: 12%;
            right: 12%;
            bottom: 0;
            height: 1px;
            z-index: 2;
            pointer-events: none;
            background: linear-gradient(
              90deg,
              transparent,
              rgba(126, 196, 255, 0.28) 25%,
              rgba(126, 196, 255, 0.5) 50%,
              rgba(126, 196, 255, 0.28) 75%,
              transparent
            );
            box-shadow: 0 0 10px rgba(126, 196, 255, 0.2);
          }}
          .vn-globe-wrap canvas {{
            display: block;
            width: 100% !important;
            height: 100% !important;
          }}
          .vn-globe-badge {{
            position: absolute;
            top: 12px;
            left: 12px;
            z-index: 2;
            padding: 6px 11px;
            border-radius: 999px;
            font-size: 11px;
            font-weight: 600;
            color: #73bf69;
            background: rgba(14, 17, 23, 0.82);
            border: 1px solid rgba(115, 191, 105, 0.35);
          }}
          .vn-globe-badge span {{
            color: #e2e8f0;
            font-weight: 800;
            font-size: 13px;
            margin-right: 4px;
          }}
          .vn-globe-tip {{
            position: absolute;
            z-index: 3;
            pointer-events: none;
            padding: 7px 10px;
            border-radius: 8px;
            font-size: 11px;
            line-height: 1.35;
            color: #e2e8f0;
            background: rgba(14, 17, 23, 0.92);
            border: 1px solid rgba(115, 191, 105, 0.28);
            opacity: 0;
            transform: translate(-50%, -120%);
            transition: opacity 0.15s ease;
            white-space: nowrap;
          }}
          .vn-globe-tip.visible {{ opacity: 1; }}
          .vn-globe-hint {{
            position: absolute;
            bottom: 10px;
            right: 12px;
            z-index: 2;
            font-size: 10px;
            color: #718096;
          }}
          .vn-globe-fallback {{
            position: absolute;
            inset: 0;
            display: flex;
            align-items: center;
            justify-content: center;
            color: #718096;
            font-size: 12px;
            padding: 16px;
            text-align: center;
          }}
        </style>
        <div class="vn-globe-wrap" id="vn-globe-root">
          <div class="vn-globe-badge"><span>{n_markets}</span> mercados ativos</div>
          <div class="vn-globe-tip" id="vn-globe-tip"></div>
          <div class="vn-globe-hint">Arrastar para rodar</div>
          <div class="vn-globe-fallback" id="vn-globe-fallback">A carregar globo…</div>
        </div>
        <script src="https://cdn.jsdelivr.net/npm/three@0.128.0/build/three.min.js"></script>
        <script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
        <script>
        (function () {{
          const POINTS = {points_json};
          const HEIGHT = {height};
          const wrap = document.getElementById("vn-globe-root");
          const tip = document.getElementById("vn-globe-tip");
          const fallback = document.getElementById("vn-globe-fallback");

          function showError(msg) {{
            if (fallback) {{
              fallback.textContent = msg;
              fallback.style.display = "flex";
            }}
          }}

          if (!wrap) return;
          if (typeof THREE === "undefined") {{
            showError("Three.js não carregou. Verifica a ligação à internet.");
            return;
          }}

          function latLonToVec3(lat, lon, radius) {{
            const phi = (90 - lat) * Math.PI / 180;
            const theta = (lon + 180) * Math.PI / 180;
            return new THREE.Vector3(
              -radius * Math.sin(phi) * Math.cos(theta),
              radius * Math.cos(phi),
              radius * Math.sin(phi) * Math.sin(theta)
            );
          }}

          function orientOnGlobe(obj, pos) {{
            obj.position.copy(pos);
            obj.lookAt(pos.x * 2, pos.y * 2, pos.z * 2);
          }}

          function nightLightRgb(t) {{
            var k = 0.62 + t * 0.38;
            return [
              Math.round(255 * k),
              Math.round(218 * k),
              Math.round(132 * k),
            ];
          }}

          function paintRegion(ctx, lon, lat, spreadDeg, rgb, intensity, seed) {{
            var W = ctx.canvas.width;
            var H = ctx.canvas.height;
            var x = ((lon + 180) / 360) * W;
            var y = ((90 - lat) / 180) * H;
            var radiusPx = (spreadDeg / 360) * W * 0.68;
            var r = rgb[0], g = rgb[1], b = rgb[2];

            var grad = ctx.createRadialGradient(x, y, 0, x, y, radiusPx);
            grad.addColorStop(0, "rgba(" + r + "," + g + "," + b + "," + (intensity * 0.55) + ")");
            grad.addColorStop(0.3, "rgba(" + r + "," + g + "," + b + "," + (intensity * 0.28) + ")");
            grad.addColorStop(0.62, "rgba(" + r + "," + g + "," + b + "," + (intensity * 0.08) + ")");
            grad.addColorStop(1, "rgba(" + r + "," + g + "," + b + ",0)");
            ctx.fillStyle = grad;
            ctx.beginPath();
            ctx.arc(x, y, radiusPx, 0, Math.PI * 2);
            ctx.fill();

            var n = 22 + Math.floor(intensity * 48);
            for (var i = 0; i < n; i++) {{
              var a = ((seed * 17.13 + i * 41.7) % 628) / 100;
              var d = (((seed * 31.7 + i * 19.3) % 100) / 100) * radiusPx * 0.92;
              var sx = x + Math.cos(a) * d;
              var sy = y + Math.sin(a) * d * 0.52;
              var dotR = 0.35 + (i % 4) * 0.22 + intensity * 0.75;
              var dotA = 0.18 + intensity * 0.38 + (i % 5) * 0.04;
              ctx.beginPath();
              ctx.arc(sx, sy, dotR, 0, Math.PI * 2);
              ctx.fillStyle = "rgba(" + r + "," + g + "," + b + "," + dotA + ")";
              ctx.fill();
            }}

            var clusters = 4 + Math.floor(intensity * 7);
            for (var j = 0; j < clusters; j++) {{
              var ca = ((seed * 9.7 + j * 73.1) % 628) / 100;
              var cd = (((seed * 21.3 + j * 11.9) % 100) / 100) * radiusPx * 0.62;
              var cx = x + Math.cos(ca) * cd;
              var cy = y + Math.sin(ca) * cd * 0.52;
              var cr = 2.5 + intensity * 5.5;
              var cgrad = ctx.createRadialGradient(cx, cy, 0, cx, cy, cr);
              cgrad.addColorStop(0, "rgba(255,240,190," + (0.22 + intensity * 0.28) + ")");
              cgrad.addColorStop(0.45, "rgba(255,210,130," + (0.08 + intensity * 0.12) + ")");
              cgrad.addColorStop(1, "rgba(255,190,100,0)");
              ctx.fillStyle = cgrad;
              ctx.beginPath();
              ctx.arc(cx, cy, cr, 0, Math.PI * 2);
              ctx.fill();
            }}
          }}

          function buildRevenueEmissiveMap(points, minRev, maxRev, nightImage) {{
            var W = 2048, H = 1024;
            var canvas = document.createElement("canvas");
            canvas.width = W;
            canvas.height = H;
            var ctx = canvas.getContext("2d");
            ctx.fillStyle = "#141e30";
            ctx.fillRect(0, 0, W, H);
            if (nightImage) {{
              ctx.globalAlpha = 0.52;
              ctx.globalCompositeOperation = "screen";
              ctx.drawImage(nightImage, 0, 0, W, H);
              ctx.globalAlpha = 1;
            }}
            ctx.globalCompositeOperation = "lighter";

            points.forEach(function (p, idx) {{
              var t = maxRev === minRev ? 1 : (p.revenue - minRev) / (maxRev - minRev);
              var rgb = nightLightRgb(t);
              var spread = (p.spread || 7) * (0.68 + Math.pow(t, 0.9) * 0.48);
              var intensity = 0.58 + t * 0.62;
              paintRegion(ctx, p.lon, p.lat, spread, rgb, intensity, idx * 13 + p.lat);
            }});

            ctx.globalCompositeOperation = "source-over";
            var tex = new THREE.CanvasTexture(canvas);
            tex.anisotropy = 8;
            tex.needsUpdate = true;
            return tex;
          }}

          function addStarfield() {{
            var verts = [];
            for (var i = 0; i < 900; i++) {{
              var r = 36 + (i * 17.31 % 18);
              var theta = (i * 47.13) % (Math.PI * 2);
              var phi = Math.acos(2 * ((i * 23.71) % 1000) / 1000 - 1);
              verts.push(
                r * Math.sin(phi) * Math.cos(theta),
                r * Math.sin(phi) * Math.sin(theta),
                r * Math.cos(phi)
              );
            }}
            var geo = new THREE.BufferGeometry();
            geo.setAttribute("position", new THREE.BufferAttribute(new Float32Array(verts), 3));
            scene.add(new THREE.Points(geo, new THREE.PointsMaterial({{
              color: 0xddeeff,
              size: 0.06,
              transparent: true,
              opacity: 0.55,
              depthWrite: false,
            }})));
          }}

          const width = wrap.clientWidth || wrap.offsetWidth || 480;
          const scene = new THREE.Scene();
          const camera = new THREE.PerspectiveCamera(36, width / HEIGHT, 0.1, 100);
          camera.position.set(0, 0.32, 2.55);

          const renderer = new THREE.WebGLRenderer({{ antialias: true, alpha: true }});
          renderer.setSize(width, HEIGHT);
          renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
          wrap.appendChild(renderer.domElement);
          if (fallback) fallback.style.display = "none";

          const controls = new THREE.OrbitControls(camera, renderer.domElement);
          controls.enablePan = false;
          controls.enableZoom = false;
          controls.target.set(0, -0.06, 0);
          controls.autoRotate = true;
          controls.autoRotateSpeed = 0.38;
          controls.enableDamping = true;
          controls.dampingFactor = 0.06;

          var isInteracting = false;
          controls.addEventListener("start", function () {{
            isInteracting = true;
            controls.autoRotate = false;
          }});
          controls.addEventListener("end", function () {{
            isInteracting = false;
          }});

          const globeGroup = new THREE.Group();
          globeGroup.position.set(0, -0.48, 0);
          scene.add(globeGroup);
          addStarfield();

          const maxRev = Math.max.apply(null, POINTS.map(function (p) {{ return p.revenue; }}).concat([1]));
          const minRev = Math.min.apply(null, POINTS.map(function (p) {{ return p.revenue; }}).concat([0]));

          const EARTH_NIGHT = "https://unpkg.com/three-globe/example/img/earth-night.jpg";
          const EARTH_DAY = "https://unpkg.com/three-globe/example/img/earth-day.jpg";
          const EARTH_TOPO = "https://unpkg.com/three-globe/example/img/earth-topology.png";

          const earthMat = new THREE.MeshPhongMaterial({{
            color: 0x567896,
            emissive: 0xffe4a8,
            emissiveMap: buildRevenueEmissiveMap(POINTS, minRev, maxRev),
            emissiveIntensity: 1.32,
            shininess: 8,
            specular: 0x1a2838,
          }});
          const earthMesh = new THREE.Mesh(new THREE.SphereGeometry(1, 80, 80), earthMat);
          globeGroup.add(earthMesh);

          const atmosMat = new THREE.MeshPhongMaterial({{
            color: 0x6a9ec8,
            transparent: true,
            opacity: 0.12,
            side: THREE.FrontSide,
            depthWrite: false,
          }});
          globeGroup.add(new THREE.Mesh(new THREE.SphereGeometry(1.014, 72, 72), atmosMat));

          const texLoader = new THREE.TextureLoader();
          function applyEarthMap(tex) {{
            tex.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
            earthMat.map = tex;
            earthMat.color.setHex(0x567896);
            earthMat.needsUpdate = true;
          }}
          texLoader.load(EARTH_DAY, function (tex) {{ applyEarthMap(tex); }});
          texLoader.load(
            EARTH_NIGHT,
            function (tex) {{
              earthMat.emissiveMap = buildRevenueEmissiveMap(POINTS, minRev, maxRev, tex.image);
              earthMat.needsUpdate = true;
            }},
            undefined,
            function () {{
              earthMat.emissiveMap = buildRevenueEmissiveMap(POINTS, minRev, maxRev);
              earthMat.needsUpdate = true;
            }}
          );
          texLoader.load(EARTH_TOPO, function (topo) {{
            earthMat.bumpMap = topo;
            earthMat.bumpScale = 0.038;
            earthMat.needsUpdate = true;
          }});

          scene.add(new THREE.AmbientLight(0x6688aa, 0.68));
          const moonLight = new THREE.DirectionalLight(0xb8c8e0, 0.48);
          moonLight.position.set(-4, 2, 3);
          scene.add(moonLight);
          const fillLight = new THREE.DirectionalLight(0x778899, 0.26);
          fillLight.position.set(3, 1, 2);
          scene.add(fillLight);
          const rimLight = new THREE.DirectionalLight(0x8899aa, 0.16);
          rimLight.position.set(2, -1, -4);
          scene.add(rimLight);

          const markers = [];
          const markerGroup = new THREE.Group();
          globeGroup.add(markerGroup);

          POINTS.forEach(function (p) {{
            const t = maxRev === minRev ? 1 : (p.revenue - minRev) / (maxRev - minRev);
            const pos = latLonToVec3(p.lat, p.lon, 1.012);
            const hitBase = 0.038 + Math.pow(t, 0.82) * 0.12;

            const anchor = new THREE.Object3D();
            orientOnGlobe(anchor, pos);
            markerGroup.add(anchor);

            markers.push({{ anchor: anchor, data: p, base: hitBase }});
          }});

          const pickWorld = new THREE.Vector3();

          function pickMarkerByScreen(ev) {{
            var rect = renderer.domElement.getBoundingClientRect();
            var mx = ev.clientX - rect.left;
            var my = ev.clientY - rect.top;
            var best = null;
            var bestDist = Infinity;

            markers.forEach(function (m) {{
              m.anchor.getWorldPosition(pickWorld);
              pickWorld.project(camera);
              var sx = (pickWorld.x * 0.5 + 0.5) * rect.width;
              var sy = (-pickWorld.y * 0.5 + 0.5) * rect.height;
              var dist = Math.hypot(mx - sx, my - sy);
              var hitRadius = 28 + m.base * 140;
              if (dist <= hitRadius && dist < bestDist) {{
                bestDist = dist;
                best = m;
              }}
            }});
            return best;
          }}

          renderer.domElement.addEventListener("mousemove", function (ev) {{
            const hit = pickMarkerByScreen(ev);
            if (hit && tip) {{
              const rect = renderer.domElement.getBoundingClientRect();
              controls.autoRotate = false;
              tip.classList.add("visible");
              tip.style.left = (ev.clientX - rect.left) + "px";
              tip.style.top = (ev.clientY - rect.top) + "px";
              tip.innerHTML = "<strong>" + hit.data.market + "</strong><br>€" + hit.data.revenue.toLocaleString("pt-PT");
            }} else if (tip) {{
              tip.classList.remove("visible");
              if (!isInteracting) controls.autoRotate = true;
            }}
          }});

          renderer.domElement.addEventListener("mouseleave", function () {{
            if (tip) tip.classList.remove("visible");
            if (!isInteracting) controls.autoRotate = true;
          }});

          function animate() {{
            requestAnimationFrame(animate);
            controls.update();
            renderer.render(scene, camera);
          }}
          animate();

          window.addEventListener("resize", function () {{
            var w = wrap.clientWidth || width;
            camera.aspect = w / HEIGHT;
            camera.updateProjectionMatrix();
            renderer.setSize(w, HEIGHT);
          }});
        }})();
        </script>
        """,
        height=height + 12,
        scrolling=False,
    )


def render_glb_carousel(
    models: list[dict] | None = None,
    height: int = 340,
    auto_rotate: bool = True,
):
    """Visualizador GLB com setas ‹ › para alternar entre modelos."""
    catalog = ensure_all_static_glbs(models or GLB_MODELS)
    if not catalog:
        st.info("Coloca ficheiros `.glb` na pasta do projecto (ex.: `azuis.glb`, `laranjas.glb`).")
        return

    auto_attr = "auto-rotate" if auto_rotate else ""
    models_json = json.dumps(catalog)

    components.html(
        f"""
        <script type="module" src="https://ajax.googleapis.com/ajax/libs/model-viewer/3.5.0/model-viewer.min.js"></script>
        <style>
          html, body {{ margin: 0; padding: 0; background: transparent; overflow: hidden; }}
          .glb-panel {{
            width: 100%;
            height: {height}px;
            border-radius: 14px;
            overflow: hidden;
            border: 1px solid rgba(183, 148, 244, 0.22);
            background: rgba(26, 31, 46, 0.65);
            backdrop-filter: blur(14px);
            box-shadow: 0 4px 28px rgba(0,0,0,0.25), inset 0 1px 0 rgba(255,255,255,0.05);
            position: relative;
          }}
          .glb-label {{
            position: absolute;
            top: 10px;
            left: 50%;
            transform: translateX(-50%);
            z-index: 4;
            font: 600 10px/1 Inter, system-ui, sans-serif;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            color: #b794f4;
            background: rgba(14,10,22,0.82);
            padding: 6px 14px;
            border-radius: 999px;
            border: 1px solid rgba(183,148,244,0.28);
            white-space: nowrap;
            transition: color 0.3s, border-color 0.3s;
          }}
          .glb-counter {{
            position: absolute;
            bottom: 10px;
            left: 50%;
            transform: translateX(-50%);
            z-index: 4;
            font: 600 10px/1 Inter, system-ui, sans-serif;
            color: #718096;
            background: rgba(14,10,22,0.7);
            padding: 4px 10px;
            border-radius: 999px;
          }}
          .glb-nav {{
            position: absolute;
            top: 50%;
            transform: translateY(-50%);
            z-index: 5;
            width: 36px;
            height: 36px;
            border-radius: 50%;
            border: 1px solid rgba(183,148,244,0.35);
            background: rgba(14,10,22,0.75);
            backdrop-filter: blur(8px);
            color: #e2e8f0;
            font-size: 22px;
            line-height: 1;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: center;
            transition: all 0.25s cubic-bezier(0.22, 1, 0.36, 1);
            user-select: none;
          }}
          .glb-nav:hover {{
            background: rgba(183,148,244,0.2);
            border-color: #b794f4;
            box-shadow: 0 0 16px rgba(183,148,244,0.35);
            transform: translateY(-50%) scale(1.08);
          }}
          .glb-nav:active {{ transform: translateY(-50%) scale(0.95); }}
          .glb-prev {{ left: 10px; }}
          .glb-next {{ right: 10px; }}
          .glb-nav.hidden {{ opacity: 0.25; pointer-events: none; }}
          .glb-loading {{
            position: absolute;
            inset: 0;
            display: flex;
            align-items: center;
            justify-content: center;
            flex-direction: column;
            gap: 8px;
            color: #718096;
            font: 500 13px/1.4 Inter, system-ui, sans-serif;
            z-index: 3;
            background: rgba(14,10,22,0.55);
          }}
          .glb-spinner {{
            width: 28px;
            height: 28px;
            border: 2px solid rgba(183,148,244,0.2);
            border-top-color: #b794f4;
            border-radius: 50%;
            animation: spin 0.8s linear infinite;
          }}
          @keyframes spin {{ to {{ transform: rotate(360deg); }} }}
          model-viewer {{
            width: 100%;
            height: 100%;
            --progress-bar-color: #b794f4;
            --progress-bar-height: 3px;
          }}
        </style>
        <div class="glb-panel">
          <button type="button" class="glb-nav glb-prev" id="glb-prev" title="Modelo anterior">‹</button>
          <button type="button" class="glb-nav glb-next" id="glb-next" title="Próximo modelo">›</button>
          <span class="glb-label" id="glb-label">{catalog[0]["label"]}</span>
          <span class="glb-counter" id="glb-counter">1 / {len(catalog)}</span>
          <div class="glb-loading" id="glb-load">
            <div class="glb-spinner"></div>
            <span id="glb-load-text">A carregar modelo…</span>
          </div>
          <model-viewer
            id="glb-mv"
            camera-controls
            touch-action="pan-y"
            shadow-intensity="0.9"
            exposure="1.05"
            environment-image="neutral"
            {auto_attr}
            rotation-per-second="18deg"
            interaction-prompt="auto"
            style="background-color: transparent;"
          ></model-viewer>
        </div>
        <script>
          (function () {{
            const MODELS = {models_json};
            let idx = 0;
            const mv = document.getElementById("glb-mv");
            const loadEl = document.getElementById("glb-load");
            const loadText = document.getElementById("glb-load-text");
            const labelEl = document.getElementById("glb-label");
            const counterEl = document.getElementById("glb-counter");
            const btnPrev = document.getElementById("glb-prev");
            const btnNext = document.getElementById("glb-next");
"""
        + _js_static_url_helpers()
        + """

            function updateChrome() {{
              const m = MODELS[idx];
              labelEl.textContent = m.label;
              labelEl.style.color = m.accent || "#b794f4";
              labelEl.style.borderColor = (m.accent || "#b794f4") + "55";
              counterEl.textContent = (idx + 1) + " / " + MODELS.length;
              const single = MODELS.length <= 1;
              btnPrev.classList.toggle("hidden", single);
              btnNext.classList.toggle("hidden", single);
            }}

            async function showModel(newIdx) {{
              idx = (newIdx + MODELS.length) % MODELS.length;
              updateChrome();
              loadEl.style.display = "flex";
              loadText.textContent = "A carregar " + MODELS[idx].file + "…";
              const ok = await __loadGlbIntoModelViewer(mv, MODELS[idx].file);
              if (!ok) {{
                loadText.innerHTML = "Erro: <code>static/" + MODELS[idx].file + "</code> não encontrado.";
              }}
            }}

            mv.addEventListener("load", () => {{ loadEl.style.display = "none"; }});
            mv.addEventListener("error", () => {{
              loadEl.style.display = "flex";
              loadText.innerHTML = "Erro ao renderizar <code>" + MODELS[idx].file + "</code>";
            }});

            btnPrev.addEventListener("click", () => showModel(idx - 1));
            btnNext.addEventListener("click", () => showModel(idx + 1));

            document.addEventListener("keydown", (e) => {{
              if (e.key === "ArrowLeft") showModel(idx - 1);
              if (e.key === "ArrowRight") showModel(idx + 1);
            }});

            showModel(0);
          }})();
        </script>
        """,
        height=height + 12,
    )


def _strip_md(text: str, limit: int = 118) -> str:
    cleaned = text.replace("**", "").replace("*", "").replace("#", "").replace("`", "")
    cleaned = " ".join(cleaned.split())
    return cleaned[:limit] + ("…" if len(cleaned) > limit else "")


def _user_notifications() -> list[dict]:
    if "user_notifications" not in st.session_state:
        st.session_state.user_notifications = []
    feed = st.session_state.user_notifications
    legacy = [n for n in feed if str(n.get("id", "")).startswith(("collab-apply-", "collab-route-"))]
    if legacy:
        feed = [n for n in feed if n not in legacy]
        st.session_state.user_notifications = feed
    return feed


def _notif_push_guard(notif_id: str) -> bool:
    """Evita push duplicado no mesmo script run (fragment + rerun)."""
    try:
        run_id = st.runtime.scriptrunner.get_script_run_ctx().script_run_id
    except Exception:
        run_id = "callback"

    if st.session_state.get("_notif_push_run") != run_id:
        st.session_state["_notif_push_run"] = run_id
        st.session_state["_notif_push_ids"] = set()

    pushed = set(st.session_state.get("_notif_push_ids") or ())
    if notif_id in pushed:
        return False
    pushed.add(notif_id)
    st.session_state["_notif_push_ids"] = pushed
    return True


def push_user_notification(
    *,
    notif_id: str,
    kind: str,
    title: str,
    body: str,
    author: str,
    initials: str,
    accent: str,
    nav: int | None = None,
) -> None:
    if not _notif_push_guard(notif_id):
        return
    feed = _user_notifications()
    feed = [n for n in feed if n.get("id") != notif_id]
    feed.insert(
        0,
        {
            "id": notif_id,
            "kind": kind,
            "title": title,
            "body": body,
            "author": author,
            "initials": initials,
            "accent": accent,
            "nav": nav if nav is not None else st.session_state.get("nav_idx", 0),
            "mins": 0,
        },
    )
    st.session_state.user_notifications = feed[:6]


def _collab_intel_summary(intel: dict) -> str:
    assignee = (intel.get("assignee") or {}).get("name", "—")
    team = (intel.get("team") or {}).get("name", "—")
    labels = [lb["name"] for lb in intel.get("labels", []) if lb.get("applied")]
    if not labels:
        labels = [lb["name"] for lb in intel.get("labels", [])]
    label_txt = ", ".join(labels) if labels else "—"
    return f"{assignee} · {team} · {label_txt}"


def build_notification_feed(D: dict, nav_idx: int) -> tuple[list[dict], int]:
    """Feed de notificações — Ops Apex + colegas simulados (insp. nathansmith.design)."""
    nav_mod = NAV_MODULES[nav_idx]
    crit = D["alerts"]
    crit_rows = crit[crit["Severidade"].isin(["Crítico", "Alto"])]
    capa_open = D["capa_status"]["Aberta"] + D["capa_status"]["Em investigação"]
    low_fresh = D["data_freshness"].iloc[0]
    defect_today = float(D["daily_production"]["defeito_pct"].iloc[-1])
    pipe_total = int(D["pipeline"]["Valor"].sum())

    feed: list[dict] = [
        {
            "id": "oa-kpi",
            "kind": "Alerta",
            "title": "Pico anómalo em Produção Diária",
            "body": "Ops Apex · série fora de ±2σ — rever KPIs & Anomalias.",
            "author": "Ops Apex",
            "initials": "OA",
            "accent": "#b794f4",
            "nav": 4,
            "mins": 5,
        },
        {
            "id": "oa-context",
            "kind": "Update",
            "title": f"Contexto activo: {nav_mod['short']}",
            "body": f"Ops Apex · a acompanhar {nav_mod['short']}.",
            "author": "Ops Apex",
            "initials": "OA",
            "accent": nav_mod["accent"],
            "nav": nav_idx,
            "mins": 9,
        },
    ]

    if not crit_rows.empty:
        row = crit_rows.iloc[0]
        feed.append(
            {
                "id": "col-maint",
                "kind": "Alerta",
                "title": f"{row['Equipamento']} — {row['Severidade']}",
                "body": "Inês Costa · Manutenção Preditiva",
                "author": "Inês Costa",
                "initials": "IC",
                "accent": NAV_MODULES[1]["accent"],
                "nav": 1,
                "mins": 17,
            }
        )

    feed.extend(
        [
            {
                "id": "col-qa",
                "kind": "Colega",
                "title": f"{capa_open} CAPAs abertas — revisão QA",
                "body": "Ana Ribeiro · Qualidade & Regulamentar",
                "author": "Ana Ribeiro",
                "initials": "AR",
                "accent": NAV_MODULES[2]["accent"],
                "nav": 2,
                "mins": 28,
            },
            {
                "id": "col-data",
                "kind": "Alerta",
                "title": f"Freshness baixa: {low_fresh['Dataset'].split('.')[-1]}",
                "body": f"Sara Almeida · Saúde dos Dados ({low_fresh['Freshness']:.0f}%)",
                "author": "Sara Almeida",
                "initials": "SA",
                "accent": NAV_MODULES[5]["accent"],
                "nav": 5,
                "mins": 44,
            },
            {
                "id": "col-prod",
                "kind": "Colega",
                "title": f"Defeito {defect_today:.2f}% — dentro do AQL",
                "body": "João Ferreira · Produção",
                "author": "João Ferreira",
                "initials": "JF",
                "accent": NAV_MODULES[0]["accent"],
                "nav": 0,
                "mins": 58,
            },
            {
                "id": "col-com",
                "kind": "Update",
                "title": f"Pipeline comercial €{pipe_total:,}",
                "body": "Miguel Santos · Comercial & Parceiros",
                "author": "Miguel Santos",
                "initials": "MS",
                "accent": NAV_MODULES[3]["accent"],
                "nav": 3,
                "mins": 75,
            },
            {
                "id": "col-voc",
                "kind": "Colega",
                "title": f"NPS global {D['global_nps']} — 2 parceiros em risco",
                "body": "Rita Mendes · Satisfação Parceiros (VoC)",
                "author": "Rita Mendes",
                "initials": "RM",
                "accent": NAV_MODULES[7]["accent"],
                "nav": 7,
                "mins": 92,
            },
        ]
    )

    agent_msgs = st.session_state.get("agent_messages", [])
    has_user_chat = any(m.get("role") == "user" for m in agent_msgs)
    if has_user_chat:
        for msg in reversed(agent_msgs):
            if msg.get("role") == "assistant":
                feed.insert(
                    0,
                    {
                        "id": "oa-live",
                        "kind": "Ops Apex",
                        "title": "Nova resposta do agente",
                        "body": _strip_md(msg["content"]),
                        "author": "Ops Apex",
                        "initials": "OA",
                        "accent": "#d6bcfa",
                        "nav": nav_idx,
                        "mins": 1,
                    },
                )
                break

    user_notifs = st.session_state.get("user_notifications", [])
    if user_notifs:
        feed = user_notifs + feed

    total = len(feed)
    return feed[:9], total


def render_notification_panel(feed: list[dict], total: int) -> None:
    """Painel empilhado top-right — insp. nathansmith.design (Update +N mais)."""
    feed_json = json.dumps(feed, ensure_ascii=False)
    components.html(
        """
        <script>
        (function () {
"""
        + _js_app_window_block()
        + """
          win.__empresaXNotifFeed = """
        + feed_json
        + """;
          win.__empresaXNotifTotal = """
        + str(total)
        + """;

          const NOTIF_VER = 5;

          if (win.__empresaXNotifVersion !== NOTIF_VER) {
            win.__empresaXNotifBooted = false;
            [
              "empresa-x-notif-boot",
              "empresa-x-notif-boot-v2",
              "empresa-x-notif-boot-v3",
              "empresa-x-notif-boot-v4",
              "empresa-x-notif-boot-v5",
            ].forEach(function (id) {
              const el = doc.getElementById(id);
              if (el) el.remove();
            });
            ["empresa-x-notif", "empresa-x-notif-host", "empresa-x-notif-styles"].forEach(function (id) {
              const el = doc.getElementById(id);
              if (el) el.remove();
            });
            win.__empresaXNotifVersion = NOTIF_VER;
            win.__empresaXNotifReady = false;
            win.__empresaXNotifPrevIds = [];
          }

          function getViewportBox() {
            const vv = win.visualViewport;
            if (vv) {
              return { left: vv.offsetLeft, width: vv.width, top: vv.offsetTop };
            }
            const root = doc.documentElement;
            const body = doc.body;
            const width = Math.min(
              root ? root.clientWidth : 0,
              body ? body.clientWidth : 0,
              win.innerWidth || 0
            ) || 320;
            return { left: 0, width: width, top: 0 };
          }

          function applyNotifPosition(wrap) {
            const margin = 12;
            const topPad = 18;
            const box = getViewportBox();
            const w = Math.max(220, Math.min(320, box.width - margin * 2));
            const left = box.left + box.width - w - margin;
            wrap.style.setProperty("position", "fixed", "important");
            wrap.style.setProperty("top", (box.top + topPad) + "px", "important");
            wrap.style.setProperty("left", Math.max(box.left + margin, left) + "px", "important");
            wrap.style.setProperty("right", "auto", "important");
            wrap.style.setProperty("width", w + "px", "important");
            wrap.style.setProperty("max-width", w + "px", "important");
            wrap.style.setProperty("margin", "0", "important");
            wrap.style.setProperty("box-sizing", "border-box", "important");
            wrap.style.setProperty("transform", "none", "important");
            wrap.style.setProperty("-webkit-transform", "none", "important");
          }

          function ensureNotifMount() {
            const body = doc.body;
            if (!body) return null;
            let wrap = doc.getElementById("empresa-x-notif");
            const host = doc.getElementById("empresa-x-notif-host");
            if (host) host.remove();
            if (!wrap) return null;
            if (wrap.parentElement !== body) body.appendChild(wrap);
            return wrap;
          }

          function reflowNotif() {
            const wrap = ensureNotifMount();
            if (!wrap) return;
            applyNotifPosition(wrap);
          }

          win.__empresaXNotifReflow = reflowNotif;
          if (!win.__empresaXNotifResizeBound) {
            win.__empresaXNotifResizeBound = true;
            win.addEventListener("resize", reflowNotif);
            if (win.visualViewport) {
              win.visualViewport.addEventListener("resize", reflowNotif);
              win.visualViewport.addEventListener("scroll", reflowNotif);
            }
          }

          if (!doc.getElementById("empresa-x-notif-boot-v5")) {
            const boot = doc.createElement("script");
            boot.id = "empresa-x-notif-boot-v5";
            boot.textContent = `
(function () {
  if (window.__empresaXNotifBooted) return;
  window.__empresaXNotifBooted = true;

  const ROTATE_MS = 4800;
  const NEW_PAUSE_MS = 3600;
  let feed = window.__empresaXNotifFeed || [];
  let active = 0;
  let expanded = false;
  let timer = null;
  let paused = false;
  let newPauseTimer = null;

  const wrap = document.createElement("div");
  wrap.id = "empresa-x-notif";
  wrap.className = "ex-notif-wrap";
  wrap.innerHTML = [
    '<div class="ex-notif-stack" id="ex-notif-stack"></div>',
    '<div class="ex-notif-list" id="ex-notif-list" hidden></div>',
    '<button type="button" class="ex-notif-less" id="ex-notif-less" hidden>Mostrar menos</button>',
  ].join("");
  document.body.appendChild(wrap);

  const style = document.createElement("style");
  style.id = "empresa-x-notif-styles";
  style.textContent = [
    "#empresa-x-notif.ex-notif-wrap{",
    "position:fixed;box-sizing:border-box;overflow:hidden;",
    "font-family:Inter,system-ui,sans-serif;pointer-events:none;z-index:99990;margin:0;",
    "contain:layout style paint;",
    "}",
    "#empresa-x-notif .ex-notif-stack{",
    "position:relative;height:108px;width:100%;max-width:100%;overflow:hidden;",
    "pointer-events:auto;cursor:pointer;",
    "}",
    "#empresa-x-notif.is-open .ex-notif-stack{display:none;}",
    "#empresa-x-notif .ex-notif-card{",
    "position:absolute;inset:0;border-radius:14px;padding:14px 16px;",
    "box-sizing:border-box;width:100%;max-width:100%;",
    "background:rgba(255,255,255,0.11);",
    "backdrop-filter:blur(18px) saturate(160%);",
    "-webkit-backdrop-filter:blur(18px) saturate(160%);",
    "border:1px solid rgba(255,255,255,0.22);",
    "box-shadow:0 6px 20px rgba(0,0,0,0.28);",
    "transition:transform 0.55s cubic-bezier(0.22,1,0.36,1),opacity 0.45s ease,filter 0.45s ease;",
    "overflow:hidden;",
    "}",
    "#empresa-x-notif .ex-notif-card[data-layer='1']{",
    "transform:translateY(-10px) scale(0.96);opacity:0.72;filter:brightness(0.92);",
    "}",
    "#empresa-x-notif .ex-notif-card[data-layer='2']{",
    "transform:translateY(-20px) scale(0.92);opacity:0.48;filter:brightness(0.85);",
    "}",
    "#empresa-x-notif .ex-notif-card[data-layer='3']{",
    "transform:translateY(-30px) scale(0.88);opacity:0.28;filter:brightness(0.78);",
    "}",
    "#empresa-x-notif .ex-notif-card[data-layer='0']{z-index:4;}",
    "#empresa-x-notif .ex-notif-card.ex-notif-card--incoming[data-layer='0']{",
    "animation:exNotifIn 0.72s cubic-bezier(0.22,1,0.36,1);",
    "}",
    "@keyframes exNotifIn{",
    "0%{transform:translateY(-22px) scale(0.93);opacity:0;}",
    "100%{transform:translateY(0) scale(1);opacity:1;}",
    "}",
    "#empresa-x-notif .ex-notif-top{",
    "display:flex;justify-content:space-between;align-items:center;",
    "gap:8px;margin-bottom:8px;min-width:0;",
    "}",
    "#empresa-x-notif .ex-notif-kind{",
    "font:700 10px/1 Inter,system-ui,sans-serif;letter-spacing:0.14em;",
    "text-transform:uppercase;color:rgba(255,255,255,0.92);flex-shrink:0;",
    "}",
    "#empresa-x-notif .ex-notif-more{",
    "font:500 10px/1 Inter,system-ui,sans-serif;color:rgba(255,255,255,0.55);",
    "flex-shrink:0;white-space:nowrap;",
    "}",
    "#empresa-x-notif .ex-notif-row{display:flex;gap:12px;align-items:flex-start;min-width:0;}",
    "#empresa-x-notif .ex-notif-copy{flex:1;min-width:0;overflow:hidden;}",
    "#empresa-x-notif .ex-notif-avatar{",
    "width:36px;height:36px;border-radius:10px;flex-shrink:0;",
    "display:flex;align-items:center;justify-content:center;",
    "font:700 11px/1 Inter,system-ui,sans-serif;color:#fff;",
    "border:1px solid rgba(255,255,255,0.25);",
    "}",
    "#empresa-x-notif .ex-notif-title{",
    "font:600 13px/1.35 Inter,system-ui,sans-serif;color:#fff;margin:0 0 4px;",
    "overflow-wrap:break-word;word-break:break-word;",
    "}",
    "#empresa-x-notif .ex-notif-body{",
    "font:500 11px/1.4 Inter,system-ui,sans-serif;color:rgba(255,255,255,0.62);margin:0;",
    "overflow-wrap:break-word;word-break:break-word;",
    "}",
    "#empresa-x-notif .ex-notif-list{",
    "pointer-events:auto;max-height:min(70vh,520px);overflow-y:auto;overflow-x:hidden;",
    "width:100%;max-width:100%;box-sizing:border-box;",
    "display:flex;flex-direction:column;gap:8px;padding:4px 0 8px;",
    "}",
    "#empresa-x-notif .ex-notif-item{",
    "width:100%;max-width:100%;box-sizing:border-box;",
    "border-radius:12px;padding:12px 14px;cursor:pointer;text-align:left;",
    "background:rgba(255,255,255,0.09);",
    "backdrop-filter:blur(14px);border:1px solid rgba(255,255,255,0.16);",
    "transition:background 0.25s ease,transform 0.25s ease;",
    "}",
    "#empresa-x-notif .ex-notif-item:hover{",
    "background:rgba(255,255,255,0.14);transform:translateY(-1px);",
    "}",
    "#empresa-x-notif .ex-notif-less{",
    "pointer-events:auto;display:block;margin:6px auto 0;",
    "background:transparent;border:none;color:rgba(255,255,255,0.45);",
    "font:500 11px/1 Inter,system-ui,sans-serif;cursor:pointer;letter-spacing:0.04em;",
    "}",
    "#empresa-x-notif .ex-notif-less:hover{color:rgba(255,255,255,0.75);}",
  ].join("");
  document.head.appendChild(style);

  const stackEl = document.getElementById("ex-notif-stack");
  const listEl = document.getElementById("ex-notif-list");
  const lessEl = document.getElementById("ex-notif-less");

  function esc(s) {
    return String(s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function formatWhen(mins) {
    const m = parseInt(mins, 10);
    if (isNaN(m) || m <= 0) return "agora mesmo";
    if (m === 1) return "há 1 min";
    return "há " + m + " min";
  }

  function getMoreCount() {
    const total = window.__empresaXNotifTotal || feed.length;
    return Math.max(0, total - 1);
  }

  function cardHtml(item, layer, moreCount) {
    const more = moreCount > 0
      ? '+ mais ' + moreCount
      : '';
    return [
      '<article class="ex-notif-card" data-layer="' + layer + '" data-nav="' + item.nav + '">',
      '<div class="ex-notif-top">',
      '<span class="ex-notif-kind">' + esc(item.kind) + '</span>',
      layer === 0 ? '<span class="ex-notif-more">' + more + '</span>' : '',
      '</div>',
      '<div class="ex-notif-row">',
      '<div class="ex-notif-avatar" style="background:' + esc(item.accent) + '88">' + esc(item.initials) + '</div>',
      '<div class="ex-notif-copy"><p class="ex-notif-title">' + esc(item.title) + '</p>',
      '<p class="ex-notif-body">' + esc(item.body) + '</p></div>',
      '</div>',
      '</article>',
    ].join("");
  }

  function itemHtml(item) {
    return [
      '<button type="button" class="ex-notif-item" data-nav="' + item.nav + '">',
      '<div class="ex-notif-top">',
      '<span class="ex-notif-kind">' + esc(item.kind) + '</span>',
      '<span class="ex-notif-more">' + formatWhen(item.mins) + '</span>',
      '</div>',
      '<div class="ex-notif-row">',
      '<div class="ex-notif-avatar" style="background:' + esc(item.accent) + '88">' + esc(item.initials) + '</div>',
      '<div class="ex-notif-copy"><p class="ex-notif-title">' + esc(item.title) + '</p>',
      '<p class="ex-notif-body">' + esc(item.body) + '</p></div>',
      '</div>',
      '</button>',
    ].join("");
  }

  function navTo(idx) {
    const soft = window.__empresaXSoftNav;
    if (soft && soft(idx)) return;
    try {
      const url = new URL(window.location.href);
      url.searchParams.set("nav", String(idx));
      window.location.assign(url.toString());
    } catch (e) { /* ignore */ }
  }

  function renderStack(incoming) {
    if (!feed.length) {
      stackEl.innerHTML = "";
      return;
    }
    const moreCount = getMoreCount();
    const layers = [];
    for (let i = 3; i >= 0; i--) {
      const idx = (active + i) % feed.length;
      const more = i === 0 ? moreCount : 0;
      layers.push(cardHtml(feed[idx], i, more));
    }
    stackEl.innerHTML = layers.join("");
    if (window.__empresaXNotifReflow) window.__empresaXNotifReflow();
    stackEl.querySelectorAll(".ex-notif-card[data-layer='0']").forEach((el) => {
      if (incoming) el.classList.add("ex-notif-card--incoming");
      el.addEventListener("click", (e) => {
        e.stopPropagation();
        if (feed.length <= 1 && getMoreCount() <= 0) {
          navTo(parseInt(el.dataset.nav, 10));
          return;
        }
        expanded = true;
        wrap.classList.add("is-open");
        listEl.hidden = false;
        lessEl.hidden = false;
        stopRotate();
      });
    });
    if (incoming) {
      window.setTimeout(function () {
        stackEl.querySelectorAll(".ex-notif-card--incoming").forEach(function (el) {
          el.classList.remove("ex-notif-card--incoming");
        });
      }, 800);
    }
  }

  function renderList() {
    listEl.innerHTML = feed.map(itemHtml).join("");
    listEl.querySelectorAll(".ex-notif-item").forEach((btn) => {
      btn.addEventListener("click", () => {
        navTo(parseInt(btn.dataset.nav, 10));
      });
    });
  }

  function collapse() {
    expanded = false;
    wrap.classList.remove("is-open");
    listEl.hidden = true;
    lessEl.hidden = true;
    startRotate();
  }

  function tick() {
    if (!feed.length || expanded || paused) return;
    active = (active + 1) % feed.length;
    renderStack(false);
  }

  function startRotate() {
    stopRotate();
    if (feed.length > 1 || getMoreCount() > 0) {
      timer = setInterval(tick, ROTATE_MS);
    }
  }

  function stopRotate() {
    if (timer) clearInterval(timer);
    timer = null;
  }

  function pauseForNew() {
    stopRotate();
    if (newPauseTimer) clearTimeout(newPauseTimer);
    newPauseTimer = window.setTimeout(function () {
      if (!expanded && !paused) startRotate();
    }, NEW_PAUSE_MS);
  }

  stackEl.addEventListener("mouseenter", () => { paused = true; });
  stackEl.addEventListener("mouseleave", () => { paused = false; });
  lessEl.addEventListener("click", collapse);

  window.__empresaXNotifPrevIds = window.__empresaXNotifPrevIds || [];
  window.__empresaXNotifReady = window.__empresaXNotifReady || false;

  window.__empresaXNotifUpdate = function (nextFeed) {
    nextFeed = nextFeed || [];
    const prevIds = new Set(window.__empresaXNotifPrevIds || []);
    const wasReady = window.__empresaXNotifReady === true;
    const hasNew = wasReady && nextFeed.some(function (x) { return !prevIds.has(x.id); });
    window.__empresaXNotifPrevIds = nextFeed.map(function (x) { return x.id; });
    window.__empresaXNotifReady = true;

    feed = nextFeed;
    if (active >= feed.length) active = 0;
    if (hasNew) active = 0;

    renderStack(hasNew);
    renderList();

    if (hasNew && !expanded) pauseForNew();
    else if (!expanded && (feed.length > 1 || getMoreCount() > 0)) startRotate();

    if (window.__empresaXNotifReflow) window.__empresaXNotifReflow();
  };

  window.__empresaXNotifPrevIds = (window.__empresaXNotifFeed || []).map(function (x) { return x.id; });
  window.__empresaXNotifReady = false;
  window.__empresaXNotifUpdate(window.__empresaXNotifFeed || []);
  if (window.__empresaXNotifReflow) window.__empresaXNotifReflow();
})();
            `;
            doc.head.appendChild(boot);
          } else if (win.__empresaXNotifUpdate) {
            win.__empresaXNotifUpdate(win.__empresaXNotifFeed);
          }
          reflowNotif();
          win.requestAnimationFrame(reflowNotif);
          win.setTimeout(reflowNotif, 120);
        })();
        </script>
        """,
        height=0,
        scrolling=False,
    )


def _build_agent_insights(D: dict, nav_idx: int) -> list[dict]:
    """Insights IA simulados — derivados dos dados do dashboard."""
    mod = NAV_MODULES[nav_idx]
    df_prod = D["daily_production"]
    last_prod = int(df_prod["producao"].iloc[-1])
    defect_today = float(df_prod["defeito_pct"].iloc[-1])
    defect_week_ago = float(df_prod["defeito_pct"].iloc[-7])
    eq = D["equipment"]
    worst_eq = eq.loc[eq["health"].idxmin()]
    crit_alerts = D["alerts"][D["alerts"]["Severidade"].isin(["Crítico", "Alto"])]
    capa_open = D["capa_status"]["Aberta"] + D["capa_status"]["Em investigação"]
    low_fresh = D["data_freshness"].iloc[0]
    at_risk = D["partner_voc"][D["partner_voc"]["Em risco"] == True]  # noqa: E712
    pipe_total = int(D["pipeline"]["Valor"].sum())

    insights: list[dict] = []

    if len(crit_alerts) > 0:
        row = crit_alerts.iloc[0]
        insights.append(
            {
                "type": "alert",
                "title": f"{row['Equipamento']} — janela de falha",
                "body": f"Severidade {row['Severidade']}. Falha prevista {row['Falha Prevista']}.",
            }
        )

    if defect_today > defect_week_ago + 0.12:
        insights.append(
            {
                "type": "trend",
                "title": "Defeito em subida vs há 7 dias",
                "body": f"{defect_today:.2f}% hoje (+{(defect_today - defect_week_ago):.2f} pp). Rever Linha C em produção.",
            }
        )
    elif last_prod >= 52000:
        insights.append(
            {
                "type": "opportunity",
                "title": "Produção acima da meta",
                "body": f"{last_prod:,} un/dia — margem para absorver manutenção planeado.",
            }
        )

    if low_fresh["Freshness"] < 65:
        insights.append(
            {
                "type": "alert",
                "title": f"Freshness crítica: {low_fresh['Dataset'].split('.')[-1]}",
                "body": f"{low_fresh['Freshness']:.0f}% — escalar Data Ops antes do daily brief.",
            }
        )

    if len(at_risk) >= 2:
        names = ", ".join(at_risk["Parceiro"].head(2).tolist())
        insights.append(
            {
                "type": "trend",
                "title": f"{len(at_risk)} parceiros em risco de churn",
                "body": f"Inclui {names}. NPS global {D['global_nps']}.",
            }
        )

    if capa_open >= 15 and nav_idx in (2, 5):
        insights.append(
            {
                "type": "alert",
                "title": f"{capa_open} CAPAs activas",
                "body": "Fila de CAPAs acima da média trimestral — priorizar owners.",
            }
        )

    if not insights:
        insights.append(
            {
                "type": "opportunity",
                "title": f"Operação estável em {mod['short']}",
                "body": f"Pipeline €{pipe_total:,} · uptime {D['uptime_pct']:.1f}%. Sem anomalias críticas.",
            }
        )

    return insights[:3]


def render_agent_insights(insights: list[dict]) -> None:
    tag_labels = {"alert": "Alerta", "trend": "Tendência", "opportunity": "Oportunidade"}
    parts = [
        '<div class="agent-insights">',
        '<div class="agent-insights__head">',
        '<span class="agent-insights__spark" aria-hidden="true"></span>',
        "Insights IA",
        "</div>",
    ]
    for item in insights:
        tag = item["type"]
        parts.append('<div class="agent-insight">')
        parts.append(f'<span class="agent-insight__tag {tag}">{tag_labels.get(tag, tag)}</span>')
        parts.append(f'<p class="agent-insight__title">{html.escape(item["title"])}</p>')
        parts.append(f'<p class="agent-insight__body">{html.escape(item["body"])}</p>')
        parts.append("</div>")
    parts.append("</div>")
    st.markdown("".join(parts), unsafe_allow_html=True)


def _generate_daily_brief(D: dict, nav_idx: int) -> str:
    """Briefing diário simulado — snapshot operacional."""
    mod = NAV_MODULES[nav_idx]
    df_prod = D["daily_production"]
    last_prod = int(df_prod["producao"].iloc[-1])
    defect_today = float(df_prod["defeito_pct"].iloc[-1])
    eq = D["equipment"]
    worst_eq = eq.loc[eq["health"].idxmin()]
    crit_alerts = D["alerts"][D["alerts"]["Severidade"].isin(["Crítico", "Alto"])]
    capa_open = D["capa_status"]["Aberta"] + D["capa_status"]["Em investigação"]
    low_fresh = D["data_freshness"].iloc[0]
    at_risk = int(D["partner_voc"]["Em risco"].sum())
    pipe_total = int(D["pipeline"]["Valor"].sum())
    alert_n = len(crit_alerts)

    priorities = []
    if alert_n:
        priorities.append(f"Manutenção: {crit_alerts.iloc[0]['Equipamento']} ({crit_alerts.iloc[0]['Severidade']})")
    if low_fresh["Freshness"] < 70:
        priorities.append(f"Dados: freshness {low_fresh['Dataset']} ({low_fresh['Freshness']:.0f}%)")
    if at_risk:
        priorities.append(f"Comercial: {at_risk} parceiro(s) em risco")
    if not priorities:
        priorities.append("Manter ritmo — sem escalamentos críticos")

    return (
        f"## Daily Brief · {DATE_END.strftime('%d %b %Y')}\n\n"
        f"**Contexto:** {mod['title']}\n\n"
        f"### Resumo do dia\n"
        f"- Produção: **{last_prod:,}** un · defeito **{defect_today:.2f}%** · uptime **{D['uptime_pct']:.1f}%**\n"
        f"- Alertas críticos/altos: **{alert_n}** · CAPAs activas: **{capa_open}**\n"
        f"- Pipeline: **€{pipe_total:,}** · NPS: **{D['global_nps']}**\n"
        f"- Pior equipamento: **{worst_eq['equipamento']}** (health {worst_eq['health']:.0f})\n\n"
        f"### Prioridades\n"
        + "\n".join(f"- {p}" for p in priorities)
        + "\n\n_Insights gerados por Ops Apex a partir dos dados do dashboard._"
    )


def _generate_weekly_recap(D: dict, nav_idx: int) -> str:
    """Recap semanal simulado — tendências dos últimos 7 dias."""
    mod = NAV_MODULES[nav_idx]
    df_prod = D["daily_production"]
    week_prod = df_prod["producao"].iloc[-7:]
    week_defect = df_prod["defeito_pct"].iloc[-7:]
    prod_delta = int(week_prod.iloc[-1] - week_prod.iloc[0])
    defect_delta = float(week_defect.iloc[-1] - week_defect.iloc[0])
    avg_prod = int(week_prod.mean())
    crit_alerts = D["alerts"][D["alerts"]["Severidade"].isin(["Crítico", "Alto"])]
    sla = float(D["sla_trend"]["SLA (%)"].iloc[-1])
    anomalies = int(D["anomaly_scatter"].shape[0])

    wins = []
    risks = []
    if prod_delta > 0:
        wins.append(f"Produção média **{avg_prod:,}** un/dia (+{prod_delta:,} vs início da semana)")
    if defect_delta < 0:
        wins.append(f"Defeito em queda ({defect_delta:+.2f} pp na semana)")
    if D["global_nps"] >= 45:
        wins.append(f"NPS global sólido (**{D['global_nps']}**)")
    if not wins:
        wins.append("SLA e uptime dentro do esperado")

    if len(crit_alerts):
        risks.append(f"**{len(crit_alerts)}** alertas de manutenção por resolver")
    if defect_delta > 0.1:
        risks.append(f"Defeito subiu **{defect_delta:+.2f} pp** — rever inspeção")
    expiring = len(D["certifications"][D["certifications"]["Estado"] == "<3 meses"])
    if expiring:
        risks.append(f"**{expiring}** certificações a expirar (<3 meses)")
    if not risks:
        risks.append("Nenhum risco emergente destacado")

    return (
        f"## Weekly Recap · semana de {DATE_END.strftime('%d %b %Y')}\n\n"
        f"**Módulo activo:** {mod['title']}\n\n"
        f"### Destaques\n"
        + "\n".join(f"- {w}" for w in wins)
        + "\n\n### A monitorizar\n"
        + "\n".join(f"- {r}" for r in risks)
        + f"\n\n### Números-chave\n"
        f"- SLA processos: **{sla:.1f}%** · Anomalias registadas: **{anomalies}**\n"
        f"- Pipeline comercial: **€{int(D['pipeline']['Valor'].sum()):,}**\n\n"
        f"_Recap semanal simulado — Ops Apex._"
    )


def _agent_welcome(_nav_idx: int) -> str:
    return (
        "Olá! Sou o **Ops Apex**, agente simulado da Empresa X.\n\n"
        "Acompanho de perto as mais diversas métricas operacionais."
        " Pergunte o que quiser."
    )


def _process_agent_query(query: str, nav_idx: int, D: dict) -> str:
    q = query.lower().strip()
    mod = NAV_MODULES[nav_idx]
    ctx = mod["title"]

    df_prod = D["daily_production"]
    last_prod = int(df_prod["producao"].iloc[-1])
    defect_today = float(df_prod["defeito_pct"].iloc[-1])
    eq = D["equipment"]
    worst_eq = eq.loc[eq["health"].idxmin()]
    crit_alerts = D["alerts"][D["alerts"]["Severidade"].isin(["Crítico", "Alto"])]
    capa_open = D["capa_status"]["Aberta"] + D["capa_status"]["Em investigação"]
    pipe_total = int(D["pipeline"]["Valor"].sum())
    low_fresh = D["data_freshness"].nsmallest(2, "Freshness")
    at_risk = D["partner_voc"][D["partner_voc"]["Em risco"] == True]  # noqa: E712

    if not q or q in {"ajuda", "help", "?"}:
        return (
            f"**Contexto:** {ctx}\n\n"
            "Posso ajudar com:\n"
            "- Produção, AQL, lotes e uptime\n"
            "- Manutenção preditiva e alertas\n"
            "- CAPAs, certificações e queixas\n"
            "- Pipeline comercial e parceiros\n"
            "- Anomalias, saúde dos dados, BPM e VoC\n"
            "- **Daily Brief** e **Weekly Recap**\n\n"
            "Experimente: _\"Daily Brief\"_, _\"Weekly Recap\"_, _\"Resumo do módulo\"_ ou _\"KPIs principais\"_."
        )

    if any(w in q for w in ("daily brief", "briefing diário", "briefing diario", "brief diário", "brief diario", "resumo do dia")):
        return _generate_daily_brief(D, nav_idx)

    if any(w in q for w in ("weekly recap", "recap semanal", "resumo semanal", "resumo da semana")):
        return _generate_weekly_recap(D, nav_idx)

    if any(w in q for w in ("insight", "insights", "destaque", "destaques")):
        items = _build_agent_insights(D, nav_idx)
        lines = "\n".join(f"- **{i['title']}** — {i['body']}" for i in items)
        return f"**Insights IA ({ctx}):**\n\n{lines}\n\n_Abrir Ops Apex na barra inferior._"

    if any(w in q for w in ("módulo", "modulo", "resumo", "contexto", "onde estou")):
        summaries = [
            f"**{NAV_MODULES[0]['title']}** — produção {last_prod:,} un/dia, defeito {defect_today:.2f}%, uptime {D['uptime_pct']:.1f}%.",
            f"**{NAV_MODULES[1]['title']}** — {len(crit_alerts)} alertas críticos/altos; pior equipamento: {worst_eq['equipamento']} (health {worst_eq['health']:.0f}).",
            f"**{NAV_MODULES[2]['title']}** — {capa_open} CAPAs abertas/em investigação; AQL índice {D['aql_score']:.2f}.",
            f"**{NAV_MODULES[3]['title']}** — pipeline €{pipe_total:,}; top parceiro: {D['partners'].iloc[0]['Parceiro']}.",
            f"**{NAV_MODULES[4]['title']}** — {int(D['anomaly_scatter'].shape[0])} eventos registados; pico em Produção.",
            f"**{NAV_MODULES[5]['title']}** — freshness mínima {low_fresh.iloc[0]['Freshness']:.0f}% ({low_fresh.iloc[0]['Dataset']}).",
            f"**{NAV_MODULES[6]['title']}** — SLA médio {D['sla_trend']['SLA (%)'].iloc[-1]:.1f}%; Change Control ~17,8 dias.",
            f"**{NAV_MODULES[7]['title']}** — NPS global {D['global_nps']}; {len(at_risk)} parceiros em risco.",
        ]
        return f"**Resumo — {ctx}**\n\n{summaries[nav_idx]}\n\nOutros módulos disponíveis no hub central."

    if any(w in q for w in ("kpi", "kpis", "métrica", "metrica", "indicador")):
        return (
            f"**KPIs relevantes ({ctx}):**\n\n"
            f"- Produção diária: **{last_prod:,}** un (meta 50 000)\n"
            f"- Taxa de defeito: **{defect_today:.2f}%**\n"
            f"- AQL índice: **{D['aql_score']:.2f}**\n"
            f"- Uptime: **{D['uptime_pct']:.1f}%**\n"
            f"- NPS global: **{D['global_nps']}**\n"
            f"- Pipeline comercial: **€{pipe_total:,}**"
        )

    if any(w in q for w in ("produção", "producao", "mes", "lote", "aql", "defeito", "uptime", "linha")):
        pending = int(D["batch_status"]["Pendente"].iloc[-1])
        rejected = int(D["batch_status"]["Rejeitado"].iloc[-1])
        last_lot = D["batches"].iloc[0]
        return (
            f"**Produção — dados actuais:**\n\n"
            f"- Último dia: **{last_prod:,}** unidades ({last_prod - 50000:+,} vs meta)\n"
            f"- Defeito: **{defect_today:.2f}%** · Uptime **{D['uptime_pct']:.1f}%**\n"
            f"- Lotes do mês: {pending} pendentes, {rejected} rejeitados\n"
            f"- Lote recente `{last_lot['Lote']}`: AQL **{last_lot['AQL']:.3f}**, estado **{last_lot['Estado']}**"
        )

    if any(w in q for w in ("manuten", "equipamento", "falha", "preditiv", "rolamento", "sensor")):
        alert_lines = "\n".join(
            f"- **{r['Equipamento']}** ({r['Severidade']}) — falha prevista {r['Falha Prevista']}"
            for _, r in crit_alerts.head(3).iterrows()
        ) or "- Sem alertas críticos/altos registados."
        return (
            f"**Manutenção preditiva:**\n\n"
            f"- Equipamento mais frágil: **{worst_eq['equipamento']}** "
            f"(health **{worst_eq['health']:.0f}**, {worst_eq['dias_manut']} dias desde manutenção)\n"
            f"- Alertas prioritários:\n{alert_lines}\n\n"
            f"Recomendação simulada: agendar inspecção no {worst_eq['equipamento']} antes da janela de falha."
        )

    if any(w in q for w in ("qualidade", "capa", "certific", "queixa", "reclama", "regulament", "fda", "iso")):
        expiring = D["certifications"][D["certifications"]["Estado"] == "<3 meses"]
        return (
            f"**Qualidade & regulamentar:**\n\n"
            f"- CAPAs abertas + em investigação: **{capa_open}**\n"
            f"- AQL agregado: **{D['aql_score']:.2f}**\n"
            f"- Certificações a expirar (<3 meses): **{len(expiring)}**\n"
            f"- Queixas (último mês, Reino Unido): **{int(D['complaints']['Reino Unido'].iloc[-1])}**"
        )

    if any(w in q for w in ("comercial", "receita", "pipeline", "venda", "oportunidade", "mercado")):
        top_mkt = D["revenue_monthly"].iloc[-1].idxmax()
        top_rev = int(D["revenue_monthly"].iloc[-1].max())
        return (
            f"**Comercial & parceiros:**\n\n"
            f"- Pipeline total: **€{pipe_total:,}** (maior fase: {D['pipeline'].iloc[0]['Fase']})\n"
            f"- Receita mensal líder: **{top_mkt}** — €{top_rev:,}\n"
            f"- Parceiro #1: **{D['partners'].iloc[0]['Parceiro']}** "
            f"(€{int(D['partners'].iloc[0]['Receita']):,})"
        )

    if any(w in q for w in ("anomal", "desvio", "outlier", "incidente operacional")):
        by_cat = D["anomaly_counts"].iloc[-1].idxmax()
        return (
            f"**KPIs & anomalias:**\n\n"
            f"- Eventos no scatter: **{len(D['anomaly_scatter'])}**\n"
            f"- Categoria com mais picos (último mês): **{by_cat}**\n"
            f"- Severidade média: **{D['anomaly_scatter']['Severidade'].mean():.1f}**/10\n"
            f"- Tempo médio de resolução: **{D['anomaly_scatter']['Tempo Resolução (h)'].mean():.1f} h**\n\n"
            f"Posso detalhar uma categoria se especificar."
        )

    if any(w in q for w in ("dado", "freshness", "frescura", "schema", "dataset", "incidente dados")):
        return (
            f"**Saúde dos dados:**\n\n"
            f"- Freshness mais baixa: **{low_fresh.iloc[0]['Dataset']}** ({low_fresh.iloc[0]['Freshness']:.0f}%)\n"
            f"- Segundo: **{low_fresh.iloc[1]['Dataset']}** ({low_fresh.iloc[1]['Freshness']:.0f}%)\n"
            f"- Incidentes abertos: **{len(D['incidents_table'][D['incidents_table']['Estado'] != 'Resolvido'])}**\n"
            f"- Qualidade (Volume, último mês): **{D['data_quality']['Volume'].iloc[-1]:.0f}%**\n\n"
            f"Escalaria para Data Ops se freshness < 50%."
        )

    if any(w in q for w in ("processo", "bpm", "sla", "change control", "onboarding")):
        proc = D["process_times"].iloc[1]
        return (
            f"**Processos (BPM):**\n\n"
            f"- SLA global (último mês): **{D['sla_trend']['SLA (%)'].iloc[-1]:.1f}%**\n"
            f"- Change Control: **{proc['Média (dias)']:.1f}** dias (SLA {proc['SLA Target']:.0f})\n"
            f"- Submissão regulamentar: **{D['process_times'].iloc[2]['Média (dias)']:.1f}** dias\n"
            f"- Reclamação: **{D['process_times'].iloc[4]['Média (dias)']:.1f}** dias\n\n"
            f"Todos dentro de SLA excepto submissões longas — monitorizar fila Regulamentar."
        )

    if any(w in q for w in ("nps", "csat", "satisfação", "satisfacao", "voc", "parceiro", "feedback")):
        best_nps = D["nps_by_market"].apply(lambda r: r["Promotores"] - r["Detratores"], axis=1).idxmax()
        risk_names = ", ".join(at_risk["Parceiro"].head(3).tolist()) or "nenhum"
        return (
            f"**Satisfação parceiros (VoC):**\n\n"
            f"- NPS global: **{D['global_nps']}**\n"
            f"- Melhor mercado (proxy NPS): **{best_nps}**\n"
            f"- Parceiros em risco: **{len(at_risk)}** ({risk_names})\n"
            f"- Tema #1 feedback: **{D['feedback_themes'].iloc[-1]['Tema']}**\n\n"
            f"Recomendação: contacto proactivo aos parceiros em risco."
        )

    if any(w in q for w in ("alerta", "crítico", "critico", "urgente", "prioridade", "risco")):
        lines = []
        for _, r in crit_alerts.head(4).iterrows():
            lines.append(f"- **{r['Equipamento']}** ({r['Severidade']}): {r['Ação Recomendada']}")
        maint = f"- Manutenção: {worst_eq['equipamento']} health {worst_eq['health']:.0f}"
        qual = f"- Qualidade: {capa_open} CAPAs activas"
        return (
            f"**Alertas prioritários (simulados):**\n\n"
            f"{chr(10).join(lines) if lines else '- Sem alertas de manutenção críticos.'}\n"
            f"{maint}\n{qual}\n"
            f"- Dados: freshness baixa em `{low_fresh.iloc[0]['Dataset']}`\n\n"
            f"_Escalaria manutenção + qualidade em paralelo._"
        )

    if any(w in q for w in ("escalar", "humano", "agente humano", "suporte")):
        return (
            f"**Escalamento simulado**\n\n"
            f"Com base no módulo **{ctx}**, encaminharia para:\n"
            f"- **Produção** → supervisor de turno\n"
            f"- **Manutenção** → equipa preditiva (IoT)\n"
            f"- **Qualidade** → owner CAPA\n\n"
            f"Encaminhamento conforme política interna de escalamento."
        )

    return (
        f"Não encontrei um match exato para \"{query}\" no módulo **{ctx}**.\n\n"
        f"Sugestões: peça **KPIs**, **alertas**, **resumo do módulo** ou mencione "
        f"produção, manutenção, qualidade, comercial, dados, processos ou VoC.\n\n"
        f"Ops Apex só responde com métricas presentes neste dashboard."
    )


def _msg_to_html(text: str) -> str:
    safe = html.escape(text)
    safe = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", safe)
    safe = re.sub(r"\*(.+?)\*", r"<em>\1</em>", safe)
    return safe.replace("\n", "<br>")


_TWIN_ORBIT_OUTER = [
    (0, 0), (0, 1), (0, 2), (0, 3), (0, 4),
    (1, 4), (2, 4), (3, 4), (4, 4), (4, 3), (4, 2), (4, 1), (4, 0),
    (3, 0), (2, 0), (1, 0),
]
_TWIN_ORBIT_MIDDLE = [
    (1, 1), (2, 1), (3, 1), (3, 2), (3, 3), (2, 3), (1, 3), (1, 2),
]


def _twin_orbit_icon_html(size: int = 26) -> str:
    """Ícone Twin Orbit — insp. dotmatrix.zzzzshawn.cloud (dotm-square-4)."""
    dot_size = max(2, round(size / 8))
    gap = max(1, round(size / 14))
    outer_map = {r * 5 + c: i for i, (r, c) in enumerate(_TWIN_ORBIT_OUTER)}
    middle_map = {r * 5 + c: i for i, (r, c) in enumerate(_TWIN_ORBIT_MIDDLE)}
    dots: list[str] = []
    for row in range(5):
        for col in range(5):
            idx = row * 5 + col
            if idx in outer_map:
                cls = "dmx-outer-snake"
                extra = f' style="--dmx-outer-order:{outer_map[idx]}"'
            elif idx in middle_map:
                cls = "dmx-middle-snake"
                extra = f' style="--dmx-middle-order:{middle_map[idx]}"'
            else:
                cls = "dmx-inactive"
                extra = ""
            dots.append(f'<span class="dmx-dot {cls}"{extra}></span>')
    return (
        f'<span class="dmx-root fin-dmx" style="width:{size}px;height:{size}px;">'
        f'<span class="dmx-grid" style="gap:{gap}px;--dmx-dot-size:{dot_size}px;">'
        f'{"".join(dots)}</span></span>'
    )


def _init_fin_state(nav_idx: int) -> None:
    if "agent_messages" not in st.session_state:
        st.session_state.agent_messages = [{"role": "assistant", "content": _agent_welcome(nav_idx)}]


def _handle_fin_action(action: str, text: str, nav_idx: int, D: dict) -> None:
    st.session_state.fin_dock_open = True
    if action == "q" and text:
        st.session_state.agent_messages.append({"role": "user", "content": text})
        reply = _process_agent_query(text, nav_idx, D)
        st.session_state.agent_messages.append({"role": "assistant", "content": reply})
    elif action == "msg" and text.strip():
        st.session_state.agent_messages.append({"role": "user", "content": text.strip()})
        reply = _process_agent_query(text.strip(), nav_idx, D)
        st.session_state.agent_messages.append({"role": "assistant", "content": reply})


def _fin_metal_fx_js() -> str:
    path = APP_DIR / "fin_metal_fx.js"
    return path.read_text(encoding="utf-8")


def _ensure_fin_metal_fx_static() -> None:
    src = APP_DIR / "fin_metal_fx.js"
    if not src.exists():
        return
    STATIC_DIR.mkdir(exist_ok=True)
    dest = STATIC_DIR / "fin_metal_fx.js"
    if not dest.exists() or src.stat().st_mtime > dest.stat().st_mtime:
        shutil.copy2(src, dest)


def _fin_metal_wrap(
    inner_html: str,
    *,
    variant: str = "button",
    strength: float = 0.88,
    extra_class: str = "",
) -> str:
    cls = " ".join(p for p in (f"fin-metal-wrap fin-metal-wrap--{variant}", extra_class) if p)
    return (
        f'<div class="{cls}" data-metal-variant="{html.escape(variant)}" '
        f'data-metal-strength="{strength:.2f}">'
        f'<canvas class="fin-metal-canvas" aria-hidden="true"></canvas>'
        f'<div class="fin-metal-inner">{inner_html}</div>'
        f"</div>"
    )


def _build_fin_chat_html(messages: list[dict]) -> str:
    avatar = _twin_orbit_icon_html(22)
    parts: list[str] = []
    for msg in messages[-8:]:
        role = msg.get("role", "assistant")
        body = _msg_to_html(msg.get("content", ""))
        if role == "user":
            parts.append(
                f'<div class="fin-msg-row fin-msg-row--user">'
                f'<div class="fin-msg fin-msg--user">{body}</div></div>'
            )
        else:
            parts.append(
                f'<div class="fin-msg-row fin-msg-row--bot">'
                f'<div class="fin-avatar">{avatar}</div>'
                f'<div class="fin-msg fin-msg--bot">{body}</div></div>'
            )
    return "".join(parts)


def _build_fin_intro_html(welcome: str, menu_sections: list[dict]) -> str:
    avatar = _twin_orbit_icon_html(28)
    parts = [
        '<div class="fin-msg-row fin-msg-row--bot">',
        f'<div class="fin-avatar">{avatar}</div>',
        f'<div class="fin-msg fin-msg--bot">{_msg_to_html(welcome)}</div>',
        "</div>",
    ]
    for section in menu_sections:
        parts.append('<div class="fin-suggest-group">')
        parts.append(f'<p class="fin-suggest-label">{html.escape(section["label"])}</p>')
        parts.append('<div class="fin-suggest-list">')
        for item in section["items"]:
            parts.append(
                f'<button type="button" class="fin-suggest-bubble" data-fin-q="{html.escape(item["q"])}">'
                f'<span class="fin-suggest-bubble__text">{html.escape(item["title"])}</span>'
                f"</button>"
            )
        parts.append("</div></div>")
    return "".join(parts)


@st.fragment
def fin_dock_fragment(D: dict, nav_idx: int) -> None:
    """Dock Ops Apex — fragment isolado (sem reload da app)."""
    _init_fin_state(nav_idx)
    if any(st.query_params.get(k) for k in ("fin_open", "fin_close", "fin_q", "fin_msg")):
        for key in ("fin_open", "fin_close", "fin_q", "fin_msg"):
            if key in st.query_params:
                del st.query_params[key]

    st.markdown(
        """
<style>
[data-testid="stForm"]:has(.fin-bridge-marker) {
  position: fixed !important;
  left: -10000px !important;
  top: 0 !important;
  width: 1px !important;
  height: 1px !important;
  overflow: hidden !important;
  opacity: 0 !important;
  pointer-events: none !important;
  margin: 0 !important;
  padding: 0 !important;
}
</style>
        """,
        unsafe_allow_html=True,
    )

    with st.form("fin_bridge_form", clear_on_submit=True, border=False):
        st.markdown('<div class="fin-bridge-marker" aria-hidden="true"></div>', unsafe_allow_html=True)
        bridge_payload = st.text_input(
            "fin_bridge_payload",
            value="",
            label_visibility="collapsed",
        )
        bridge_go = st.form_submit_button("fin_bridge_go", type="primary")

    if bridge_go and bridge_payload.strip():
        try:
            data = json.loads(bridge_payload)
            _handle_fin_action(str(data.get("action", "")), str(data.get("text", "")), nav_idx, D)
        except (json.JSONDecodeError, TypeError):
            pass

    render_fin_dock(D, nav_idx)


COLLAB_AVATAR_COLORS = ["#c084fc", "#22d3ee", "#73bf69", "#f97316", "#f472b6", "#6366f1"]


def _collab_avatar_color(initials: str) -> str:
    idx = sum(ord(c) for c in (initials or "??")) % len(COLLAB_AVATAR_COLORS)
    return COLLAB_AVATAR_COLORS[idx]


def _collab_status_class(status: str) -> str:
    mapping = {"todo": "todo", "in_progress": "progress", "done": "done"}
    return mapping.get(status, "todo")


def _collab_sug_why_html(items: list[str]) -> str:
    if not items:
        return '<li class="collab-sug-pop__empty">Sem detalhe disponível</li>'
    return "".join(f"<li>{html.escape(x)}</li>" for x in items)


def _collab_sug_alts_html(alts: list[dict]) -> str:
    if not alts:
        return '<p class="collab-sug-pop__empty">Nenhuma alternativa</p>'
    rows = []
    for alt in alts:
        name = alt.get("name", "—")
        initials = alt.get("initials") or name[:2].upper()
        ac = _collab_avatar_color(initials)
        rows.append(
            f'<div class="collab-sug-pop__alt">'
            f'<span class="collab-sug-pop__alt-av" style="background:linear-gradient(145deg,{html.escape(ac)},{html.escape(ac)}bb)">'
            f"{html.escape(initials)}</span>"
            f"<span>{html.escape(name)}</span>"
            f"</div>"
        )
    return "".join(rows)


def _collab_sug_item(
    issue_id: str,
    sug_id: str,
    sug_kind: str,
    title: str,
    pill_html: str,
    pill_class: str,
    why: list[str],
    alternatives: list[dict],
    *,
    head_html: str = "",
    pill_style: str = "",
) -> str:
    why_lbl = {
        "assignee": "Porque este encarregado foi sugerido",
        "team": "Porque este setor foi sugerido",
        "label": "Porque esta etiqueta foi sugerida",
    }.get(sug_kind, "Porque foi sugerido")
    head = head_html or f'<span class="collab-sug-pop__head-title">{html.escape(title)}</span>'
    style_attr = f' style="{html.escape(pill_style)}"' if pill_style else ""
    return f"""
<span class="collab-sug-wrap">
  <button type="button" class="{pill_class} collab-sug-trigger"{style_attr}
    data-issue="{html.escape(issue_id)}" data-sug-id="{html.escape(sug_id)}"
    data-sug-kind="{html.escape(sug_kind)}" aria-expanded="false" aria-haspopup="dialog">
    {pill_html}
  </button>
  <div class="collab-sug-pop" role="dialog" aria-label="{html.escape(title)}" hidden>
    <div class="collab-sug-pop__head">{head}</div>
    <p class="collab-sug-pop__lbl">{html.escape(why_lbl)}</p>
    <ul class="collab-sug-pop__why">{_collab_sug_why_html(why)}</ul>
    <p class="collab-sug-pop__lbl collab-sug-pop__lbl--alt">Alternativas</p>
    <div class="collab-sug-pop__alts">{_collab_sug_alts_html(alternatives)}</div>
    <div class="collab-sug-pop__actions">
      <button type="button" class="collab-sug-pop__accept">Aceitar sugestão</button>
      <button type="button" class="collab-sug-pop__dislike" aria-label="Desgostar" title="Desgostar">
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" aria-hidden="true">
          <path d="M17 14V2" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"/>
          <path d="M9 18.12 10 14H4.17a2 2 0 0 1-1.92-2.56l2.05-8.4A2 2 0 0 1 6.22 2H9.5a2 2 0 0 1 1.98 1.67L12 10" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
      </button>
    </div>
  </div>
</span>"""


def _build_triage_intel_html(issue_id: str, intel: dict) -> str:
    assignee = intel.get("assignee") or {}
    team = intel.get("team") or {}
    labels = intel.get("labels") or []
    duplicate = intel.get("duplicate")
    related = intel.get("related") or []

    def issue_row(item: dict) -> str:
        st_cls = _collab_status_class(item.get("status", "todo"))
        return (
            f'<div class="collab-rel-row">'
            f'<span class="collab-status collab-status--{st_cls}"></span>'
            f'<span class="collab-rel-id">{html.escape(item.get("id", ""))}</span>'
            f'<span class="collab-rel-title">{html.escape(item.get("title", ""))}</span>'
            f"</div>"
        )

    sug_parts = []
    if assignee.get("name"):
        init = assignee.get("initials") or assignee["name"][:2].upper()
        ac = _collab_avatar_color(init)
        short = assignee["name"].split()[0]
        pill_inner = (
            f'<span class="collab-pill__avatar" style="background:linear-gradient(145deg,{html.escape(ac)},{html.escape(ac)}bb)">'
            f"{html.escape(init[:2])}</span>"
            f"<span>{html.escape(short)}</span>"
        )
        head = (
            f'<span class="collab-sug-pop__head-av" style="background:linear-gradient(145deg,{html.escape(ac)},{html.escape(ac)}bb)">'
            f"{html.escape(init[:2])}</span>"
            f'<span class="collab-sug-pop__head-title">{html.escape(assignee["name"])}</span>'
        )
        sug_parts.append(
            _collab_sug_item(
                issue_id,
                "assignee",
                "assignee",
                assignee["name"],
                pill_inner,
                "collab-pill collab-pill--assignee",
                assignee.get("why") or [],
                assignee.get("alternatives") or [],
                head_html=head,
                pill_style=f"--pill-accent:{ac};",
            )
        )
    if team.get("name"):
        check = ""
        pill_inner = f"{html.escape(team['name'])}{check}"
        sug_parts.append(
            _collab_sug_item(
                issue_id,
                "team",
                "team",
                team["name"],
                pill_inner,
                "collab-pill collab-pill--neutral",
                team.get("why") or [],
                team.get("alternatives") or [],
            )
        )
    for i, lb in enumerate(labels):
        applied = bool(lb.get("applied"))
        applied_cls = " collab-pill--applied" if applied else ""
        check = '<span class="collab-pill__check">✓</span>' if applied else ""
        pill_inner = f"{html.escape(lb['name'])}{check}"
        sug_parts.append(
            _collab_sug_item(
                issue_id,
                f"label-{i}",
                "label",
                lb["name"],
                pill_inner,
                f"collab-pill collab-pill--neutral{applied_cls}",
                lb.get("why") or [],
                lb.get("alternatives") or [],
            )
        )
    suggestions_html = "".join(sug_parts) or '<span class="collab-muted">Sem sugestões</span>'

    dup_html = issue_row(duplicate) if duplicate else '<span class="collab-muted">Nenhum detectado</span>'
    rel_html = "".join(issue_row(r) for r in related) if related else '<span class="collab-muted">Nenhum detectado</span>'

    return f"""
<div class="collab-intel" data-issue="{html.escape(issue_id)}">
  <div class="collab-intel__body">
    <div class="collab-intel__row">
      <span class="collab-intel__lbl-title">Sugestões</span>
      <div class="collab-intel__val collab-intel__pills">{suggestions_html}</div>
    </div>
    <div class="collab-intel__row">
      <span class="collab-intel__lbl-title">Duplicado</span>
      <div class="collab-intel__val">{dup_html}</div>
    </div>
    <div class="collab-intel__row">
      <span class="collab-intel__lbl-title">Relacionado</span>
      <div class="collab-intel__val">{rel_html}</div>
    </div>
  </div>
</div>
"""


def _collab_accept_and_route() -> None:
    payload = st.session_state.get("_collab_accept_payload") or {}
    issue_id = payload.get("issue_id")
    if not issue_id:
        return
    st.session_state.setdefault("collab_applied", set()).add(issue_id)
    resp = payload.get("resp") or {}
    intel = payload.get("intel") or {}
    title_short = _strip_md(payload.get("title", ""), limit=56)
    push_user_notification(
        notif_id=f"collab-done-{issue_id}",
        kind="Triagem",
        title=f"{issue_id} aceite e encaminhado",
        body=f"{_collab_intel_summary(intel)} · {title_short}",
        author=resp.get("member", "Triagem"),
        initials=resp.get("initials", "TR"),
        accent="#b794f4",
    )
    st.session_state["_collab_pending_rerun"] = True


def _collab_triage_jump(index: int) -> None:
    ids = st.session_state.get("_collab_triage_ids") or []
    if 0 <= index < len(ids):
        st.session_state.collab_triage_id = ids[index]


def _build_collab_huly_badge_html(count: int) -> str:
    count_lbl = str(count) if count > 0 else ""
    state_cls = " collab-huly-badge--live" if count > 0 else " collab-huly-badge--idle"
    count_html = (
        f'<span class="collab-huly-badge__count">{html.escape(count_lbl)}</span>'
        if count > 0
        else ""
    )
    return f"""
<span class="collab-huly-badge{state_cls}" aria-label="{html.escape(str(count))} por triar">
  <span class="collab-huly-badge__halo" aria-hidden="true">
    <span class="collab-huly-badge__ring collab-huly-badge__ring--1"></span>
    <span class="collab-huly-badge__ring collab-huly-badge__ring--2"></span>
    <span class="collab-huly-badge__ring collab-huly-badge__ring--3"></span>
  </span>
  <span class="collab-huly-badge__core">
    <svg class="collab-huly-badge__bell" width="15" height="15" viewBox="0 0 24 24" fill="none" aria-hidden="true">
      <path class="collab-huly-badge__bell-body" d="M12 3a5 5 0 0 1 5 5v2.2c0 .5.2 1 .6 1.4L19 14H5l1.4-2.4c.4-.4.6-.9.6-1.4V8a5 5 0 0 1 5-5Z" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/>
      <path class="collab-huly-badge__bell-clapper" d="M10 17a2 2 0 0 0 4 0" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>
    </svg>
    {count_html}
  </span>
</span>
"""


def _collab_stack_rel_class(i: int, active_idx: int, count: int) -> str:
    rel = i - active_idx
    if rel > count / 2:
        rel -= count
    if rel < -count / 2:
        rel += count
    if rel == 0:
        return "is-active"
    if rel == -1:
        return "is-prev"
    if rel == 1:
        return "is-next"
    return "is-far"


def _build_collab_inbox_stack_html(queue: list, active_id: str) -> str:
    ids = [item["id"] for item in queue]
    active_idx = ids.index(active_id) if active_id in ids else 0
    pri_cls_map = {"Crítico": "crit", "Alto": "high", "Médio": "med", "Baixo": "low"}

    cards = []
    for i, item in enumerate(queue):
        pri = item.get("priority", "Médio")
        pri_cls = pri_cls_map.get(pri, "med")
        hours = int(item.get("created_hours", 0))
        time_lbl = f"há {hours}h" if hours else "agora"
        idx_lbl = f"{i + 1}/{len(queue)}"
        state_cls = _collab_stack_rel_class(i, active_idx, len(queue))
        cards.append(
            f"""
<article class="collab-inbox-stack__item {state_cls}" data-index="{i}" data-id="{html.escape(item['id'])}">
  <div class="collab-inbox-stack__face">
    <p class="collab-issue-active__title">
      <span class="collab-issue-active__code">{html.escape(item['id'])}</span>
      <span class="collab-issue-active__sep"> · </span>
      <span class="collab-issue-active__text">{html.escape(item['title'])}</span>
    </p>
    <div class="collab-issue-meta">
      <span class="collab-pri collab-pri--{pri_cls}">{html.escape(pri)}</span>
      <span class="collab-meta-dot">·</span>
      <span>{html.escape(item.get('module', ''))}</span>
      <span class="collab-meta-dot">·</span>
      <span>{html.escape(time_lbl)}</span>
      <span class="collab-meta-dot">·</span>
      <span>{html.escape(idx_lbl)}</span>
    </div>
    <p class="collab-issue-src">{html.escape(item.get('source', ''))}</p>
  </div>
</article>
"""
        )

    dots = []
    for i in range(len(queue)):
        active_cls = " is-active" if i == active_idx else ""
        dots.append(
            f'<span class="collab-inbox-stack__dot{active_cls}" '
            f'data-index="{i}" aria-label="Cartão {i + 1}"></span>'
        )

    return f"""
<div class="collab-inbox-stack is-ready" data-active="{active_idx}" data-count="{len(queue)}">
  <div class="collab-inbox-stack__stage">
    {"".join(cards)}
  </div>
  <div class="collab-inbox-stack__dots">{"".join(dots)}</div>
</div>
"""


def _render_collab_triage(D: dict) -> None:
    queue = D.get("triage_queue") or []
    intel_map = D.get("triage_intelligence") or {}
    if not queue:
        st.caption("Sem itens em triagem.")
        return

    if "collab_triage_id" not in st.session_state:
        st.session_state.collab_triage_id = queue[0]["id"]
    active_id = st.session_state.collab_triage_id
    if not any(item["id"] == active_id for item in queue):
        active_id = queue[0]["id"]
        st.session_state.collab_triage_id = active_id

    st.markdown(
        f"""
<div class="collab-section-head">
  <p class="collab-section-title">Triagem inteligente</p>
  {_build_collab_huly_badge_html(len(queue))}
</div>
""",
        unsafe_allow_html=True,
    )

    id_map = {item["id"]: item for item in queue}
    ids = [item["id"] for item in queue]
    st.session_state["_collab_triage_ids"] = ids

    active = id_map[active_id]

    st.markdown(_build_collab_inbox_stack_html(queue, active_id), unsafe_allow_html=True)
    with st.container():
        st.markdown('<div class="collab-inbox-sync-zone" aria-hidden="true"></div>', unsafe_allow_html=True)
        for i in range(len(ids)):
            st.button(
                "\u200b",
                key=f"collab_jump_{i}",
                on_click=_collab_triage_jump,
                args=(i,),
            )

    intel = intel_map.get(active_id, {})
    st.markdown(_build_triage_intel_html(active_id, intel), unsafe_allow_html=True)

    resp = D.get("triage_responsibility") or {}
    st.session_state["_collab_accept_payload"] = {
        "issue_id": active_id,
        "intel": intel,
        "title": active.get("title", ""),
        "resp": resp,
    }

    st.markdown('<span class="collab-cta-anchor" aria-hidden="true"></span>', unsafe_allow_html=True)
    st.button(
        "Aceitar e adicionar ao fluxo",
        key=f"collab_accept_{active_id}",
        use_container_width=True,
        type="secondary",
        on_click=_collab_accept_and_route,
    )

    with st.container():
        st.markdown('<div class="collab-resp-box" hidden></div>', unsafe_allow_html=True)
        st.markdown(
            f"""
<div class="collab-resp">
  <p class="collab-resp__lbl">Responsabilidade de triagem</p>
  <div class="collab-resp__row">
    <span class="collab-resp__avatar">{html.escape(resp.get("initials", "?"))}</span>
    <div>
      <p class="collab-resp__name">{html.escape(resp.get("member", "—"))}</p>
      <p class="collab-resp__sub">{html.escape(resp.get("window", ""))} · {html.escape(resp.get("source", ""))}</p>
    </div>
  </div>
  <p class="collab-resp__next">Próxima rotação: {html.escape(resp.get("next_rotation", "—"))}</p>
</div>
""",
            unsafe_allow_html=True,
        )


def render_collaboration_sidebar(D: dict) -> None:
    st.markdown(
        """
<div class="collab-brand">
  <p class="collab-brand__title">Colaboração</p>
  <p class="collab-brand__sub">Triagem · equipa</p>
</div>
<div class="collab-divider"></div>
""",
        unsafe_allow_html=True,
    )
    _render_collab_triage(D)


@st.fragment
def collaboration_sidebar_fragment(D: dict) -> None:
    render_collaboration_sidebar(D)
    if st.session_state.pop("_collab_pending_rerun", False):
        st.rerun()


def inject_collaboration_sidebar_styles() -> None:
    width = "clamp(280px, 26vw, 380px)"
    st.markdown(
        f"""
<style>
section[data-testid="stSidebar"] {{
    display: block !important;
    visibility: visible !important;
    transform: translateX(0) !important;
    width: {width} !important;
    min-width: {width} !important;
    max-width: {width} !important;
    overflow: hidden !important;
    border-right: 1px solid rgba(183, 148, 244, 0.14) !important;
}}
section[data-testid="stSidebar"] > div {{
    display: block !important;
    visibility: visible !important;
}}
[data-testid="stMainBlockContainer"] {{
    padding-bottom: 88px !important;
}}

/* ── Colaboração sidebar (forma Linear + cores dashboard) ── */
.collab-brand {{ margin: 0 0 16px 0; padding: 0 2px; }}
.collab-brand__title {{
    margin: 0; font-size: 15px; font-weight: 800; letter-spacing: -0.02em; color: #ececec;
}}
.collab-brand__sub {{
    margin: 4px 0 0; font-size: 11px; color: rgba(148, 151, 158, 0.85);
}}
.collab-divider {{
    height: 1px; margin: 14px 0 18px;
    background: rgba(183, 148, 244, 0.12);
}}
.collab-section-head {{
    display: flex; align-items: center; justify-content: space-between;
    gap: 10px; margin-bottom: 12px;
}}
.collab-section-title {{
    margin: 0; font-size: 12px; font-weight: 700; color: #e4e5e7;
}}
.collab-section-sub {{
    margin: 3px 0 0; font-size: 10px; color: rgba(148, 151, 158, 0.88);
}}
.collab-huly-badge {{
    position: relative;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 44px;
    height: 44px;
    flex-shrink: 0;
    overflow: visible;
}}
.collab-huly-badge__halo {{
    position: absolute;
    inset: 0;
    display: grid;
    place-items: center;
    pointer-events: none;
}}
.collab-huly-badge__ring {{
    position: absolute;
    border-radius: 50%;
    opacity: 0;
    transform: scale(0.72);
}}
.collab-huly-badge__ring--1 {{
    width: 44px;
    height: 44px;
    background:
        radial-gradient(circle at 28% 72%, rgba(56, 189, 248, 0.55) 0%, rgba(56, 189, 248, 0) 58%),
        radial-gradient(circle at 78% 24%, rgba(251, 146, 60, 0.62) 0%, rgba(251, 146, 60, 0) 56%),
        radial-gradient(circle, rgba(255, 255, 255, 0.06) 0%, rgba(255, 255, 255, 0) 70%);
    mask-image: radial-gradient(circle, #000 42%, transparent 43%);
    -webkit-mask-image: radial-gradient(circle, #000 42%, transparent 43%);
}}
.collab-huly-badge__ring--2 {{
    width: 36px;
    height: 36px;
    background:
        radial-gradient(circle at 30% 70%, rgba(34, 211, 238, 0.42) 0%, transparent 55%),
        radial-gradient(circle at 72% 28%, rgba(249, 115, 22, 0.48) 0%, transparent 52%);
    mask-image: radial-gradient(circle, #000 46%, transparent 47%);
    -webkit-mask-image: radial-gradient(circle, #000 46%, transparent 47%);
}}
.collab-huly-badge__ring--3 {{
    width: 28px;
    height: 28px;
    background:
        repeating-radial-gradient(circle at center, rgba(255, 255, 255, 0.14) 0 0.6px, transparent 0.6px 2.4px),
        radial-gradient(circle, rgba(14, 14, 16, 0.92) 0%, rgba(14, 14, 16, 0.55) 72%, transparent 100%);
    box-shadow:
        inset 0 0 0 1px rgba(255, 255, 255, 0.08),
        0 0 18px rgba(56, 189, 248, 0.16),
        0 0 14px rgba(249, 115, 22, 0.14);
}}
.collab-huly-badge__core {{
    position: relative;
    z-index: 2;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 22px;
    height: 22px;
    transform-origin: 50% 12%;
}}
.collab-huly-badge__bell {{
    color: rgba(255, 255, 255, 0.92);
    display: block;
    filter: drop-shadow(0 1px 2px rgba(0, 0, 0, 0.35));
}}
.collab-huly-badge__count {{
    position: absolute;
    top: -7px;
    right: -9px;
    min-width: 16px;
    height: 16px;
    padding: 0 4px;
    border-radius: 999px;
    background: #ff7a18;
    border: 1.5px solid rgba(14, 14, 16, 0.98);
    color: #fff;
    font-size: 9px;
    font-weight: 700;
    line-height: 1;
    letter-spacing: -0.02em;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 1px 6px rgba(255, 122, 24, 0.45);
    z-index: 3;
}}
.collab-huly-badge__count::after {{
    content: "";
    position: absolute;
    inset: -3px;
    border-radius: inherit;
    border: 1px solid rgba(255, 122, 24, 0.55);
    opacity: 0;
    pointer-events: none;
}}
.collab-huly-badge--live .collab-huly-badge__ring--1 {{
    animation: collabHulyRingOuter 2.5s ease-in-out infinite;
}}
.collab-huly-badge--live .collab-huly-badge__ring--2 {{
    animation: collabHulyRingMid 2.5s ease-in-out infinite;
}}
.collab-huly-badge--live .collab-huly-badge__ring--3 {{
    opacity: 1;
    transform: scale(1);
    animation: collabHulyRingCore 2.5s ease-in-out infinite;
}}
.collab-huly-badge--live .collab-huly-badge__core {{
    animation: collabHulyBellSwing 2.5s ease-in-out infinite;
}}
.collab-huly-badge--live .collab-huly-badge__bell {{
    animation: collabHulyBellBlink 2.5s ease-in-out infinite;
}}
.collab-huly-badge--live .collab-huly-badge__bell-clapper {{
    transform-origin: 12px 17px;
    animation: collabHulyClapper 2.5s ease-in-out infinite;
}}
.collab-huly-badge--live .collab-huly-badge__count {{
    animation: collabHulyBadgePop 2.5s ease-in-out infinite;
}}
.collab-huly-badge--live .collab-huly-badge__count::after {{
    animation: collabHulySonar 2.5s ease-out infinite;
}}
.collab-huly-badge--idle .collab-huly-badge__ring {{
    opacity: 0.22;
    transform: scale(0.88);
}}
.collab-huly-badge--idle .collab-huly-badge__ring--3 {{
    opacity: 0.35;
}}
.collab-huly-badge--idle .collab-huly-badge__bell {{
    color: rgba(236, 236, 236, 0.5);
}}
@keyframes collabHulyRingOuter {{
    0%, 100% {{ opacity: 0.38; transform: scale(0.86); filter: blur(0); }}
    50% {{ opacity: 1; transform: scale(1.05); filter: blur(0.15px); }}
}}
@keyframes collabHulyRingMid {{
    0%, 100% {{ opacity: 0.28; transform: scale(0.82); }}
    50% {{ opacity: 0.88; transform: scale(1); }}
}}
@keyframes collabHulyRingCore {{
    0%, 100% {{ opacity: 0.75; transform: scale(0.94); }}
    50% {{ opacity: 1; transform: scale(1.06); }}
}}
@keyframes collabHulyBellBlink {{
    0%, 100% {{ opacity: 1; filter: drop-shadow(0 1px 2px rgba(0, 0, 0, 0.35)); }}
    50% {{ opacity: 0.68; filter: drop-shadow(0 0 10px rgba(56, 189, 248, 0.45)); }}
}}
@keyframes collabHulyBellSwing {{
    0%, 100% {{ transform: rotate(0deg); }}
    42% {{ transform: rotate(-2deg); }}
    50% {{ transform: rotate(-9deg); }}
    58% {{ transform: rotate(7deg); }}
    66% {{ transform: rotate(-3deg); }}
    74% {{ transform: rotate(0deg); }}
}}
@keyframes collabHulyClapper {{
    0%, 100% {{ transform: rotate(0deg); }}
    48% {{ transform: rotate(10deg); }}
    56% {{ transform: rotate(-8deg); }}
    64% {{ transform: rotate(4deg); }}
    72% {{ transform: rotate(0deg); }}
}}
@keyframes collabHulyBadgePop {{
    0%, 100% {{ transform: scale(1); }}
    50% {{ transform: scale(1.14); }}
    62% {{ transform: scale(0.97); }}
    74% {{ transform: scale(1); }}
}}
@keyframes collabHulySonar {{
    0%, 100% {{ opacity: 0; transform: scale(0.88); }}
    50% {{ opacity: 0.72; transform: scale(1); }}
    82% {{ opacity: 0; transform: scale(1.52); }}
}}
@media (prefers-reduced-motion: reduce) {{
    .collab-huly-badge--live .collab-huly-badge__ring,
    .collab-huly-badge--live .collab-huly-badge__core,
    .collab-huly-badge--live .collab-huly-badge__bell,
    .collab-huly-badge--live .collab-huly-badge__bell-clapper,
    .collab-huly-badge--live .collab-huly-badge__count,
    .collab-huly-badge--live .collab-huly-badge__count::after {{
        animation: none !important;
    }}
    .collab-huly-badge--live .collab-huly-badge__ring--3 {{
        opacity: 0.82;
        transform: scale(1);
    }}
}}
.collab-inbox-stack {{
    margin: 0 0 16px;
    user-select: none;
}}
.collab-inbox-stack__stage {{
    position: relative;
    min-height: 120px;
    perspective: 920px;
    touch-action: pan-y;
}}
.collab-inbox-stack.is-dragging .collab-inbox-stack__item {{
    transition: none !important;
}}
.collab-inbox-stack.is-dragging .collab-inbox-stack__item.is-active .collab-inbox-stack__face {{
    transition: none !important;
    cursor: grabbing;
}}
.collab-inbox-stack__item {{
    position: absolute;
    inset: 0;
    transition:
        transform 0.48s cubic-bezier(0.22, 1, 0.36, 1),
        opacity 0.48s cubic-bezier(0.22, 1, 0.36, 1),
        filter 0.48s ease;
    transform-origin: 50% 88%;
    pointer-events: none;
    opacity: 0;
    z-index: 1;
    will-change: transform, opacity;
}}
.collab-inbox-stack__face {{
    height: 100%;
    padding: 12px 38px 12px 13px;
    border-radius: 11px;
    border: 1px solid rgba(146, 88, 28, 0.42);
    background: linear-gradient(165deg, #5a3a12 0%, #452c0c 46%, #3a2409 100%);
    box-shadow:
        inset 0 1px 0 rgba(255, 190, 110, 0.1),
        0 8px 22px rgba(0, 0, 0, 0.32);
    cursor: grab;
    will-change: transform;
}}
.collab-inbox-stack__item.is-active {{
    opacity: 1;
    z-index: 5;
    transform: translate3d(0, 0, 0) rotate(0deg) scale(1);
    pointer-events: auto;
}}
.collab-inbox-stack__item.is-prev {{
    opacity: 0.72;
    z-index: 3;
    transform: translate3d(-12%, 2px, 0) rotate(-6deg) scale(0.93);
    filter: brightness(0.9);
}}
.collab-inbox-stack__item.is-next {{
    opacity: 0.82;
    z-index: 4;
    transform: translate3d(8%, 1px, 0) rotate(4.5deg) scale(0.955);
    filter: brightness(0.94);
}}
.collab-inbox-stack__item.is-far {{
    opacity: 0;
    visibility: hidden;
    z-index: 0;
    transform: translate3d(0, 8px, 0) rotate(0deg) scale(0.88);
}}
.collab-inbox-stack__item.is-exit-left {{
    transform: translate3d(-108%, 0, 0) rotate(-10deg) scale(0.9) !important;
    opacity: 0 !important;
    z-index: 6 !important;
}}
.collab-inbox-stack__item.is-exit-right {{
    transform: translate3d(108%, 0, 0) rotate(10deg) scale(0.9) !important;
    opacity: 0 !important;
    z-index: 6 !important;
}}
.collab-inbox-stack__item.is-enter-left {{
    animation: collabInboxEnterLeft 0.48s cubic-bezier(0.22, 1, 0.36, 1) forwards;
    z-index: 6 !important;
}}
.collab-inbox-stack__item.is-enter-right {{
    animation: collabInboxEnterRight 0.48s cubic-bezier(0.22, 1, 0.36, 1) forwards;
    z-index: 6 !important;
}}
@keyframes collabInboxEnterLeft {{
    from {{ transform: translate3d(-108%, 0, 0) rotate(-10deg) scale(0.9); opacity: 0; }}
    to {{ transform: translate3d(0, 0, 0) rotate(0deg) scale(1); opacity: 1; }}
}}
@keyframes collabInboxEnterRight {{
    from {{ transform: translate3d(108%, 0, 0) rotate(10deg) scale(0.9); opacity: 0; }}
    to {{ transform: translate3d(0, 0, 0) rotate(0deg) scale(1); opacity: 1; }}
}}
.collab-inbox-stack__nav {{
    position: absolute;
    top: 50%;
    width: 30px;
    height: 30px;
    margin: 0;
    padding: 0;
    border-radius: 999px;
    border: 1px solid rgba(255, 255, 255, 0.28);
    background: rgba(255, 255, 255, 0.14);
    backdrop-filter: blur(10px);
    -webkit-backdrop-filter: blur(10px);
    color: rgba(255, 255, 255, 0.95);
    cursor: pointer;
    z-index: 12;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.18);
    transition: transform 0.22s cubic-bezier(0.22, 1, 0.36, 1), background 0.22s ease, border-color 0.22s ease;
    appearance: none;
    -webkit-appearance: none;
    font: inherit;
}}
.collab-inbox-stack__nav--prev {{
    left: -4px;
    transform: translateY(-50%);
}}
.collab-inbox-stack__nav--next {{
    right: -4px;
    transform: translateY(-50%);
}}
.collab-inbox-stack__nav:hover {{
    background: rgba(255, 255, 255, 0.24);
    border-color: rgba(255, 255, 255, 0.42);
}}
.collab-inbox-stack__nav--prev:hover {{
    transform: translateY(-50%) scale(1.08);
}}
.collab-inbox-stack__nav--next:hover {{
    transform: translateY(-50%) scale(1.08);
}}
.collab-inbox-stack__nav:active {{
    transform: translateY(-50%) scale(0.94);
}}
.collab-inbox-stack__dots {{
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 7px;
    margin-top: 11px;
}}
.collab-inbox-stack__dot {{
    width: 6px;
    height: 6px;
    border-radius: 999px;
    border: none;
    padding: 0;
    background: rgba(148, 151, 158, 0.38);
    cursor: pointer;
    transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1), background 0.28s ease;
    display: inline-block;
    vertical-align: middle;
    flex: 0 0 auto;
}}
.collab-inbox-stack__dot.is-active {{
    background: #ececec;
    transform: scale(1.25);
}}
.collab-inbox-stack__dot:hover {{
    background: rgba(236, 236, 236, 0.72);
}}
.collab-issue-active {{
    margin: 0; padding: 0; border: none; background: transparent;
}}
.collab-issue-active__title {{
    margin: 0 0 6px; font-size: 12px; font-weight: 600; line-height: 1.42; color: #ececec;
}}
.collab-issue-active__code {{
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-weight: 800; color: #ececec; letter-spacing: 0.02em;
}}
.collab-issue-active__sep {{ color: rgba(236, 236, 236, 0.45); font-weight: 500; }}
.collab-issue-active__text {{ font-weight: 600; color: #ececec; }}
.collab-issue-meta {{
    display: flex; align-items: center; flex-wrap: wrap; gap: 4px;
    margin: 0 0 4px; font-size: 10px; color: rgba(236, 236, 236, 0.78);
}}
.collab-meta-dot {{ opacity: 0.5; }}
.collab-issue-src {{ margin: 0; font-size: 10px; color: rgba(236, 236, 236, 0.65); }}
.collab-pri {{
    font-size: 9px; font-weight: 700; letter-spacing: 0.05em; text-transform: uppercase;
    padding: 2px 6px; border-radius: 4px;
}}
.collab-pri--crit {{ background: rgba(255, 76, 121, 0.2); color: #ff8fab; }}
.collab-pri--high {{ background: rgba(240, 240, 117, 0.14); color: #f0f075; }}
.collab-pri--med {{ background: rgba(115, 191, 105, 0.14); color: #73bf69; }}
.collab-pri--low {{ background: rgba(148, 151, 158, 0.15); color: #94979e; }}

.collab-intel {{
    margin: 0 0 10px; padding: 0; border-radius: 10px;
    border: 1px solid rgba(255, 255, 255, 0.08);
    background: rgba(14, 14, 16, 0.96); overflow: visible;
}}
.collab-intel__body {{ padding: 10px 12px 12px; }}
.collab-intel__row:first-child {{
    padding-top: 0;
}}
.collab-intel__row {{
    display: grid; grid-template-columns: 76px 1fr; gap: 10px 12px;
    align-items: start; padding: 10px 0 0;
}}
.collab-intel__lbl {{
    display: flex; flex-direction: column; gap: 2px; padding-top: 4px;
}}
.collab-intel__lbl-title {{
    font-size: 11px; font-weight: 500; color: rgba(148, 151, 158, 0.88);
}}
.collab-intel__lbl-hint {{
    font-size: 9px; line-height: 1.35; color: rgba(148, 151, 158, 0.55);
}}
.collab-intel__val {{ min-width: 0; }}
.collab-intel__pills {{ display: flex; flex-wrap: wrap; gap: 6px; align-items: center; position: relative; }}
.collab-sug-wrap {{ position: relative; display: inline-flex; }}
.collab-sug-trigger {{
    cursor: pointer; font: inherit; color: inherit;
    pointer-events: auto !important;
    position: relative; z-index: 1;
    transition: border-color 0.2s ease, background 0.2s ease, opacity 0.2s ease;
}}
.collab-sug-trigger:hover {{
    border-color: rgba(183, 148, 244, 0.55) !important;
    background: rgba(255, 255, 255, 0.05);
}}
.collab-sug-trigger.is-open {{
    border-color: rgba(183, 148, 244, 0.75) !important;
    background: rgba(183, 148, 244, 0.1);
}}
.collab-sug-trigger.is-accepted {{
    border-style: solid !important;
    border-color: rgba(115, 191, 105, 0.65) !important;
    background: rgba(115, 191, 105, 0.1) !important;
}}
.collab-sug-trigger.is-disliked {{ opacity: 0.38; text-decoration: line-through; }}
.collab-sug-pop {{
    position: fixed; z-index: 999999; width: min(292px, calc(100vw - 16px));
    padding: 12px 13px 11px; border-radius: 10px;
    border: 1px solid rgba(255, 255, 255, 0.14);
    background: rgba(18, 18, 20, 0.98);
    box-shadow: 0 16px 40px rgba(0, 0, 0, 0.45);
    backdrop-filter: blur(16px) saturate(150%);
    -webkit-backdrop-filter: blur(16px) saturate(150%);
    pointer-events: auto !important;
}}
.collab-sug-pop[hidden] {{ display: none !important; }}
.collab-sug-pop__head {{
    display: flex; align-items: center; gap: 9px; margin-bottom: 10px;
    padding-bottom: 9px; border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}}
.collab-sug-pop__head-av, .collab-sug-pop__alt-av {{
    width: 28px; height: 28px; border-radius: 999px; flex-shrink: 0;
    display: inline-flex; align-items: center; justify-content: center;
    font-size: 10px; font-weight: 700; color: #141416;
}}
.collab-sug-pop__head-title {{
    font-size: 13px; font-weight: 600; color: #f0f0f2; line-height: 1.3;
}}
.collab-sug-pop__lbl {{
    margin: 0 0 6px; font-size: 10px; font-weight: 600;
    letter-spacing: 0.04em; text-transform: uppercase; color: rgba(148, 151, 158, 0.88);
}}
.collab-sug-pop__lbl--alt {{ margin-top: 10px; }}
.collab-sug-pop__why {{
    margin: 0 0 4px; padding-left: 16px; color: rgba(212, 212, 216, 0.88);
    font-size: 11px; line-height: 1.45;
}}
.collab-sug-pop__why li {{ margin-bottom: 4px; }}
.collab-sug-pop__empty {{
    margin: 0; font-size: 11px; color: rgba(148, 151, 158, 0.7); list-style: none;
}}
.collab-sug-pop__alts {{ display: flex; flex-direction: column; gap: 5px; margin-bottom: 10px; }}
.collab-sug-pop__alt {{
    display: flex; align-items: center; gap: 8px;
    font-size: 12px; color: rgba(212, 212, 216, 0.92);
    padding: 4px 6px; border-radius: 6px;
    background: rgba(255, 255, 255, 0.03);
}}
.collab-sug-pop__actions {{
    display: flex; align-items: center; gap: 8px;
    padding-top: 9px; border-top: 1px solid rgba(255, 255, 255, 0.08);
}}
.collab-sug-pop__accept {{
    flex: 1; padding: 7px 10px; border-radius: 7px; cursor: pointer;
    border: 1px solid rgba(115, 191, 105, 0.45);
    background: rgba(115, 191, 105, 0.14);
    color: #d8f0d5; font-size: 11px; font-weight: 600;
    font-family: inherit;
}}
.collab-sug-pop__accept:hover {{ background: rgba(115, 191, 105, 0.22); }}
.collab-sug-pop__dislike {{
    width: 34px; height: 34px; flex-shrink: 0; padding: 0; cursor: pointer;
    display: inline-flex; align-items: center; justify-content: center;
    border-radius: 7px; border: 1px solid rgba(148, 151, 158, 0.35);
    background: rgba(255, 255, 255, 0.03); color: rgba(148, 151, 158, 0.85);
}}
.collab-sug-pop__dislike:hover {{
    border-color: rgba(255, 120, 120, 0.45); color: #ffb4b4;
    background: rgba(255, 80, 80, 0.08);
}}
.collab-pill {{
    display: inline-flex; align-items: center; gap: 6px;
    padding: 3px 9px 3px 4px; border-radius: 999px;
    font-size: 12px; font-weight: 500;
}}
.collab-pill--assignee {{
    color: #e8e8ea;
    border: 1px dashed color-mix(in srgb, var(--pill-accent, #b794f4) 55%, transparent);
    background: rgba(255, 255, 255, 0.02);
}}
.collab-pill--neutral {{
    color: rgba(212, 212, 216, 0.92);
    padding: 3px 9px;
    border: 1px dashed rgba(148, 151, 158, 0.42);
    background: transparent;
}}
.collab-pill--neutral.collab-pill--applied {{
    border-style: solid;
    border-color: rgba(148, 151, 158, 0.52);
    background: rgba(255, 255, 255, 0.03);
}}
.collab-pill__avatar {{
    width: 18px; height: 18px; border-radius: 999px; flex-shrink: 0;
    display: inline-flex; align-items: center; justify-content: center;
    font-size: 8px; font-weight: 700; color: #141416;
}}
.collab-pill__check {{ font-size: 11px; color: rgba(148, 151, 158, 0.85); margin-left: 4px; font-weight: 600; }}
.collab-muted {{ font-size: 11px; color: rgba(148, 151, 158, 0.65); }}
.collab-rel-row {{ display: flex; align-items: center; gap: 8px; min-width: 0; padding: 1px 0; }}
.collab-rel-id {{
    flex-shrink: 0; font-size: 11px; font-family: ui-monospace, monospace;
    color: rgba(148, 151, 158, 0.78);
}}
.collab-rel-title {{
    font-size: 12px; color: #e4e5e7; white-space: nowrap;
    overflow: hidden; text-overflow: ellipsis;
}}
.collab-status {{
    flex-shrink: 0; width: 14px; height: 14px; border-radius: 999px;
    border: 1.5px solid rgba(148, 151, 158, 0.55); box-sizing: border-box;
}}
.collab-status--progress {{
    border-color: #f59e0b;
    background: linear-gradient(90deg, #f59e0b 50%, transparent 50%);
}}
.collab-status--done {{ border-color: #6366f1; background: #6366f1; }}
.collab-status--todo {{ border-color: rgba(148, 151, 158, 0.5); background: transparent; }}

.collab-resp {{
    margin: 0; padding: 0; border: none; background: transparent;
}}
section[data-testid="stSidebar"] [data-testid="stVerticalBlock"]:has(.collab-resp-box):not(
    :has([data-testid="stVerticalBlock"]:has(.collab-resp-box))
) {{
    margin-top: 8px !important;
    padding: 12px 13px !important;
    border-radius: 10px !important;
    border: 1px dashed rgba(183, 148, 244, 0.2) !important;
    background: rgba(26, 31, 46, 0.4) !important;
    gap: 0.55rem !important;
}}
section[data-testid="stSidebar"] [data-testid="stVerticalBlock"]:has(.collab-resp-box):not(
    :has([data-testid="stVerticalBlock"]:has(.collab-resp-box))
) > div {{
    gap: 0.55rem !important;
}}
.collab-resp__lbl {{
    margin: 0 0 8px; font-size: 9px; font-weight: 700;
    letter-spacing: 0.08em; text-transform: uppercase; color: #94979e;
}}
.collab-resp__row {{ display: flex; align-items: center; gap: 9px; }}
.collab-resp__avatar {{
    width: 28px; height: 28px; border-radius: 999px;
    display: flex; align-items: center; justify-content: center;
    font-size: 10px; font-weight: 700; color: #141416;
    background: linear-gradient(145deg, #b794f4, #805ad5);
}}
.collab-resp__name {{ margin: 0; font-size: 12px; font-weight: 600; color: #ececec; }}
.collab-resp__sub {{ margin: 2px 0 0; font-size: 10px; color: #94979e; }}
.collab-resp__next {{ margin: 8px 0 0; font-size: 10px; color: rgba(148, 151, 158, 0.85); }}

section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {{
    gap: 0.65rem !important;
}}
section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] > div {{
    gap: 0.65rem !important;
}}

/* Inbox — zona oculta de sync Streamlit (jump) */
section[data-testid="stSidebar"] [data-testid="stVerticalBlock"]:has(.collab-inbox-sync-zone):not(
    :has([data-testid="stVerticalBlock"]:has(.collab-inbox-sync-zone))
) {{
    position: absolute !important;
    width: 1px !important;
    height: 1px !important;
    padding: 0 !important;
    margin: -1px !important;
    overflow: hidden !important;
    clip: rect(0, 0, 0, 0) !important;
    white-space: nowrap !important;
    border: 0 !important;
    opacity: 0 !important;
    pointer-events: none !important;
}}
section[data-testid="stSidebar"] .collab-inbox-sync-zone {{
    display: none !important;
}}
section[data-testid="stSidebar"] [class*="st-key-collab_jump"] {{
    position: absolute !important;
    width: 1px !important;
    height: 1px !important;
    padding: 0 !important;
    margin: -1px !important;
    overflow: hidden !important;
    clip: rect(0, 0, 0, 0) !important;
    opacity: 0 !important;
    pointer-events: none !important;
    border: 0 !important;
}}
.collab-inbox-stack__nav {{
    display: none !important;
}}

/* CTA — abaixo das sugestões de triagem */
section[data-testid="stSidebar"] [data-testid="element-container"]:has(.collab-cta-anchor) {{
    display: none !important;
}}
section[data-testid="stSidebar"] [data-testid="element-container"]:has(.collab-intel) + [data-testid="element-container"]:has(.collab-cta-anchor) + [data-testid="element-container"] [data-testid="stButton"] button,
section[data-testid="stSidebar"] [data-testid="element-container"]:has(.collab-cta-anchor) + [data-testid="element-container"] [data-testid="stButton"] button {{
    margin: 0 0 12px !important;
    min-height: 2.35rem !important;
    font-size: 11px !important;
    font-weight: 600 !important;
    border-radius: 9px !important;
    border: 1px solid rgba(115, 191, 105, 0.45) !important;
    background: rgba(115, 191, 105, 0.12) !important;
    color: #d8f0d5 !important;
    box-shadow: none !important;
}}
section[data-testid="stSidebar"] [data-testid="element-container"]:has(.collab-intel) + [data-testid="element-container"]:has(.collab-cta-anchor) + [data-testid="element-container"] [data-testid="stButton"] button:hover,
section[data-testid="stSidebar"] [data-testid="element-container"]:has(.collab-cta-anchor) + [data-testid="element-container"] [data-testid="stButton"] button:hover {{
    border-color: rgba(115, 191, 105, 0.65) !important;
    background: rgba(115, 191, 105, 0.2) !important;
    color: #ecf7ea !important;
}}

section[data-testid="stSidebar"] [data-testid="stButton"] button {{
    font-size: 10px !important; padding: 0.35rem 0.55rem !important; min-height: 1.85rem !important;
}}
section[data-testid="stSidebar"] [data-testid="baseButton-primary"] {{
    background: rgba(183, 148, 244, 0.18) !important;
    border-color: rgba(183, 148, 244, 0.4) !important;
    color: #ececec !important;
}}
</style>
        """,
        unsafe_allow_html=True,
    )


def inject_collaboration_intel_script() -> None:
    """Pop-ups de sugestão Triage Intelligence — clique na pill."""
    components.html(
        """
        <script>
        (function () {
"""
        + _js_app_window_block()
        + """

          if (!doc.getElementById("collab-fouc-guard")) {
            const guard = doc.createElement("style");
            guard.id = "collab-fouc-guard";
            guard.textContent = [
              'section[data-testid="stSidebar"] .collab-inbox-sync-zone{display:none!important;}',
              'section[data-testid="stSidebar"] [data-testid="stVerticalBlock"]:has(.collab-inbox-sync-zone):not(:has([data-testid="stVerticalBlock"]:has(.collab-inbox-sync-zone))){',
              "position:absolute!important;width:1px!important;height:1px!important;padding:0!important;margin:-1px!important;",
              "overflow:hidden!important;clip:rect(0,0,0,0)!important;opacity:0!important;pointer-events:none!important;border:0!important;",
              "}",
              'section[data-testid="stSidebar"] [class*="st-key-collab_jump"]{',
              "position:absolute!important;width:1px!important;height:1px!important;clip:rect(0,0,0,0)!important;opacity:0!important;pointer-events:none!important;",
              "}",
              ".collab-inbox-stack__nav{display:none!important;}",
              ".collab-inbox-stack__item:not(.is-active):not(.is-prev):not(.is-next){opacity:0!important;visibility:hidden!important;}",
            ].join("");
            (doc.head || doc.documentElement).appendChild(guard);
          }

          const VER = 7;
          if (win.__collabIntelVer !== VER) {
            win.__collabIntelBooted = false;
            ["collab-intel-boot-v1", "collab-intel-boot-v2", "collab-intel-boot-v3", "collab-intel-boot-v4", "collab-intel-boot-v5", "collab-intel-boot-v6", "collab-intel-boot-v7"].forEach(function (id) {
              const el = doc.getElementById(id);
              if (el) el.remove();
            });
            doc.querySelectorAll("body > .collab-sug-pop").forEach(function (el) {
              el.remove();
            });
            const portal = doc.getElementById("collab-sug-portal");
            if (portal) portal.remove();
            win.__collabIntelVer = VER;
          }

          if (doc.getElementById("collab-intel-boot-v7")) {
            if (win.__collabIntelScan) win.__collabIntelScan();
            else if (win.__collabInboxInit) win.__collabInboxInit();
            return;
          }

          const boot = doc.createElement("script");
          boot.id = "collab-intel-boot-v7";
          boot.textContent = `
(function () {
  if (window.__collabIntelBooted) return;
  window.__collabIntelBooted = true;

  let openPop = null;
  let openTrigger = null;
  let suppressCloseUntil = 0;

  function storageKey(issue, sugId) {
    return "collab-sug:" + issue + ":" + sugId;
  }

  function restorePopHome(pop) {
    if (!pop) return;
    const wrapId = pop.getAttribute("data-origin-wrap");
    const wrap = wrapId ? document.getElementById(wrapId) : null;
    if (wrap && pop.parentElement !== wrap) wrap.appendChild(pop);
    pop.hidden = true;
    pop.style.visibility = "";
    pop.style.position = "";
    pop.style.left = "";
    pop.style.top = "";
    pop.style.zIndex = "";
    pop.style.width = "";
    pop.style.maxWidth = "";
    pop.style.pointerEvents = "";
  }

  function restoreFeedback(root) {
    if (!root) return;
    const issue = root.getAttribute("data-issue") || "";
    root.querySelectorAll(".collab-sug-trigger").forEach(function (btn) {
      const sugId = btn.getAttribute("data-sug-id") || "";
      const state = localStorage.getItem(storageKey(issue, sugId));
      btn.classList.toggle("is-accepted", state === "accepted");
      btn.classList.toggle("is-disliked", state === "disliked");
    });
  }

  function bindPopGuards(pop) {
    if (pop.__collabBound) return;
    pop.__collabBound = true;
    ["mousedown", "click", "touchstart"].forEach(function (evt) {
      pop.addEventListener(evt, function (e) {
        e.stopPropagation();
      });
    });
  }

  function positionPop(trigger, pop) {
    const r = trigger.getBoundingClientRect();
    const vw = window.innerWidth;
    const vh = window.innerHeight;
    const margin = 8;
    pop.style.position = "fixed";
    pop.style.zIndex = "999999";
    pop.style.pointerEvents = "auto";
    pop.style.visibility = "hidden";
    pop.hidden = false;
    pop.style.width = "min(292px, " + Math.max(200, vw - margin * 2) + "px)";
    pop.style.maxWidth = "calc(100vw - " + (margin * 2) + "px)";
    const w = pop.offsetWidth;
    const h = pop.offsetHeight;
    let left = r.left;
    let top = r.bottom + 6;
    if (left + w > vw - margin) left = vw - w - margin;
    if (left < margin) left = margin;
    if (top + h > vh - margin) top = Math.max(margin, r.top - h - 6);
    pop.style.left = left + "px";
    pop.style.top = top + "px";
    pop.style.visibility = "visible";
  }

  function closePop() {
    if (Date.now() < suppressCloseUntil) return;
    if (openPop) restorePopHome(openPop);
    if (openTrigger) {
      openTrigger.classList.remove("is-open");
      openTrigger.setAttribute("aria-expanded", "false");
    }
    openPop = null;
    openTrigger = null;
  }

  function openForTrigger(trigger) {
    const wrap = trigger.closest(".collab-sug-wrap");
    if (!wrap) return;
    const pop = wrap.querySelector(".collab-sug-pop");
    if (!pop) return;
    if (openTrigger === trigger && openPop && !openPop.hidden) {
      closePop();
      return;
    }
    closePop();
    if (!wrap.id) {
      const issue = trigger.getAttribute("data-issue") || "issue";
      const sugKey = trigger.getAttribute("data-sug-id") || "x";
      wrap.id = "collab-sug-wrap-" + issue + "-" + sugKey;
    }
    pop.setAttribute("data-origin-wrap", wrap.id);
    bindPopGuards(pop);
    openTrigger = trigger;
    openPop = pop;
    trigger.classList.add("is-open");
    trigger.setAttribute("aria-expanded", "true");
    document.body.appendChild(pop);
    positionPop(trigger, pop);
    suppressCloseUntil = Date.now() + 180;
  }

  function applyFeedback(state) {
    if (!openTrigger) return;
    const issue = openTrigger.getAttribute("data-issue") || "";
    const sugId = openTrigger.getAttribute("data-sug-id") || "";
    localStorage.setItem(storageKey(issue, sugId), state);
    openTrigger.classList.toggle("is-accepted", state === "accepted");
    openTrigger.classList.toggle("is-disliked", state === "disliked");
  }

  document.addEventListener("mousedown", function (e) {
    if (e.target.closest(".collab-sug-pop__accept")) {
      e.preventDefault();
      e.stopPropagation();
      applyFeedback("accepted");
      suppressCloseUntil = 0;
      closePop();
      return;
    }
    if (e.target.closest(".collab-sug-pop__dislike")) {
      e.preventDefault();
      e.stopPropagation();
      applyFeedback("disliked");
      suppressCloseUntil = 0;
      closePop();
      return;
    }
    const trigger = e.target.closest(".collab-sug-trigger");
    if (trigger) {
      e.preventDefault();
      e.stopPropagation();
      openForTrigger(trigger);
      return;
    }
    if (openPop && !e.target.closest(".collab-sug-pop")) {
      suppressCloseUntil = 0;
      closePop();
    }
  }, true);

  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") {
      suppressCloseUntil = 0;
      closePop();
    }
  });

  window.addEventListener("resize", function () {
    if (openPop && openTrigger) positionPop(openTrigger, openPop);
  });

  function syncInboxIndex(target) {
    const sidebar = document.querySelector('section[data-testid="stSidebar"]');
    if (!sidebar) return;
    const zone = sidebar.querySelector(".collab-inbox-sync-zone");
    if (!zone) return;
    const block = zone.closest('[data-testid="stVerticalBlock"]');
    const buttons = block && block.querySelectorAll('[data-testid="stButton"] button');
    const btn = buttons && buttons[target];
    if (btn) btn.click();
  }

  function hideInboxSyncZone() {
    document.querySelectorAll(".collab-inbox-sync-zone").forEach(function (zone) {
      const block = zone.closest('[data-testid="stVerticalBlock"]');
      if (!block || block.dataset.syncHidden === "1") return;
      block.dataset.syncHidden = "1";
      block.style.setProperty("position", "absolute", "important");
      block.style.setProperty("width", "1px", "important");
      block.style.setProperty("height", "1px", "important");
      block.style.setProperty("overflow", "hidden", "important");
      block.style.setProperty("opacity", "0", "important");
      block.style.setProperty("pointer-events", "none", "important");
    });
  }

  function initInboxStack() {
    hideInboxSyncZone();
    document.querySelectorAll(".collab-inbox-stack").forEach(function (stack) {
      if (stack.dataset.bound === "1") return;
      stack.dataset.bound = "1";

      const items = Array.from(stack.querySelectorAll(".collab-inbox-stack__item"));
      const dots = Array.from(stack.querySelectorAll(".collab-inbox-stack__dot"));
      const stage = stack.querySelector(".collab-inbox-stack__stage");
      const count = items.length;
      if (!count || !stage) return;

      stack.querySelectorAll(".collab-inbox-stack__nav").forEach(function (el) {
        el.remove();
      });
      stack.classList.add("is-ready");

      let active = parseInt(stack.dataset.active || "0", 10);
      let animating = false;
      let dragging = false;
      let dragAxis = null;
      let dragStartX = 0;
      let dragStartY = 0;
      let dragX = 0;
      let dragY = 0;
      let dragPointerId = null;
      const duration = 480;
      const ROT_FACTOR = 20;

      function relIndex(i) {
        let rel = i - active;
        if (rel > count / 2) rel -= count;
        if (rel < -count / 2) rel += count;
        return rel;
      }

      function activeFace() {
        const el = items[active];
        return el ? el.querySelector(".collab-inbox-stack__face") : null;
      }

      function clearDragStyles() {
        items.forEach(function (el) {
          const face = el.querySelector(".collab-inbox-stack__face");
          if (!face) return;
          face.style.removeProperty("transform");
          face.style.removeProperty("transition");
        });
      }

      function layout() {
        items.forEach(function (el, i) {
          const rel = relIndex(i);
          el.classList.remove("is-active", "is-prev", "is-next", "is-far");
          if (rel === 0) el.classList.add("is-active");
          else if (rel === -1) el.classList.add("is-prev");
          else if (rel === 1) el.classList.add("is-next");
          else el.classList.add("is-far");
        });
        dots.forEach(function (dot, i) {
          dot.classList.toggle("is-active", i === active);
        });
        stack.dataset.active = String(active);
      }

      function applyDragVisual() {
        const face = activeFace();
        if (!face) return;
        face.style.transition = "none";
        face.style.transform =
          "translate3d(" + dragX + "px, " + dragY + "px, 0) rotate(" + (dragX / ROT_FACTOR) + "deg)";
      }

      function clearMotion() {
        items.forEach(function (el) {
          el.classList.remove("is-exit-left", "is-exit-right", "is-enter-left", "is-enter-right");
        });
      }

      function goTo(target, sync) {
        if (animating || target === active || target < 0 || target >= count) return;
        animating = true;
        clearDragStyles();
        const old = active;
        const dir = ((target - old + count) % count) <= count / 2 ? 1 : -1;
        const outgoing = items[old];
        const incoming = items[target];

        clearMotion();
        outgoing.classList.add(dir > 0 ? "is-exit-left" : "is-exit-right");
        incoming.classList.add(dir > 0 ? "is-enter-right" : "is-enter-left");
        active = target;
        layout();

        window.setTimeout(function () {
          clearMotion();
          animating = false;
          if (sync !== false) syncInboxIndex(active);
        }, duration);
      }

      function step(delta) {
        goTo((active + delta + count) % count, true);
      }

      function finishDrag() {
        if (!dragging) return;
        dragging = false;
        dragAxis = null;
        stack.classList.remove("is-dragging");
        if (dragPointerId !== null && stage.releasePointerCapture) {
          try {
            stage.releasePointerCapture(dragPointerId);
          } catch (err) {}
        }
        dragPointerId = null;

        const width = stage.offsetWidth || 320;
        const threshold = Math.max(48, Math.min(72, width * 0.18));
        const dx = dragX;
        clearDragStyles();
        dragX = 0;
        dragY = 0;

        if (Math.abs(dx) > threshold) {
          step(dx < 0 ? 1 : -1);
        }
      }

      if (!stack.dataset.dotsBound) {
        stack.dataset.dotsBound = "1";
        stack.addEventListener("click", function (e) {
          const dot = e.target.closest(".collab-inbox-stack__dot");
          if (!dot || !stack.contains(dot)) return;
          e.preventDefault();
          e.stopPropagation();
          goTo(parseInt(dot.dataset.index || "0", 10), true);
        });
      }

      if (!stage.dataset.dragBound) {
        stage.dataset.dragBound = "1";

        stage.addEventListener("pointerdown", function (e) {
          if (animating || dragging) return;
          if (e.button !== undefined && e.button !== 0) return;
          if (e.target.closest(".collab-inbox-stack__nav")) return;
          if (e.target.closest(".collab-inbox-stack__dot")) return;
          const face = e.target.closest(".collab-inbox-stack__face");
          const activeEl = items[active];
          if (!face || !activeEl || !activeEl.contains(face)) return;

          dragging = true;
          dragAxis = null;
          dragStartX = e.clientX;
          dragStartY = e.clientY;
          dragX = 0;
          dragY = 0;
          dragPointerId = e.pointerId;
          stack.classList.add("is-dragging");
          if (stage.setPointerCapture) {
            try {
              stage.setPointerCapture(e.pointerId);
            } catch (err) {}
          }
        });

        stage.addEventListener("pointermove", function (e) {
          if (!dragging) return;
          dragX = e.clientX - dragStartX;
          dragY = e.clientY - dragStartY;
          const dist = Math.hypot(dragX, dragY);
          if (!dragAxis && dist > 10) {
            if (Math.abs(dragY) > Math.abs(dragX) * 1.2) {
              dragging = false;
              stack.classList.remove("is-dragging");
              clearDragStyles();
              dragX = 0;
              dragY = 0;
              dragAxis = "vertical";
              if (dragPointerId !== null && stage.releasePointerCapture) {
                try {
                  stage.releasePointerCapture(dragPointerId);
                } catch (err) {}
              }
              dragPointerId = null;
              return;
            }
            dragAxis = "horizontal";
          }
          if (dragAxis !== "horizontal") return;
          e.preventDefault();
          applyDragVisual();
        }, { passive: false });

        stage.addEventListener("pointerup", finishDrag);
        stage.addEventListener("pointercancel", finishDrag);
      }

      layout();
    });
  }

  function scanIntel() {
    document.querySelectorAll(".collab-intel").forEach(restoreFeedback);
    initInboxStack();
  }

  window.__collabIntelScan = scanIntel;
  window.__collabInboxInit = initInboxStack;
  scanIntel();

  let scanTimer = null;
  const sidebar = document.querySelector('section[data-testid="stSidebar"]');
  if (sidebar && window.MutationObserver) {
    const obs = new MutationObserver(function () {
      if (scanTimer) clearTimeout(scanTimer);
      scanTimer = setTimeout(scanIntel, 120);
    });
    obs.observe(sidebar, { childList: true, subtree: true });
  }
})();
          `;
          doc.head.appendChild(boot);
        })();
        </script>
        """,
        height=0,
        scrolling=False,
    )


def render_fin_dock(D: dict, nav_idx: int) -> None:
    """Dock Fin-style — HTML fixo no documento (insp. fin.ai)."""
    mod = NAV_MODULES[nav_idx]
    open_dock = bool(st.session_state.get("fin_dock_open", False))
    messages = st.session_state.get("agent_messages", [])
    user_turns = sum(1 for m in messages if m.get("role") == "user")
    is_fresh = user_turns == 0
    welcome = _agent_welcome(nav_idx)

    menu_sections = [
        {
            "label": "Briefings",
            "items": [
                {"q": "Daily Brief", "title": "Daily Brief — snapshot do dia"},
                {"q": "Weekly Recap", "title": "Weekly Recap — tendências da semana"},
            ],
        },
        {
            "label": "Ações rápidas",
            "items": [
                {"q": "Resumo do módulo", "title": f"Resumo do módulo em {mod['short']}"},
                {"q": "KPIs principais", "title": "Quais são os KPIs principais?"},
                {"q": "Alertas críticos", "title": "Mostrar alertas críticos"},
                {"q": "Escalar humano", "title": "Escalar para equipa humana"},
            ],
        },
    ]

    intro_html = _build_fin_intro_html(welcome, menu_sections)
    chat_html = _build_fin_chat_html(messages)
    avatar_html = _twin_orbit_icon_html(24)

    suggest_chips = [
        item
        for section in menu_sections
        for item in section["items"]
    ]
    chips_html = "".join(
        f'<button type="button" class="fin-suggest-bubble fin-suggest-bubble--compact" '
        f'data-fin-q="{html.escape(item["q"])}">{html.escape(item["title"])}</button>'
        for item in suggest_chips
    )

    payload = {
        "open": open_dock,
        "fresh": is_fresh,
        "module": mod["short"],
        "title": mod["title"],
        "placeholder": f"Pergunte ao Ops Apex sobre {mod['short']}…",
        "introHtml": intro_html,
        "chatHtml": chat_html,
        "chipsHtml": chips_html,
        "avatarHtml": avatar_html,
    }
    payload_json = json.dumps(payload, ensure_ascii=False)
    _ensure_fin_metal_fx_static()
    metal_fx_js = json.dumps(_fin_metal_fx_js())

    components.html(
        """
        <script>
        (function () {
"""
        + _js_app_window_block()
        + _js_static_url_helpers()
        + """

          const METAL_FX_VER = 6;
          if (win.__finMetalFxVer !== METAL_FX_VER) {
            const oldMetal = doc.getElementById("fin-metal-fx-engine");
            if (oldMetal) oldMetal.remove();
            delete win.FinMetalFx;
            win.__finMetalFxVer = METAL_FX_VER;
          }
          function finStaticUrl(file) {
            return __staticUrlCandidates(file);
          }
          function injectMetalInline() {
            if (doc.getElementById("fin-metal-fx-engine") || win.FinMetalFx) return;
            const metalBoot = doc.createElement("script");
            metalBoot.id = "fin-metal-fx-engine";
            metalBoot.textContent = """
        + metal_fx_js
        + """;
            doc.head.appendChild(metalBoot);
          }
          function loadMetalFx() {
            if (doc.getElementById("fin-metal-fx-engine") || win.FinMetalFx) return;
            const urls = finStaticUrl("fin_metal_fx.js");
            let idx = 0;
            function tryNext() {
              if (win.FinMetalFx || idx >= urls.length) {
                if (!win.FinMetalFx) injectMetalInline();
                return;
              }
              const s = doc.createElement("script");
              s.id = "fin-metal-fx-engine";
              s.src = urls[idx++];
              s.onload = function () { win.__finMetalFxVer = METAL_FX_VER; };
              s.onerror = function () { s.remove(); tryNext(); };
              doc.head.appendChild(s);
            }
            tryNext();
          }
          try { loadMetalFx(); } catch (e) { try { injectMetalInline(); } catch (e2) {} }

          win.__empresaXFinPayload = """
        + payload_json
        + """;
          if (win.__empresaXFinPayload) {
            delete win.__empresaXFinPayload.loading;
            delete win.__empresaXFinPayload.pendingText;
          }

          function finBridgeSend(action, text) {
            try {
              const marker = doc.querySelector(".fin-bridge-marker");
              if (!marker) return false;
              const block = marker.closest('[data-testid="stForm"]')
                || marker.closest("form")
                || marker.closest('[data-testid="stVerticalBlock"]');
              if (!block) return false;
              const input = block.querySelector('[data-testid="stTextInput"] input')
                || block.querySelector('input[type="text"]');
              const btn = block.querySelector('[data-testid="stFormSubmitButton"] button')
                || block.querySelector('[data-testid="stBaseButton-primary"] button')
                || block.querySelector('button[kind="primaryFormSubmit"]')
                || block.querySelector('button[type="submit"]');
              if (!input || !btn) return false;
              const setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, "value").set;
              setter.call(input, JSON.stringify({ action: action, text: text || "" }));
              input.dispatchEvent(new Event("input", { bubbles: true }));
              input.dispatchEvent(new Event("change", { bubbles: true }));
              btn.click();
              return true;
            } catch (e) {
              return false;
            }
          }
          win.__empresaXFinSoftSend = finBridgeSend;

          const FIN_VER = 20;
          if (win.__empresaXFinVersion !== FIN_VER) {
            win.__empresaXFinBooted = false;
            win.__empresaXFinRefresh = null;
            ["empresa-x-fin-boot", "empresa-x-fin-dock", "empresa-x-fin-styles"].forEach(function (id) {
              const el = doc.getElementById(id);
              if (el) el.remove();
            });
            win.__empresaXFinVersion = FIN_VER;
          }

          if (win.__empresaXFinRefresh && doc.getElementById("empresa-x-fin-boot")) {
            win.__empresaXFinRefresh();
            return;
          }

          if (!doc.getElementById("empresa-x-fin-boot")) {
            const boot = doc.createElement("script");
            boot.id = "empresa-x-fin-boot";
            boot.textContent = `
(function () {
  if (window.__empresaXFinBooted) {
    if (window.__empresaXFinRefresh) window.__empresaXFinRefresh();
    return;
  }
  window.__empresaXFinBooted = true;

  function payload() {
    return window.__empresaXFinPayload || {};
  }

  function finSoftSend(action, text) {
    const send = window.__empresaXFinSoftSend;
    return send ? send(action, text) : false;
  }

  function failLoading() {
    const p = payload();
    if (!p.loading) return;
    delete p.loading;
    delete p.pendingText;
    window.__empresaXFinPayload = p;
    window.__empresaXFinRefresh();
  }

  function readOpen(p) {
    try {
      const stored = sessionStorage.getItem("fin_dock_open");
      if (stored === "1") return true;
      if (stored === "0") return false;
    } catch (e) { /* ignore */ }
    return !!p.open;
  }

  function setOpen(isOpen) {
    try { sessionStorage.setItem("fin_dock_open", isOpen ? "1" : "0"); } catch (e) { /* ignore */ }
    const p = payload();
    p.open = isOpen;
    window.__empresaXFinPayload = p;
    window.__empresaXFinRefresh();
  }

  function sendQuery(text) {
    try { sessionStorage.setItem("fin_dock_open", "1"); } catch (e) { /* ignore */ }
    const p = payload();
    p.open = true;
    p.fresh = false;
    p.loading = true;
    p.pendingText = text;
    window.__empresaXFinPayload = p;
    window.__empresaXFinRefresh();
    if (!finSoftSend("q", text)) failLoading();
  }

  function sendMessage(text) {
    try { sessionStorage.setItem("fin_dock_open", "1"); } catch (e) { /* ignore */ }
    const p = payload();
    p.open = true;
    p.fresh = false;
    p.loading = true;
    p.pendingText = text;
    window.__empresaXFinPayload = p;
    window.__empresaXFinRefresh();
    if (!finSoftSend("msg", text)) failLoading();
  }

  function mainContentBox() {
    const main = document.querySelector('section[data-testid="stMain"]');
    if (main) {
      const r = main.getBoundingClientRect();
      if (r.width > 80) return { left: r.left, width: r.width };
    }
    const sidebar = document.querySelector('section[data-testid="stSidebar"]');
    const vw = window.visualViewport ? window.visualViewport.width : window.innerWidth;
    const vLeft = window.visualViewport ? window.visualViewport.offsetLeft : 0;
    if (sidebar) {
      const sr = sidebar.getBoundingClientRect();
      const left = Math.max(vLeft, sr.right);
      return { left: left, width: Math.max(200, vw - (left - vLeft)) };
    }
    return { left: vLeft, width: vw };
  }

  function positionDock(root) {
    const p = payload();
    p.open = readOpen(p);
    const box = mainContentBox();
    const maxW = p.open ? 420 : 460;
    const w = Math.min(maxW, Math.max(280, box.width - 40));
    root.style.width = w + "px";
    root.style.left = (box.left + (box.width - w) * 0.5) + "px";
    root.style.right = "auto";
    root.style.transform = "none";
  }

  let root = document.getElementById("empresa-x-fin-dock");
  if (!root) {
    root = document.createElement("div");
    root.id = "empresa-x-fin-dock";
    document.body.appendChild(root);

    root.addEventListener("click", function (e) {
      const pill = e.target.closest(".fin-dock__pill");
      if (pill) {
        e.preventDefault();
        e.stopPropagation();
        setOpen(true);
        return;
      }
      const closeBtn = e.target.closest(".fin-dock__close");
      if (closeBtn) {
        e.preventDefault();
        e.stopPropagation();
        setOpen(false);
        return;
      }
      if (e.target.closest(".fin-dock__backdrop")) {
        e.preventDefault();
        setOpen(false);
        return;
      }
      const action = e.target.closest("[data-fin-q]");
      if (action) {
        e.preventDefault();
        e.stopPropagation();
        sendQuery(action.getAttribute("data-fin-q"));
      }
    });

    root.addEventListener("submit", function (e) {
      const form = e.target.closest(".fin-dock__form");
      if (!form) return;
      e.preventDefault();
      const input = form.querySelector(".fin-dock__input");
      const val = input && input.value ? input.value.trim() : "";
      if (!val) return;
      if (input) input.value = "";
      sendMessage(val);
    });
  }

  if (!document.getElementById("empresa-x-fin-styles")) {
    const style = document.createElement("style");
    style.id = "empresa-x-fin-styles";
    style.textContent = [
      "#empresa-x-fin-dock{position:fixed;bottom:20px;z-index:99995;font-family:Inter,system-ui,sans-serif;box-sizing:border-box;pointer-events:auto;}",
      "#empresa-x-fin-dock.is-open{bottom:24px;}",
      "#empresa-x-fin-dock .fin-dock__backdrop{position:fixed;inset:0;background:rgba(4,2,10,0.48);backdrop-filter:blur(4px);z-index:-1;animation:finFadeIn .28s ease both;}",
      "@keyframes finFadeIn{from{opacity:0}to{opacity:1}}",
      "@keyframes finDockIn{from{opacity:0;transform:translateY(14px) scale(0.98)}to{opacity:1;transform:translateY(0) scale(1)}}",
      "#empresa-x-fin-dock .fin-dock__pill{display:flex;align-items:center;gap:10px;width:100%;height:50px;padding:0 16px 0 12px;",
      "border-radius:999px;border:1px solid rgba(255,255,255,0.14);",
      "background:rgba(255,255,255,0.06);backdrop-filter:blur(20px) saturate(1.35);-webkit-backdrop-filter:blur(20px) saturate(1.35);",
      "color:rgba(248,250,252,0.94);font-size:13px;font-weight:500;cursor:pointer;",
      "box-shadow:0 8px 28px rgba(0,0,0,0.22),inset 0 1px 0 rgba(255,255,255,0.14);transition:transform .2s ease,background .2s ease;}",
      "#empresa-x-fin-dock .fin-dock__pill:hover{transform:translateY(-1px);background:rgba(255,255,255,0.09);color:#fff;}",
      "#empresa-x-fin-dock .fin-metal-wrap{position:relative;display:inline-flex;vertical-align:top;",
      "border-radius:var(--fin-metal-r,50%);isolation:isolate;}",
      "#empresa-x-fin-dock .fin-metal-canvas{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;",
      "z-index:2;border-radius:inherit;}",
      "#empresa-x-fin-dock .fin-metal-inner{position:relative;z-index:1;display:flex;align-items:center;justify-content:center;",
      "padding:3px;box-sizing:border-box;border-radius:inherit;}",
      "#empresa-x-fin-dock .fin-metal-wrap--circle{width:46px;height:46px;flex-shrink:0;border-radius:50%;}",
      "#empresa-x-fin-dock .fin-metal-wrap--circle .fin-metal-inner{width:100%;height:100%;padding:3px;}",
      "#empresa-x-fin-dock .fin-dock__panel{display:flex;flex-direction:column;max-height:min(620px,calc(100vh - 88px));",
      "border-radius:20px;border:1px solid rgba(183,148,244,0.2);background:rgba(14,10,22,0.98);",
      "backdrop-filter:blur(24px);box-shadow:0 28px 72px rgba(0,0,0,0.52);overflow:hidden;",
      "animation:finDockIn .34s cubic-bezier(0.22,1,0.36,1) both;transform-origin:bottom center;}",
      "#empresa-x-fin-dock .fin-dock__head{display:flex;align-items:center;justify-content:flex-end;padding:10px 12px 0;}",
      "#empresa-x-fin-dock .fin-dock__close{width:28px;height:28px;border-radius:8px;border:1px solid rgba(183,148,244,0.2);",
      "background:rgba(26,20,38,0.85);color:rgba(255,255,255,0.72);cursor:pointer;font-size:16px;line-height:1;}",
      "#empresa-x-fin-dock .fin-dock__body{flex:1;overflow-y:auto;padding:12px 14px 8px;}",
      "#empresa-x-fin-dock .fin-msg-row{display:flex;gap:8px;margin:0 0 10px;align-items:flex-end;}",
      "#empresa-x-fin-dock .fin-msg-row--user{justify-content:flex-end;}",
      "#empresa-x-fin-dock .fin-avatar{flex-shrink:0;width:28px;height:28px;display:flex;align-items:center;justify-content:center;}",
      "#empresa-x-fin-dock .fin-msg{max-width:88%;padding:10px 12px;border-radius:16px;font-size:12px;line-height:1.5;}",
      "#empresa-x-fin-dock .fin-msg--bot{background:linear-gradient(135deg,rgba(232,180,168,0.16),rgba(212,175,120,0.12));",
      "color:#fce8e0;border:1px solid rgba(232,184,150,0.28);",
      "box-shadow:inset 0 1px 0 rgba(255,236,220,0.08);",
      "border-bottom-left-radius:6px;}",
      "#empresa-x-fin-dock .fin-msg--user{background:rgba(183,148,244,0.18);color:#f1f5f9;",
      "border:1px solid rgba(183,148,244,0.24);border-bottom-right-radius:6px;}",
      "#empresa-x-fin-dock .fin-msg--loading{opacity:0.78;font-style:italic;color:#f0ddd0;}",
      "#empresa-x-fin-dock .fin-suggest-group{margin:4px 0 12px 36px;}",
      "#empresa-x-fin-dock .fin-suggest-label{margin:0 0 6px;font-size:10px;font-weight:600;letter-spacing:0.06em;",
      "text-transform:uppercase;color:rgba(226,232,240,0.38);}",
      "#empresa-x-fin-dock .fin-suggest-list{display:flex;flex-direction:column;gap:6px;align-items:flex-start;}",
      "#empresa-x-fin-dock .fin-suggest-bubble{display:inline-flex;max-width:100%;padding:9px 12px;border-radius:16px;",
      "border:1px solid rgba(183,148,244,0.18);background:rgba(183,148,244,0.1);cursor:pointer;text-align:left;",
      "color:#e9d8fd !important;font-family:Inter,system-ui,sans-serif;font-size:12px;font-weight:500;",
      "appearance:none;-webkit-appearance:none;box-shadow:none;",
      "transition:background .16s ease,border-color .16s ease,transform .16s ease;",
      "animation:finBubbleIn .34s cubic-bezier(0.22,1,0.36,1) both;animation-delay:calc(var(--fin-i,0)*40ms);}",
      "@keyframes finBubbleIn{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:translateY(0)}}",
      "#empresa-x-fin-dock .fin-suggest-bubble:hover{background:rgba(183,148,244,0.18);border-color:rgba(183,148,244,0.34);transform:translateY(-1px);color:#f3e8ff !important;}",
      "#empresa-x-fin-dock .fin-suggest-bubble__text{font-size:12px;font-weight:500;color:#e9d8fd !important;line-height:1.35;}",
      "#empresa-x-fin-dock .fin-suggest-bubble--compact{padding:7px 11px;border-radius:999px;}",
      "#empresa-x-fin-dock .fin-dock__chips{display:flex;flex-wrap:wrap;gap:6px;padding:0 14px 6px;}",
      "#empresa-x-fin-dock .fin-dock__form{display:flex;gap:8px;align-items:center;padding:10px 12px 12px;",
      "border-top:1px solid rgba(255,255,255,0.06);background:rgba(8,6,14,0.55);}",
      "#empresa-x-fin-dock .fin-input-wrap{position:relative;flex:1;min-width:0;isolation:isolate;border-radius:999px;",
      "transition:transform .16s ease;}",
      "#empresa-x-fin-dock .fin-metal-reflection-layer{position:absolute;inset:-1px -5px -1px -1px;pointer-events:none;z-index:4;",
      "border-radius:inherit;overflow:hidden;}",
      "#empresa-x-fin-dock .fin-metal-reflection-layer canvas{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;}",
      "#empresa-x-fin-dock .fin-metal-reflection-fill{z-index:1;opacity:0;}",
      "#empresa-x-fin-dock .fin-metal-reflection-stroke{z-index:2;mix-blend-mode:plus-lighter;}",
      "#empresa-x-fin-dock .fin-dock__input{width:100%;height:40px;border-radius:999px;",
      "border:1px solid rgba(255,255,255,0.1);background:rgba(255,255,255,0.06);",
      "backdrop-filter:blur(16px) saturate(1.3);-webkit-backdrop-filter:blur(16px) saturate(1.3);",
      "color:#f8fafc !important;font-size:12px;font-weight:500;padding:0 16px;outline:none;position:relative;z-index:1;",
      "box-shadow:inset 0 1px 0 rgba(255,255,255,0.1);",
      "transition:transform .16s ease,background .16s ease,border-color .16s ease,box-shadow .16s ease;}",
      "#empresa-x-fin-dock .fin-dock__input::placeholder{color:rgba(248,250,252,0.55) !important;}",
      "#empresa-x-fin-dock .fin-input-wrap:hover .fin-dock__input{background:rgba(255,255,255,0.11);transform:translateY(-1px);}",
      "#empresa-x-fin-dock .fin-dock__input:focus{border-color:rgba(255,255,255,0.2);",
      "box-shadow:inset 0 1px 0 rgba(255,255,255,0.14),0 0 0 3px rgba(183,148,244,0.06);}",
      "#empresa-x-fin-dock .fin-dock__send{width:40px;height:40px;border-radius:50%;padding:0;",
      "border:1px solid rgba(255,255,255,0.14);cursor:pointer;",
      "background:rgba(255,255,255,0.07);backdrop-filter:blur(18px) saturate(1.35);-webkit-backdrop-filter:blur(18px) saturate(1.35);",
      "color:#f8fafc !important;font-size:15px;font-weight:700;line-height:1;",
      "display:inline-flex;align-items:center;justify-content:center;",
      "box-shadow:0 6px 20px rgba(0,0,0,0.2),inset 0 1px 0 rgba(255,255,255,0.14);",
      "transition:transform .16s ease,background .16s ease;}",
      "#empresa-x-fin-dock .fin-dock__send:hover{transform:translateY(-1px);background:rgba(255,255,255,0.11);}",
      ".fin-dmx{--dmx-cycle:1500ms;--dmx-speed:1;--dmx-opacity-base:0.16;--dmx-opacity-mid:0.42;--dmx-opacity-peak:1;",
      "--dmx-dot-fill:#d6bcfa;display:inline-flex;align-items:center;justify-content:center;color:#d6bcfa;}",
      ".fin-dmx .dmx-grid{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));grid-template-rows:repeat(5,minmax(0,1fr));width:100%;height:100%;}",
      ".fin-dmx .dmx-dot{border-radius:999px;display:block;background:var(--dmx-dot-fill,currentColor);width:var(--dmx-dot-size,3px);height:var(--dmx-dot-size,3px);}",
      ".fin-dmx .dmx-dot.dmx-inactive{opacity:0.12;}",
      ".fin-dmx .dmx-outer-snake{animation:dmx-ring-snake calc(var(--dmx-cycle)*var(--dmx-speed)) linear infinite;",
      "animation-delay:calc(var(--dmx-outer-order,0)*0.0625*var(--dmx-cycle)*var(--dmx-speed));}",
      ".fin-dmx .dmx-middle-snake{animation:dmx-ring-snake calc(var(--dmx-cycle)*var(--dmx-speed)) linear infinite;",
      "animation-delay:calc(var(--dmx-middle-order,0)*0.125*var(--dmx-cycle)*var(--dmx-speed));}",
      "@keyframes dmx-ring-snake{0%,100%{opacity:calc(0.5*var(--dmx-opacity-base))}10%{opacity:var(--dmx-opacity-peak)}",
      "20%{opacity:calc(0.45*var(--dmx-opacity-peak)+0.45*var(--dmx-opacity-mid)+0.1*var(--dmx-opacity-base))}",
      "30%{opacity:calc(0.2*var(--dmx-opacity-peak)+0.4*var(--dmx-opacity-mid)+0.4*var(--dmx-opacity-base))}",
      "40%{opacity:calc(0.875*var(--dmx-opacity-base))}}",
    ].join("");
    document.head.appendChild(style);
  }

  window.__empresaXFinRefresh = function () {
    const p = payload();
    p.open = readOpen(p);
    root.className = p.open ? "is-open" : "";
    if (window.FinMetalFx) { try { window.FinMetalFx.destroy(root); } catch (e) {} }
    if (p.open) {
      let bodyHtml = "";
      if (p.fresh && !p.loading) {
        bodyHtml = p.introHtml || "";
      } else {
        bodyHtml = p.chatHtml || "";
        if (p.loading && p.pendingText) {
          bodyHtml += [
            '<div class="fin-msg-row fin-msg-row--user"><div class="fin-msg fin-msg--user">',
            String(p.pendingText).replace(/</g, "&lt;").replace(/>/g, "&gt;"),
            "</div></div>",
            '<div class="fin-msg-row fin-msg-row--bot"><div class="fin-avatar">',
            p.avatarHtml || "",
            '</div><div class="fin-msg fin-msg--bot fin-msg--loading">A pensar…</div></div>',
          ].join("");
        }
        if (!p.fresh && !p.loading) {
          bodyHtml += '<div class="fin-dock__chips">' + (p.chipsHtml || "") + "</div>";
        }
      }
      root.innerHTML = [
        '<div class="fin-dock__backdrop"></div>',
        '<div class="fin-dock__panel">',
        '<div class="fin-dock__head"><button type="button" class="fin-dock__close" aria-label="Fechar">×</button></div>',
        '<div class="fin-dock__body">' + bodyHtml + "</div>",
        '<form class="fin-dock__form">',
        '<div class="fin-input-wrap" data-metal-reflect="thin">',
        '<input class="fin-dock__input" type="text" placeholder="Escreva a sua pergunta…" autocomplete="off" />',
        '</div>',
        '<div class="fin-metal-wrap fin-metal-wrap--circle" data-metal-variant="circle" data-metal-strength="0.58">',
        '<canvas class="fin-metal-canvas" aria-hidden="true"></canvas>',
        '<div class="fin-metal-inner">',
        '<button class="fin-dock__send" type="submit" aria-label="Enviar">↑</button>',
        '</div></div>',
        '</form>',
        "</div>",
      ].join("");
      root.querySelectorAll(".fin-suggest-bubble").forEach(function (btn, i) {
        btn.style.setProperty("--fin-i", String(i));
      });
      const input = root.querySelector(".fin-dock__input");
      if (input && !p.loading) setTimeout(function () { input.focus(); }, 120);
    } else {
      root.innerHTML = [
        '<button type="button" class="fin-dock__pill">',
        '<span class="fin-avatar fin-avatar--pill">', (p.avatarHtml || ""), "</span>",
        "<span>" + (p.placeholder || "Pergunte ao Ops Apex…") + "</span>",
        "</button>",
      ].join("");
    }
    if (root.parentElement !== document.body) document.body.appendChild(root);
    positionDock(root);
    const body = root.querySelector(".fin-dock__body");
    if (body) body.scrollTop = body.scrollHeight;
    if (window.FinMetalFx) {
      try { window.FinMetalFx.sync(root); } catch (e) {}
      setTimeout(function () {
        try { if (window.FinMetalFx.repaint) window.FinMetalFx.repaint(); } catch (e) {}
      }, 180);
    }
  };

  if (!window.__empresaXFinResizeBound) {
    window.__empresaXFinResizeBound = true;
    window.addEventListener("resize", function () {
      if (window.__empresaXFinRefresh) window.__empresaXFinRefresh();
    });
    if (window.visualViewport) {
      window.visualViewport.addEventListener("resize", function () {
        if (window.__empresaXFinRefresh) window.__empresaXFinRefresh();
      });
    }
  }

  window.__empresaXFinRefresh();
  window.requestAnimationFrame(function () {
    if (window.__empresaXFinRefresh) window.__empresaXFinRefresh();
  });
  window.setTimeout(function () {
    if (window.__empresaXFinRefresh) window.__empresaXFinRefresh();
  }, 150);
})();
            `;
            doc.head.appendChild(boot);
          }
        })();
        </script>
        """,
        height=0,
        scrolling=False,
    )


def sync_nav_state() -> int:
    """Sincroniza módulo activo com query param ?nav=N (cliques no hub)."""
    if "nav_idx" not in st.session_state:
        st.session_state.nav_idx = 0

    qp_nav = st.query_params.get("nav")
    if isinstance(qp_nav, list):
        qp_nav = qp_nav[0] if qp_nav else None

    if qp_nav is not None:
        try:
            idx = int(qp_nav)
            if 0 <= idx < len(NAV_PAGES):
                st.session_state.nav_idx = idx
        except (ValueError, TypeError):
            pass

    return st.session_state.nav_idx


def render_interactive_curtain() -> None:
    """Cortina interactiva de fundo — grelha + faixas verticais iluminadas pelo rato (danielsantos.co)."""
    components.html(
        """
        <script>
        (function () {
          const FLAG = "__empresaXCurtainV1";
"""
        + _js_app_window_block()
        + """
          if (doc[FLAG]) return;
          doc[FLAG] = true;

          const wrap = doc.createElement("div");
          wrap.id = "empresa-x-curtain";
          wrap.setAttribute("aria-hidden", "true");
          wrap.style.cssText = [
            "position:fixed",
            "inset:0",
            "z-index:0",
            "pointer-events:none",
            "overflow:hidden",
          ].join(";");

          const canvas = doc.createElement("canvas");
          canvas.style.cssText = "display:block;width:100%;height:100%;";
          wrap.appendChild(canvas);
          doc.body.insertBefore(wrap, doc.body.firstChild);

          const ctx = canvas.getContext("2d");
          const SPACING = 48;
          const SLICE = 72;
          const RADIUS = 260;
          let width = 0;
          let height = 0;
          let dpr = 1;
          let mx = win.innerWidth * 0.5;
          let my = win.innerHeight * 0.35;
          let tx = mx;
          let ty = my;

          function smoothstep(t) {
            return t * t * (3 - 2 * t);
          }

          function resize() {
            dpr = Math.min(win.devicePixelRatio || 1, 2);
            width = win.innerWidth;
            height = win.innerHeight;
            canvas.width = Math.floor(width * dpr);
            canvas.height = Math.floor(height * dpr);
            ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
          }

          function onMove(clientX, clientY) {
            tx = clientX;
            ty = clientY;
          }

          win.addEventListener("mousemove", (e) => onMove(e.clientX, e.clientY));
          win.addEventListener("touchmove", (e) => {
            if (e.touches && e.touches[0]) {
              onMove(e.touches[0].clientX, e.touches[0].clientY);
            }
          }, { passive: true });
          win.addEventListener("resize", resize);

          function draw() {
            mx += (tx - mx) * 0.1;
            my += (ty - my) * 0.1;

            ctx.clearRect(0, 0, width, height);

            ctx.fillStyle = "#0e0a18";
            ctx.fillRect(0, 0, width, height);

            const slices = Math.ceil(width / SLICE) + 1;
            for (let i = 0; i < slices; i++) {
              const sx = i * SLICE;
              const centerX = sx + SLICE * 0.5;
              const distX = Math.abs(mx - centerX);
              const lift = smoothstep(Math.max(0, 1 - distX / 220));
              const distY = Math.abs(my - height * 0.45);
              const liftY = smoothstep(Math.max(0, 1 - distY / (height * 0.55)));
              const reveal = lift * (0.55 + liftY * 0.45);

              ctx.fillStyle = "rgba(12, 8, 20, " + (0.28 * (1 - reveal * 0.92)) + ")";
              ctx.fillRect(sx - SLICE * 0.5, 0, SLICE, height);

              if (reveal > 0.02) {
                const glow = ctx.createLinearGradient(sx - SLICE * 0.5, 0, sx + SLICE * 1.5, 0);
                glow.addColorStop(0, "rgba(183, 148, 244, 0)");
                glow.addColorStop(0.5, "rgba(183, 148, 244, " + (reveal * 0.09) + ")");
                glow.addColorStop(1, "rgba(183, 148, 244, 0)");
                ctx.fillStyle = glow;
                ctx.fillRect(sx - SLICE * 0.5, 0, SLICE * 2, height);
              }
            }

            for (let x = 0; x <= width; x += SPACING) {
              let alpha = 0.025;
              const dx = Math.abs(mx - x);
              if (dx < RADIUS) {
                alpha += smoothstep(1 - dx / RADIUS) * 0.11;
              }
              ctx.strokeStyle = "rgba(183, 148, 244, " + alpha + ")";
              ctx.lineWidth = 1;
              ctx.beginPath();
              ctx.moveTo(x + 0.5, 0);
              ctx.lineTo(x + 0.5, height);
              ctx.stroke();
            }

            for (let y = 0; y <= height; y += SPACING) {
              let alpha = 0.02;
              const dy = Math.abs(my - y);
              if (dy < RADIUS * 0.85) {
                alpha += smoothstep(1 - dy / (RADIUS * 0.85)) * 0.08;
              }
              ctx.strokeStyle = "rgba(214, 188, 250, " + alpha + ")";
              ctx.lineWidth = 1;
              ctx.beginPath();
              ctx.moveTo(0, y + 0.5);
              ctx.lineTo(width, y + 0.5);
              ctx.stroke();
            }

            for (let x = SPACING * 0.5; x < width; x += SPACING) {
              for (let y = SPACING * 0.5; y < height; y += SPACING) {
                const dx = x - mx;
                const dy = y - my;
                const dist = Math.sqrt(dx * dx + dy * dy);
                let alpha = 0.045;
                let size = 1.1;
                if (dist < RADIUS) {
                  const t = smoothstep(1 - dist / RADIUS);
                  alpha = 0.045 + t * 0.72;
                  size = 1.1 + t * 2.4;
                }
                ctx.beginPath();
                ctx.arc(x, y, size, 0, Math.PI * 2);
                ctx.fillStyle = "rgba(183, 148, 244, " + alpha + ")";
                ctx.fill();
              }
            }

            const bloom = ctx.createRadialGradient(mx, my, 0, mx, my, RADIUS);
            bloom.addColorStop(0, "rgba(214, 188, 250, 0.11)");
            bloom.addColorStop(0.35, "rgba(183, 148, 244, 0.05)");
            bloom.addColorStop(1, "rgba(183, 148, 244, 0)");
            ctx.fillStyle = bloom;
            ctx.fillRect(0, 0, width, height);

            const vignette = ctx.createRadialGradient(
              width * 0.5, height * 0.42, 0,
              width * 0.5, height * 0.42, Math.max(width, height) * 0.75
            );
            vignette.addColorStop(0, "rgba(14, 10, 22, 0)");
            vignette.addColorStop(1, "rgba(14, 10, 22, 0.55)");
            ctx.fillStyle = vignette;
            ctx.fillRect(0, 0, width, height);

            win.requestAnimationFrame(draw);
          }

          resize();
          draw();
        })();
        </script>
        """,
        height=0,
        scrolling=False,
    )


def render_nav_bridge() -> None:
    """Botões ocultos — o hub dispara .click() após a animação (rerun Streamlit, sem reload)."""
    st.markdown(
        """
        <style>
        div[data-testid="stHorizontalBlock"]:has(.nav-bridge-marker) {
          position: fixed !important;
          left: -9999px !important;
          top: 0 !important;
          width: 1px !important;
          height: 1px !important;
          overflow: hidden !important;
          opacity: 0 !important;
          pointer-events: none !important;
          z-index: -1 !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    cols = st.columns(len(NAV_PAGES))
    for i, col in enumerate(cols):
        with col:
            if i == 0:
                st.markdown('<span class="nav-bridge-marker" aria-hidden="true"></span>', unsafe_allow_html=True)
            if st.button(f"nav{i}", key=f"__nav_bridge_{i}"):
                st.session_state.nav_idx = i
                st.query_params["nav"] = str(i)
                st.rerun()


def render_kkpk_nav_transition() -> None:
    """Transição circular ao mudar módulo — insp. kokopako.fr/work (círculo a engolir o painel)."""
    components.html(
        """
        <script>
        (function () {
          const win = window.parent;
          const doc = win.document;
          if (!doc) return;

          if (!doc.getElementById("empresa-x-kkpk-nav-boot")) {
            const boot = doc.createElement("script");
            boot.id = "empresa-x-kkpk-nav-boot";
            boot.textContent = `
(function () {
  if (window.__empresaXKkpkNavBooted) return;
  window.__empresaXKkpkNavBooted = true;

  const STORAGE = "empresaX_kkpk_nav";
  const EXIT_MS = 780;
  const ENTER_MS = 1280;
  const MIN_COVER_MS = 920;
  const GLB_MAX_WAIT = 4000;
  const MIN_R = 22;

  const overlay = document.createElement("div");
  overlay.id = "empresa-x-kkpk-nav";
  overlay.setAttribute("aria-hidden", "true");
  overlay.style.cssText = "position:fixed;inset:0;z-index:999999;pointer-events:none;opacity:0;";
  const canvas = document.createElement("canvas");
  canvas.style.cssText = "display:block;width:100%;height:100%;";
  overlay.appendChild(canvas);
  document.body.appendChild(overlay);

  const ctx = canvas.getContext("2d");
  let animId = null;

  function resize() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = Math.floor(window.innerWidth * dpr);
    canvas.height = Math.floor(window.innerHeight * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }
  window.addEventListener("resize", resize);
  resize();

  function maxR(cx, cy) {
    const w = window.innerWidth;
    const h = window.innerHeight;
    const corners = [[0, 0], [w, 0], [0, h], [w, h]];
    let mr = 0;
    for (let i = 0; i < corners.length; i++) {
      mr = Math.max(mr, Math.hypot(corners[i][0] - cx, corners[i][1] - cy));
    }
    return mr + 24;
  }

  function easeOutExpo(t) {
    return t >= 1 ? 1 : 1 - Math.pow(2, -10 * t);
  }

  function easeInOutQuart(t) {
    return t < 0.5 ? 8 * t * t * t * t : 1 - Math.pow(-2 * t + 2, 4) / 2;
  }

  function easeOutQuint(t) {
    return 1 - Math.pow(1 - t, 5);
  }

  function circlePath(cx, cy, r, timeSec) {
    ctx.beginPath();
    const steps = 128;
    for (let i = 0; i <= steps; i++) {
      const a = (i / steps) * Math.PI * 2;
      const wobble =
        1 +
        Math.sin(a * 11 + timeSec * 5.2) * 0.04 +
        Math.cos(a * 7 - timeSec * 3.6) * 0.022;
      const px = cx + Math.cos(a) * r * wobble;
      const py = cy + Math.sin(a) * r * wobble;
      if (i === 0) ctx.moveTo(px, py);
      else ctx.lineTo(px, py);
    }
    ctx.closePath();
  }

  function drawCover(cx, cy, r, accent, timeMs, alpha) {
    const w = window.innerWidth;
    const h = window.innerHeight;
    ctx.clearRect(0, 0, w, h);
    if (r < 1) return;

    const a = alpha == null ? 1 : alpha;
    if (a <= 0.01) return;

    ctx.save();
    ctx.globalAlpha = a;

    const t = timeMs * 0.001;
    circlePath(cx, cy, r, t);
    const g = ctx.createRadialGradient(cx, cy, Math.max(2, r * 0.05), cx, cy, r);
    g.addColorStop(0, accent || "#b794f4");
    g.addColorStop(0.32, "#2a1848");
    g.addColorStop(0.62, "#1a1028");
    g.addColorStop(1, "#0e0a18");
    ctx.fillStyle = g;
    ctx.fill();

    ctx.strokeStyle = "rgba(214, 188, 250, 0.6)";
    ctx.lineWidth = 2.5;
    ctx.stroke();

    const pulse = 1 + Math.sin(t * 7.5) * 0.018;
    ctx.beginPath();
    ctx.arc(cx, cy, r * pulse, 0, Math.PI * 2);
    ctx.strokeStyle = "rgba(255, 255, 255, 0.14)";
    ctx.lineWidth = 1.2;
    ctx.stroke();

    ctx.restore();
  }

  function run(opts) {
    const { cx, cy, accent, fromR, toR, duration, onDone, easing, fadeTail } = opts;
    if (animId) cancelAnimationFrame(animId);
    overlay.style.pointerEvents = "all";
    overlay.style.opacity = "1";
    const easeFn = easing || easeOutExpo;
    let t0 = null;

    function frame(now) {
      if (t0 === null) t0 = now;
      const t = Math.min(1, (now - t0) / duration);
      const e = easeFn(t);
      const r = fromR + (toR - fromR) * e;
      let alpha = 1;
      if (fadeTail && t > 1 - fadeTail) {
        alpha = 1 - (t - (1 - fadeTail)) / fadeTail;
      }
      drawCover(cx, cy, r, accent, now, alpha);
      if (t < 1) {
        animId = requestAnimationFrame(frame);
      } else {
        animId = null;
        if (onDone) onDone();
        else {
          overlay.style.opacity = "0";
          overlay.style.pointerEvents = "none";
          ctx.clearRect(0, 0, window.innerWidth, window.innerHeight);
        }
      }
    }
    animId = requestAnimationFrame(frame);
  }

  function playEnter(cx, cy, accent) {
    const mr = maxR(cx, cy);
    drawCover(cx, cy, mr, accent, performance.now());
    run({
      cx, cy, accent,
      fromR: mr,
      toR: MIN_R * 0.25,
      duration: ENTER_MS,
      easing: easeOutQuint,
      fadeTail: 0.42,
      onDone: null,
    });
  }

  window.__empresaXNavTransition = {
    playExit(cx, cy, accent, cb) {
      window.__empresaXCoverSince = performance.now();
      window.__empresaXHubGlbReady = false;
      run({
        cx, cy, accent,
        fromR: MIN_R,
        toR: maxR(cx, cy),
        duration: EXIT_MS,
        easing: easeOutExpo,
        onDone: cb,
      });
    },
    playEnter,
  };

  window.__empresaXSoftNav = function (idx) {
    const blocks = document.querySelectorAll('[data-testid="stHorizontalBlock"]');
    for (const block of blocks) {
      if (!block.querySelector(".nav-bridge-marker")) continue;
      const buttons = block.querySelectorAll("button");
      if (buttons[idx]) {
        buttons[idx].click();
        return true;
      }
    }
    return false;
  };

  function handleEnterPending() {
    if (!window.__empresaXEnterPending) return;
    const data = window.__empresaXEnterPending;
    delete window.__empresaXEnterPending;
    playEnter(data.cx, data.cy, data.accent);
  }

  window.__empresaXScheduleEnter = function () {
    if (!window.__empresaXEnterPending) return;
    const root = document.querySelector('[data-testid="stAppViewContainer"]') || document.body;
    let domReady = false;
    let fired = false;
    let mo = null;

    function canReveal() {
      const since = window.__empresaXCoverSince || 0;
      const elapsed = performance.now() - since;
      const glbOk = window.__empresaXHubGlbReady === true;
      return elapsed >= MIN_COVER_MS && (glbOk || elapsed >= GLB_MAX_WAIT);
    }

    function tryFire() {
      if (fired) return;
      if (!domReady || !canReveal()) return;
      fired = true;
      if (mo) mo.disconnect();
      handleEnterPending();
    }

    mo = new MutationObserver(function () {
      domReady = true;
      tryFire();
    });
    mo.observe(root, { childList: true, subtree: true });
    setTimeout(function () { domReady = true; tryFire(); }, 280);

    (function poll() {
      if (fired) return;
      tryFire();
      if (!fired) setTimeout(poll, 90);
    })();
  };

  try {
    const raw = sessionStorage.getItem(STORAGE);
    if (raw) {
      sessionStorage.removeItem(STORAGE);
      window.__empresaXSkipHubIntro = true;
      const data = JSON.parse(raw);
      if (data && data.cx != null) {
        overlay.style.opacity = "1";
        playEnter(data.cx, data.cy, data.accent);
      }
    }
  } catch (e) { /* ignore */ }
})();
            `;
            doc.head.appendChild(boot);
          }

          window.__empresaXNavTransition = win.__empresaXNavTransition;
          window.__empresaXSoftNav = win.__empresaXSoftNav;
          window.__empresaXScheduleEnter = win.__empresaXScheduleEnter;
        })();
        </script>
        """,
        height=0,
        scrolling=False,
    )


def render_upperquad_transitions() -> None:
    """Scroll reveals suaves — insp. upperquad.com (ScrollMagic + GSAP power2.easeInOut)."""
    components.html(
        """
        <script>
        (function () {
          const FLAG = "__empresaXUqTransitions";
"""
        + _js_app_window_block()
        + """
          if (doc[FLAG]) return;
          doc[FLAG] = true;

          const SELECTORS = [
            ".tab-header",
            ".tab-subheader",
            ".section-title",
            '[data-testid="stMetric"]',
            '[data-testid="stPlotlyChart"]',
            '[data-testid="stDataFrame"]',
          ].join(",");

          let staggerCounter = 0;

          const io = new IntersectionObserver(
            (entries) => {
              entries.forEach((entry) => {
                if (!entry.isIntersecting) return;
                const el = entry.target;
                const delay = parseInt(el.dataset.uqDelay || "0", 10);
                win.setTimeout(() => {
                  el.classList.remove("uq-pending");
                  el.classList.add("uq-visible");
                }, delay);
                io.unobserve(el);
              });
            },
            { threshold: 0.1, rootMargin: "0px 0px -6% 0px" }
          );

          function bindReveal(el) {
            if (el.classList.contains("uq-watched")) return;
            el.classList.add("uq-watched", "uq-pending");
            el.dataset.uqDelay = String((staggerCounter % 8) * 75);
            staggerCounter += 1;
            io.observe(el);
          }

          function scan() {
            doc.querySelectorAll(SELECTORS).forEach(bindReveal);
          }

          scan();

          const root = doc.querySelector('[data-testid="stAppViewContainer"]') || doc.body;
          const mo = new MutationObserver(() => {
            win.requestAnimationFrame(scan);
          });
          mo.observe(root, { childList: true, subtree: true });
        })();
        </script>
        """,
        height=0,
        scrolling=False,
    )


def render_brand_logo() -> None:
    """Logo wireframe com acender de luzes — insp. astroshock.com."""
    components.html(
        """
<!DOCTYPE html>
<html lang="pt">
<head>
<meta charset="utf-8"/>
<link rel="preconnect" href="https://fonts.googleapis.com"/>
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin/>
<link href="https://fonts.googleapis.com/css2?family=Monoton&family=Tilt+Neon&display=swap" rel="stylesheet"/>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    width: 100%;
    height: 100%;
    overflow: hidden;
    background: transparent;
    font-family: "Tilt Neon", "Monoton", "Arial Black", sans-serif;
  }
  .ex-brand-host {
    width: 100%;
    max-width: 960px;
    margin: 0 auto;
    padding: 12px 12px 4px;
    user-select: none;
  }
  .ex-mark {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 0.05em;
    padding: 0 8px;
    cursor: default;
  }
  .ex-letter {
    position: relative;
    display: inline-block;
    font-weight: 400;
    font-size: clamp(48px, 9.5vw, 92px);
    line-height: 1.05;
    letter-spacing: 0.04em;
    cursor: pointer;
  }
  .ex-letter.space { width: 0.24em; cursor: default; }
  .ex-off, .ex-on {
    display: block;
  }
  .ex-off {
    color: transparent;
    -webkit-text-stroke: 2px rgba(255, 255, 255, 0.95);
    text-stroke: 2px rgba(255, 255, 255, 0.95);
    opacity: 1;
    text-shadow:
      0 0 2px rgba(255, 255, 255, 0.55),
      0 0 6px rgba(255, 255, 255, 0.22);
  }
  .ex-on {
    position: absolute;
    inset: 0;
    color: #d8ff5c;
    -webkit-text-stroke: 0;
    text-stroke: 0;
    opacity: 0;
    text-shadow:
      0 0 1px rgba(255, 255, 255, 0.7),
      0 0 6px rgba(191, 255, 0, 0.52),
      0 0 14px rgba(191, 255, 0, 0.32),
      0 0 22px rgba(191, 255, 0, 0.15);
  }
  .ex-letter.booting .ex-on,
  .ex-letter.clicked .ex-on {
    animation: ex-glow-1 0.8s forwards;
  }
  .ex-letter.clicked .ex-on {
    animation-name: ex-glow-2;
  }
  .ex-letter.booting .ex-off,
  .ex-letter.clicked .ex-off {
    animation: ex-stroke-1 0.8s forwards;
  }
  .ex-letter.clicked .ex-off {
    animation-name: ex-stroke-2;
  }
  .ex-letter.lit .ex-on {
    opacity: 1;
    animation: ex-neon-hum 3.4s ease-in-out infinite;
  }
  .ex-letter.lit .ex-off {
    opacity: 0;
    animation: none;
  }
  @keyframes ex-neon-hum {
    0%, 100% {
      text-shadow:
        0 0 1px rgba(255, 255, 255, 0.7),
        0 0 6px rgba(191, 255, 0, 0.52),
        0 0 14px rgba(191, 255, 0, 0.32),
        0 0 22px rgba(191, 255, 0, 0.15);
    }
    50% {
      text-shadow:
        0 0 2px rgba(255, 255, 255, 0.82),
        0 0 8px rgba(191, 255, 0, 0.62),
        0 0 16px rgba(191, 255, 0, 0.4),
        0 0 26px rgba(191, 255, 0, 0.22);
    }
  }
  @keyframes ex-glow-1 {
    0%   { animation-timing-function: step-end; opacity: 0; }
    8%   { animation-timing-function: step-end; opacity: 1; }
    16%  { animation-timing-function: step-end; opacity: 0; }
    50%  { animation-timing-function: step-end; opacity: 1; }
    60%  { animation-timing-function: step-end; opacity: 0; }
    70%  { animation-timing-function: step-end; opacity: 1; }
    80%  { animation-timing-function: step-end; opacity: 0; }
    100% { animation-timing-function: step-end; opacity: 1; }
  }
  @keyframes ex-glow-2 {
    0%   { animation-timing-function: step-end; opacity: 0; }
    8%   { animation-timing-function: step-end; opacity: 1; }
    16%  { animation-timing-function: step-end; opacity: 0; }
    50%  { animation-timing-function: step-end; opacity: 1; }
    60%  { animation-timing-function: step-end; opacity: 0; }
    70%  { animation-timing-function: step-end; opacity: 1; }
    80%  { animation-timing-function: step-end; opacity: 0; }
    100% { animation-timing-function: step-end; opacity: 1; }
  }
  @keyframes ex-stroke-1 {
    0%   { animation-timing-function: step-end; opacity: 1; }
    8%   { animation-timing-function: step-end; opacity: 0; }
    16%  { animation-timing-function: step-end; opacity: 1; }
    50%  { animation-timing-function: step-end; opacity: 0; }
    60%  { animation-timing-function: step-end; opacity: 1; }
    70%  { animation-timing-function: step-end; opacity: 0; }
    80%  { animation-timing-function: step-end; opacity: 1; }
    100% { animation-timing-function: step-end; opacity: 0; }
  }
  @keyframes ex-stroke-2 {
    0%   { animation-timing-function: step-end; opacity: 1; }
    8%   { animation-timing-function: step-end; opacity: 0; }
    16%  { animation-timing-function: step-end; opacity: 1; }
    50%  { animation-timing-function: step-end; opacity: 0; }
    60%  { animation-timing-function: step-end; opacity: 1; }
    70%  { animation-timing-function: step-end; opacity: 0; }
    80%  { animation-timing-function: step-end; opacity: 1; }
    100% { animation-timing-function: step-end; opacity: 0; }
  }
</style>
</head>
<body>
<div class="ex-brand-host">
  <div class="ex-mark" id="exMark">
    <span class="ex-letter" data-id="1" data-ch="E"><span class="ex-off">E</span><span class="ex-on">E</span></span>
    <span class="ex-letter" data-id="2" data-ch="M"><span class="ex-off">M</span><span class="ex-on">M</span></span>
    <span class="ex-letter" data-id="3" data-ch="P"><span class="ex-off">P</span><span class="ex-on">P</span></span>
    <span class="ex-letter" data-id="4" data-ch="R"><span class="ex-off">R</span><span class="ex-on">R</span></span>
    <span class="ex-letter" data-id="5" data-ch="E"><span class="ex-off">E</span><span class="ex-on">E</span></span>
    <span class="ex-letter" data-id="6" data-ch="S"><span class="ex-off">S</span><span class="ex-on">S</span></span>
    <span class="ex-letter" data-id="7" data-ch="A"><span class="ex-off">A</span><span class="ex-on">A</span></span>
    <span class="ex-letter space"></span>
    <span class="ex-letter" data-id="8" data-ch="X"><span class="ex-off">X</span><span class="ex-on">X</span></span>
  </div>
</div>
<script>
(function () {
  var mark = document.getElementById("exMark");
  if (!mark) return;
  var bootDelays = { "1": 0, "2": 0, "3": 0, "4": 0, "5": 0, "6": 350, "7": 550, "8": 850 };
  function lockLit(letter) {
    letter.classList.remove("booting", "clicked");
    letter.classList.add("lit");
    var on = letter.querySelector(".ex-on");
    var off = letter.querySelector(".ex-off");
    if (on) on.style.opacity = "1";
    if (off) off.style.opacity = "0";
  }
  function flicker(letter) {
    if (!letter || !letter.dataset.id) return;
    letter.classList.remove("clicked", "lit", "booting");
    var on = letter.querySelector(".ex-on");
    var off = letter.querySelector(".ex-off");
    if (on) on.style.opacity = "";
    if (off) off.style.opacity = "";
    void letter.offsetWidth;
    letter.classList.add("clicked");
  }
  mark.querySelectorAll(".ex-letter[data-id]").forEach(function (letter) {
    var on = letter.querySelector(".ex-on");
    if (on) {
      on.addEventListener("animationend", function (e) {
        if (e.animationName === "ex-glow-1" || e.animationName === "ex-glow-2") {
          lockLit(letter);
        }
      });
    }
    letter.addEventListener("click", function () { flicker(letter); });
    letter.addEventListener("touchstart", function (e) {
      e.preventDefault();
      flicker(letter);
    }, { passive: false });
    var delay = bootDelays[letter.dataset.id] || 0;
    setTimeout(function () {
      letter.classList.add("booting");
    }, delay);
  });
})();
</script>
</body>
</html>
        """,
        height=148,
        scrolling=False,
    )


def render_inkwell_hub(active_idx: int, height: int = 580):
    """Hub radial unificado — ícones SVG, modelo 3D no centro, navegação via target=_top."""
    catalog = ensure_all_static_glbs(GLB_MODELS)
    models_json = json.dumps(catalog or [])
    n_modules = len(NAV_MODULES)
    spoke_angle = -90 + (360 / n_modules) * active_idx
    active_accent = NAV_MODULES[active_idx]["accent"]

    orbit_nodes = []
    for i, mod in enumerate(NAV_MODULES):
        angle = -90 + (360 / n_modules) * i
        active_cls = " active" if i == active_idx else ""
        orbit_nodes.append(
            f"""
            <a href="#" class="hub-node{active_cls}" data-idx="{i}"
               style="--angle:{angle}deg;--accent:{mod['accent']}"
               title="{html.escape(mod['title'])}" aria-label="{html.escape(mod['title'])}">
              <div class="hub-card-scene">
                <div class="hub-card-inner">
                  <div class="hub-card-face hub-card-front">
                    <span class="hub-icon-wrap">{mod['icon']}</span>
                    <span class="hub-label">{html.escape(mod['short'])}</span>
                  </div>
                  <div class="hub-card-face hub-card-back">
                    <span class="hub-back-num">0{i + 1}</span>
                    <span class="hub-back-text">{html.escape(mod['blurb'])}</span>
                  </div>
                </div>
              </div>
            </a>
            """
        )

    components.html(
        f"""
        <script type="module" src="https://ajax.googleapis.com/ajax/libs/model-viewer/3.5.0/model-viewer.min.js"></script>
        <style>
          html, body {{ margin: 0; padding: 0; background: transparent; overflow: hidden; font-family: Inter, system-ui, sans-serif; }}
          .inkwell-hub {{
            position: relative;
            width: 100%;
            height: {height}px;
            max-width: 920px;
            margin: 0 auto;
            --kkpk-ease: cubic-bezier(0.22, 1, 0.36, 1);
            --kkpk-dur: 800ms;
            --kkpk-opacity-dur: 400ms;
          }}
          .hub-bg-ring, .hub-bg-ring-2 {{
            position: absolute;
            left: 50%;
            top: 46%;
            border-radius: 50%;
            transform: translate(-50%, -50%);
            pointer-events: none;
          }}
          .hub-bg-ring {{
            width: min(440px, 88vw);
            height: min(440px, 88vw);
            border: 1px dashed rgba(183,148,244,0.14);
          }}
          .hub-bg-ring-2 {{
            width: min(360px, 72vw);
            height: min(360px, 72vw);
            border: 1px solid rgba(183,148,244,0.06);
          }}
          @keyframes hubSpin {{ to {{ transform: translate(-50%, -50%) rotate(360deg); }} }}
          .hub-center {{
            position: absolute;
            left: 50%;
            top: 46%;
            transform: translate(-50%, -50%);
            width: min(270px, 54vw);
            height: min(270px, 54vw);
            border-radius: 50%;
            border: 1px solid rgba(183,148,244,0.28);
            background: radial-gradient(circle at 35% 30%, rgba(183,148,244,0.12) 0%, rgba(14,17,23,0.92) 55%, rgba(14,10,22,0.98) 100%);
            box-shadow: 0 0 60px rgba(183,148,244,0.12), inset 0 1px 0 rgba(255,255,255,0.08);
            overflow: hidden;
            z-index: 2;
          }}
          .hub-brand {{
            position: absolute;
            top: 14px;
            left: 50%;
            transform: translateX(-50%);
            z-index: 5;
            text-align: center;
            pointer-events: none;
          }}
          .hub-brand-title {{
            font: 800 11px/1 Inter, system-ui, sans-serif;
            letter-spacing: 0.22em;
            color: #e2e8f0;
          }}
          .hub-brand-sub {{
            font: 500 9px/1.3 Inter, system-ui, sans-serif;
            color: #718096;
            margin-top: 4px;
            letter-spacing: 0.04em;
          }}
          model-viewer {{
            width: 100%;
            height: 100%;
            --progress-bar-color: {active_accent};
            --progress-bar-height: 2px;
          }}
          .hub-glb-nav {{
            position: absolute;
            bottom: 18px;
            left: 50%;
            transform: translateX(-50%);
            z-index: 6;
            display: flex;
            gap: 8px;
            align-items: center;
          }}
          .hub-glb-btn {{
            width: 28px;
            height: 28px;
            border-radius: 50%;
            border: 1px solid rgba(183,148,244,0.35);
            background: rgba(14,10,22,0.75);
            color: #e2e8f0;
            font-size: 16px;
            line-height: 1;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: center;
          }}
          .hub-glb-btn:hover {{ background: rgba(183,148,244,0.2); border-color: #b794f4; }}
          .hub-glb-counter {{
            font: 600 9px/1 Inter, system-ui, sans-serif;
            color: #718096;
            min-width: 36px;
            text-align: center;
          }}
          .hub-glb-loading {{
            position: absolute;
            inset: 0;
            display: flex;
            align-items: center;
            justify-content: center;
            flex-direction: column;
            gap: 8px;
            color: #718096;
            font: 500 12px/1.4 Inter, system-ui, sans-serif;
            z-index: 4;
            background: rgba(14,10,22,0.55);
            border-radius: 50%;
          }}
          .hub-spinner {{
            width: 24px; height: 24px;
            border: 2px solid rgba(183,148,244,0.2);
            border-top-color: #b794f4;
            border-radius: 50%;
            animation: spin 0.8s linear infinite;
          }}
          @keyframes spin {{ to {{ transform: rotate(360deg); }} }}
          .hub-orbit {{
            position: absolute;
            inset: 0;
            z-index: 3;
            pointer-events: none;
            --radius: min(215px, 42vw);
            perspective: 1200px;
          }}
          a.hub-node {{
            position: absolute;
            left: 50%;
            top: 46%;
            width: 82px;
            height: 88px;
            margin-left: -41px;
            margin-top: -44px;
            transform: rotate(var(--angle)) translateY(calc(-1 * var(--radius) - var(--orbit-lift, 0px))) rotate(calc(-1 * var(--angle)));
            pointer-events: auto;
            cursor: pointer;
            text-decoration: none;
            box-sizing: border-box;
            padding: 0;
            background: transparent;
            border: none;
            transform-style: preserve-3d;
            -webkit-transform-style: preserve-3d;
            z-index: calc(1 + var(--flip-z, 0));
          }}
          .hub-card-scene {{
            width: 100%;
            height: 100%;
            perspective: 900px;
            -webkit-perspective: 900px;
          }}
          .hub-card-inner {{
            width: 100%;
            height: 100%;
            position: relative;
            transform-style: preserve-3d;
            -webkit-transform-style: preserve-3d;
            will-change: transform;
          }}
          .hub-card-face {{
            position: absolute;
            inset: 0;
            backface-visibility: hidden;
            -webkit-backface-visibility: hidden;
            border-radius: 14px;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            gap: 6px;
            padding: 10px 6px 8px;
            box-sizing: border-box;
            background: rgba(26,31,46,0.78);
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            border: 1px solid rgba(45,55,72,0.85);
            color: #a0aec0;
            box-shadow: 0 4px 16px rgba(0,0,0,0.22);
            transition: border-color 0.25s ease, box-shadow 0.25s ease;
          }}
          .hub-card-back {{
            transform: rotateY(180deg);
            border-color: color-mix(in srgb, var(--accent) 45%, rgba(45,55,72,0.85));
            background: color-mix(in srgb, var(--accent) 12%, rgba(14,17,23,0.92));
            color: #e2e8f0;
            box-shadow: 0 8px 28px rgba(0,0,0,0.35), 0 0 18px color-mix(in srgb, var(--accent) 18%, transparent);
          }}
          a.hub-node.active .hub-card-front {{
            border-color: var(--accent);
            background: color-mix(in srgb, var(--accent) 14%, rgba(26,31,46,0.85));
            color: #fff;
            box-shadow: 0 0 24px color-mix(in srgb, var(--accent) 30%, transparent), inset 0 1px 0 rgba(255,255,255,0.1);
          }}
          a.hub-node.active .hub-card-back {{
            border-color: var(--accent);
          }}
          .hub-icon-wrap {{
            width: 22px;
            height: 22px;
            display: flex;
            align-items: center;
            justify-content: center;
            color: var(--accent);
          }}
          .hub-icon-wrap svg {{ width: 20px; height: 20px; }}
          .hub-label {{
            font: 600 9px/1.1 Inter, system-ui, sans-serif;
            letter-spacing: 0.02em;
            text-align: center;
            max-width: 68px;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
          }}
          .hub-back-num {{
            font: 700 10px/1 Inter, system-ui, sans-serif;
            letter-spacing: 0.12em;
            color: var(--accent);
            opacity: 0.85;
          }}
          .hub-back-text {{
            font: 500 8px/1.3 Inter, system-ui, sans-serif;
            text-align: center;
            color: #cbd5e0;
            padding: 0 4px;
            max-width: 72px;
          }}
          .hub-spoke {{
            position: absolute;
            left: 50%;
            top: 46%;
            width: 2px;
            height: var(--radius);
            transform-origin: top center;
            transform: translateX(-50%) rotate(var(--angle));
            background: linear-gradient(to bottom, rgba(183,148,244,0.35), transparent);
            pointer-events: none;
            z-index: 1;
          }}
          /* Intro slide-up — insp. kokopako.fr/work (anime.js easeOutQuint, 101% → 0) */
          .hub-center.kkpk-intro-pending,
          .hub-center.kkpk-intro-visible,
          .hub-bg-ring.kkpk-intro-pending,
          .hub-bg-ring.kkpk-intro-visible,
          .hub-bg-ring-2.kkpk-intro-pending,
          .hub-bg-ring-2.kkpk-intro-visible,
          .hub-spoke.kkpk-intro-pending,
          .hub-spoke.kkpk-intro-visible,
          a.hub-node.kkpk-intro-pending,
          a.hub-node.kkpk-intro-visible {{
            transition:
              transform var(--kkpk-dur) var(--kkpk-ease) var(--kkpk-delay, 400ms),
              opacity var(--kkpk-opacity-dur) linear var(--kkpk-delay, 400ms);
          }}
          .hub-center.kkpk-intro-pending {{
            opacity: 0;
            transform: translate(-50%, -50%) translateY(101%);
          }}
          .hub-center.kkpk-intro-visible {{
            opacity: 1;
            transform: translate(-50%, -50%) translateY(0);
          }}
          .hub-bg-ring.kkpk-intro-pending,
          .hub-bg-ring-2.kkpk-intro-pending {{
            opacity: 0;
            transform: translate(-50%, -50%) translateY(101%);
          }}
          .hub-bg-ring.kkpk-intro-visible,
          .hub-bg-ring-2.kkpk-intro-visible {{
            opacity: 1;
            transform: translate(-50%, -50%) translateY(0);
          }}
          .hub-bg-ring.is-spinning {{
            animation: hubSpin 90s linear infinite;
          }}
          .hub-spoke.kkpk-intro-pending {{
            opacity: 0;
            transform: translateX(-50%) rotate(var(--angle)) translateY(101%);
          }}
          .hub-spoke.kkpk-intro-visible {{
            opacity: 1;
            transform: translateX(-50%) rotate(var(--angle)) translateY(0);
          }}
          a.hub-node.kkpk-intro-pending {{
            opacity: 0;
            --kkpk-y: 101%;
          }}
          a.hub-node.kkpk-intro-visible {{
            opacity: 1;
            --kkpk-y: 0%;
          }}
          a.hub-node {{
            transform: rotate(var(--angle)) translateY(calc(-1 * var(--radius) - var(--orbit-lift, 0px) + var(--kkpk-y, 0%))) rotate(calc(-1 * var(--angle)));
          }}
          @media (max-width: 820px) {{
            .inkwell-hub {{ height: auto; min-height: {height - 80}px; padding-bottom: 12px; }}
            .hub-orbit {{
              position: relative;
              display: grid;
              grid-template-columns: repeat(4, 1fr);
              gap: 8px;
              padding: 290px 8px 28px;
              --radius: 0px;
            }}
            a.hub-node {{
              position: relative;
              left: auto; top: auto;
              --kkpk-y: 0%;
              transform: translateY(var(--kkpk-y, 0%)) !important;
              margin: 0;
              width: auto;
              height: 88px;
            }}
            a.hub-node.kkpk-intro-pending {{
              --kkpk-y: 101%;
            }}
            a.hub-node.kkpk-intro-visible {{
              --kkpk-y: 0%;
            }}
            a.hub-node:hover .hub-card-inner,
            a.hub-node:focus-visible .hub-card-inner {{
              transform: rotateY(180deg) translateZ(10px);
            }}
            .hub-bg-ring, .hub-bg-ring-2, .hub-center {{ top: 155px; }}
            .hub-spoke {{ display: none; }}
          }}
        </style>
        <div class="inkwell-hub">
          <div class="hub-bg-ring"></div>
          <div class="hub-bg-ring-2"></div>
          <div class="hub-spoke" style="--angle:{spoke_angle}deg; --radius: min(215px, 42vw);"></div>
          <div class="hub-center">
            <div class="hub-glb-loading" id="hub-load">
              <div class="hub-spinner"></div>
              <span id="hub-load-text">A carregar modelo…</span>
            </div>
            <model-viewer id="hub-mv" camera-controls touch-action="pan-y" shadow-intensity="0.85"
              exposure="1.05" environment-image="neutral" auto-rotate rotation-per-second="16deg"
              interaction-prompt="none" style="background-color: transparent;"></model-viewer>
            <div class="hub-glb-nav">
              <button type="button" class="hub-glb-btn" id="hub-prev" title="Modelo anterior">‹</button>
              <span class="hub-glb-counter" id="hub-counter">1 / 1</span>
              <button type="button" class="hub-glb-btn" id="hub-next" title="Próximo modelo">›</button>
            </div>
          </div>
          <div class="hub-orbit">
            {"".join(orbit_nodes)}
          </div>
        </div>
        <script>
          {_js_static_url_helpers().strip()}
          (function () {{
            function __hubAppWin() {{
              function hasApp(w) {{
                try {{
                  return !!(w && w.document && w.document.querySelector('[data-testid="stApp"]'));
                }} catch (e) {{ return false; }}
              }}
              try {{ if (hasApp(window.parent)) return window.parent; }} catch (e) {{}}
              if (hasApp(window)) return window;
              try {{ return window.parent; }} catch (e) {{ return window; }}
            }}
            const MODELS = {models_json};
            let glbIdx = 0;
            const mv = document.getElementById("hub-mv");
            const loadEl = document.getElementById("hub-load");
            const loadText = document.getElementById("hub-load-text");
            const counterEl = document.getElementById("hub-counter");
            const btnPrev = document.getElementById("hub-prev");
            const btnNext = document.getElementById("hub-next");
            const topWin = __hubAppWin();

            function signalGlbReady() {{
              topWin.__empresaXHubGlbReady = true;
            }}

            topWin.__empresaXHubGlbReady = false;

            const HUB_ACTIVE = {active_idx};

            function hubBallOrigin() {{
              const hubCenter = document.querySelector(".hub-center");
              const iframe = window.frameElement;
              if (hubCenter && iframe) {{
                const r = hubCenter.getBoundingClientRect();
                const ir = iframe.getBoundingClientRect();
                return {{
                  cx: ir.left + r.left + r.width * 0.5,
                  cy: ir.top + r.top + r.height * 0.5,
                }};
              }}
              return {{ cx: topWin.innerWidth * 0.5, cy: topWin.innerHeight * 0.38 }};
            }}

            document.querySelectorAll("a.hub-node").forEach((link) => {{
              const idx = parseInt(link.dataset.idx, 10);
              function navUrl() {{
                try {{
                  const url = new URL(topWin.location.href);
                  url.searchParams.set("nav", String(idx));
                  return url.toString();
                }} catch (e) {{
                  return "?nav=" + idx;
                }}
              }}
              link.href = navUrl();
              link.target = "_top";
              link.addEventListener("click", (e) => {{
                e.preventDefault();
                if (idx === HUB_ACTIVE) return;

                const accent =
                  getComputedStyle(link).getPropertyValue("--accent").trim() || "#b794f4";
                const {{ cx, cy }} = hubBallOrigin();
                const url = navUrl();
                const trans =
                  topWin.__empresaXNavTransition || window.__empresaXNavTransition;
                const softNav = topWin.__empresaXSoftNav || window.__empresaXSoftNav;
                const scheduleEnter =
                  topWin.__empresaXScheduleEnter || window.__empresaXScheduleEnter;

                if (trans && trans.playExit) {{
                  topWin.__empresaXHubGlbReady = false;
                  trans.playExit(cx, cy, accent, () => {{
                    topWin.__empresaXSkipHubIntro = true;
                    topWin.__empresaXEnterPending = {{ cx, cy, accent }};
                    if (softNav && softNav(idx)) {{
                      if (scheduleEnter) scheduleEnter();
                      return;
                    }}
                    try {{
                      topWin.sessionStorage.setItem(
                        "empresaX_kkpk_nav",
                        JSON.stringify({{ cx, cy, accent }})
                      );
                    }} catch (err) {{ /* ignore */ }}
                    topWin.location.assign(url);
                  }});
                }} else {{
                  topWin.location.assign(url);
                }}
              }});
            }});

            (function initHubKkpkIntro() {{
              const hub = document.querySelector(".inkwell-hub");
              if (!hub) return;

              try {{
                if (topWin.__empresaXSkipHubIntro || topWin.sessionStorage.getItem("empresaX_kkpk_skip_hub_intro")) {{
                  topWin.__empresaXSkipHubIntro = false;
                  try {{ topWin.sessionStorage.removeItem("empresaX_kkpk_skip_hub_intro"); }} catch (err) {{}}
                  const ring = hub.querySelector(".hub-bg-ring");
                  if (ring) ring.classList.add("is-spinning");
                  return;
                }}
              }} catch (err) {{ /* ignore */ }}

              const nodes = Array.from(hub.querySelectorAll("a.hub-node"));
              const items = [
                hub.querySelector(".hub-center"),
                hub.querySelector(".hub-bg-ring"),
                hub.querySelector(".hub-bg-ring-2"),
                hub.querySelector(".hub-spoke"),
                ...nodes,
              ].filter(Boolean);

              const BASE = 400;
              const STAGGER = 85;

              items.forEach((el, i) => {{
                el.classList.add("kkpk-intro-pending");
                el.style.setProperty("--kkpk-delay", (BASE + i * STAGGER) + "ms");
              }});

              requestAnimationFrame(() => {{
                requestAnimationFrame(() => {{
                  items.forEach((el) => {{
                    el.classList.remove("kkpk-intro-pending");
                    el.classList.add("kkpk-intro-visible");
                  }});
                  const finish = BASE + (items.length - 1) * STAGGER + 800 + 120;
                  setTimeout(() => {{
                    items.forEach((el) => {{
                      el.classList.remove("kkpk-intro-visible");
                      el.style.removeProperty("--kkpk-delay");
                    }});
                    const ring = hub.querySelector(".hub-bg-ring");
                    if (ring) ring.classList.add("is-spinning");
                  }}, finish);
                }});
              }});
            }})();

            (function initHubCardFlip() {{
              const hub = document.querySelector(".inkwell-hub");
              if (!hub || window.matchMedia("(max-width: 820px)").matches) return;

              const nodes = Array.from(document.querySelectorAll("a.hub-node"));
              const flipState = new WeakMap();
              let mx = -9999;
              let my = -9999;
              let hubActive = false;
              const THRESHOLD = 170;
              const LIFT = 16;

              function smoothstep(t) {{
                return t * t * (3 - 2 * t);
              }}

              function sineInOut(t) {{
                return 0.5 - 0.5 * Math.cos(Math.PI * t);
              }}

              nodes.forEach((node) => flipState.set(node, {{ v: 0 }}));

              function setPointer(x, y) {{
                mx = x;
                my = y;
              }}

              hub.addEventListener("mousemove", (e) => setPointer(e.clientX, e.clientY));
              hub.addEventListener("mouseenter", (e) => {{
                hubActive = true;
                setPointer(e.clientX, e.clientY);
              }});
              hub.addEventListener("mouseleave", () => {{
                hubActive = false;
                mx = -9999;
                my = -9999;
              }});
              hub.addEventListener("touchmove", (e) => {{
                if (e.touches && e.touches[0]) {{
                  setPointer(e.touches[0].clientX, e.touches[0].clientY);
                }}
              }}, {{ passive: true }});

              function tick() {{
                nodes.forEach((node) => {{
                  const inner = node.querySelector(".hub-card-inner");
                  if (!inner) return;
                  const st = flipState.get(node);
                  const rect = node.getBoundingClientRect();
                  const cx = rect.left + rect.width * 0.5;
                  const cy = rect.top + rect.height * 0.5;
                  const dist = Math.hypot(mx - cx, my - cy);
                  let target = 0;
                  if (hubActive && mx > -9000) {{
                    target = sineInOut(smoothstep(Math.max(0, 1 - dist / THRESHOLD)));
                  }}
                  st.v += (target - st.v) * 0.11;
                  const flipDeg = st.v * 180;
                  const lift = st.v * LIFT;
                  inner.style.transform = "rotateY(" + flipDeg.toFixed(2) + "deg) translateZ(" + lift.toFixed(2) + "px)";
                  node.style.setProperty("--flip-z", String(Math.round(st.v * 40)));
                  node.style.setProperty("--orbit-lift", (st.v * 5).toFixed(2) + "px");
                }});
                requestAnimationFrame(tick);
              }}

              tick();
            }})();

            function updateGlbChrome() {{
              if (!MODELS.length) {{
                counterEl.textContent = "—";
                btnPrev.style.visibility = btnNext.style.visibility = "hidden";
                loadText.textContent = "Sem modelos GLB";
                return;
              }}
              counterEl.textContent = (glbIdx + 1) + " / " + MODELS.length;
              const single = MODELS.length <= 1;
              btnPrev.style.visibility = btnNext.style.visibility = single ? "hidden" : "visible";
            }}

            async function showModel(newIdx) {{
              if (!MODELS.length) return;
              topWin.__empresaXHubGlbReady = false;
              glbIdx = (newIdx + MODELS.length) % MODELS.length;
              updateGlbChrome();
              loadEl.style.display = "flex";
              loadText.textContent = "A carregar " + MODELS[glbIdx].file + "…";
              const ok = await __loadGlbIntoModelViewer(mv, MODELS[glbIdx].file);
              if (!ok) {{
                loadText.textContent = "Erro: static/" + MODELS[glbIdx].file;
              }}
            }}

            if (MODELS.length) {{
              mv.addEventListener("load", () => {{
                loadEl.style.display = "none";
                signalGlbReady();
              }});
              mv.addEventListener("error", () => {{
                loadEl.style.display = "flex";
                loadText.textContent = "Erro ao renderizar " + MODELS[glbIdx].file;
                signalGlbReady();
              }});
              btnPrev.addEventListener("click", (e) => {{ e.stopPropagation(); showModel(glbIdx - 1); }});
              btnNext.addEventListener("click", (e) => {{ e.stopPropagation(); showModel(glbIdx + 1); }});
              showModel(0);
            }} else {{
              loadEl.style.display = "flex";
              loadText.textContent = "Coloca ficheiros .glb na pasta do projecto";
              updateGlbChrome();
              signalGlbReady();
            }}
          }})();
        </script>
        """,
        height=height,
    )


def make_gauge(value, title, min_val=0, max_val=100, threshold=None, suffix=""):
    color = NEON["primary"] if value >= 80 else (NEON["yellow"] if value >= 60 else NEON["alert"])
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=value,
            number={"suffix": suffix, "font": {"size": 28, "color": NEON["text"], "family": "Inter, system-ui, sans-serif"}},
            title={"text": title, "font": {"size": 13, "color": NEON["text_muted"]}},
            gauge={
                "axis": {"range": [min_val, max_val], "tickcolor": NEON["border"]},
                "bar": {"color": color},
                "bgcolor": NEON["surface_deep"],
                "borderwidth": 0,
                "steps": [
                    {"range": [min_val, max_val * 0.6], "color": "#242628"},
                    {"range": [max_val * 0.6, max_val * 0.8], "color": "#242628"},
                    {"range": [max_val * 0.8, max_val], "color": "#242628"},
                ],
                "threshold": {
                    "line": {"color": NEON["degradation"], "width": 2},
                    "thickness": 0.75,
                    "value": threshold if threshold is not None else max_val * 0.6,
                },
            },
        )
    )
    fig.update_layout(
        height=220,
        margin=dict(t=40, b=10, l=20, r=20),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor=NEON["surface"],
        font=dict(color=NEON["text"]),
    )
    return fig


def render_bklit_sankey(
    nodes: list[dict],
    links: list[dict],
    *,
    height: int = 380,
    colors: list[str] | None = None,
) -> None:
    """Sankey estilo Bklit UI — preset violet/cyan, animação spring."""
    if not nodes or not links:
        return
    palette = colors or BK_SANKEY_NODE_COLORS
    enriched_nodes = []
    for i, node in enumerate(nodes):
        nd = dict(node)
        nd.setdefault("color", palette[i % len(palette)])
        enriched_nodes.append(nd)
    payload = {"nodes": enriched_nodes, "links": links}
    chart_id = f"bksk_{abs(hash(json.dumps(payload, sort_keys=True))) & 0xFFFFFF:06x}"
    data_json = json.dumps(payload, ensure_ascii=False)
    surface = NEON["surface_deep"]
    text_color = NEON["text"]
    text_muted = NEON["text_muted"]

    components.html(
        f"""
<!DOCTYPE html>
<html lang="pt">
<head>
<meta charset="utf-8"/>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 100%;
    height: 100%;
    overflow: hidden;
    background: transparent;
    font-family: Inter, system-ui, sans-serif;
  }}
  .bklit-sankey-wrap {{
    width: 100%;
    height: 100%;
    background: {surface};
    border: 1px solid rgba(183, 148, 244, 0.12);
    border-radius: 10px;
    overflow: hidden;
    position: relative;
  }}
  .bklit-sankey-svg {{
    width: 100%;
    height: 100%;
    display: block;
  }}
  .bklit-sankey-tip {{
    position: absolute;
    pointer-events: none;
    z-index: 4;
    opacity: 0;
    left: 0;
    top: 0;
    will-change: transform, opacity;
    transform: translate3d(-9999px, -9999px, 0);
    transition: opacity 0.2s ease;
    background: rgba(24, 25, 27, 0.96);
    border: 1px solid rgba(183, 148, 244, 0.22);
    border-radius: 8px;
    padding: 8px 10px;
    font-size: 11px;
    line-height: 1.35;
    color: {text_color};
    white-space: nowrap;
    box-shadow: 0 8px 24px rgba(0,0,0,0.35);
  }}
  .bklit-sankey-tip.visible {{ opacity: 1; }}
  .bklit-sankey-tip .lbl {{ color: {text_muted}; font-size: 10px; }}
  .bklit-sankey-tip .val {{ font-family: ui-monospace, monospace; margin-top: 2px; }}
  .bklit-sankey-label {{
    fill: {text_color};
    font-size: 11px;
    font-family: Inter, system-ui, sans-serif;
    pointer-events: none;
    transition: opacity 0.32s cubic-bezier(0.85, 0, 0.15, 1);
  }}
  .bklit-sankey-label.val {{
    fill: {text_muted};
    font-size: 10px;
    font-family: ui-monospace, monospace;
    opacity: 0.65;
  }}
  .bklit-sankey-label.is-dim {{ opacity: 0.38; }}
  .bklit-sankey-label.val.is-dim {{ opacity: 0.25; }}
  .bklit-link {{
    fill: none;
    stroke-opacity: 0.55;
    cursor: pointer;
    transition: stroke-opacity 0.32s cubic-bezier(0.85, 0, 0.15, 1);
  }}
  .bklit-link.is-dim {{ stroke-opacity: 0.1; }}
  .bklit-link.is-hi {{ stroke-opacity: 0.72; }}
  .bklit-node-rect {{
    transition: opacity 0.32s cubic-bezier(0.85, 0, 0.15, 1);
  }}
  .bklit-node-rect.is-dim {{ opacity: 0.38; }}
  .bklit-node-rect.is-hi {{ opacity: 1; }}
</style>
<script src="https://cdn.jsdelivr.net/npm/d3@7/dist/d3.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/d3-sankey@0.12.3/dist/d3-sankey.min.js"></script>
</head>
<body>
<div class="bklit-sankey-wrap" id="{chart_id}">
  <svg class="bklit-sankey-svg" id="{chart_id}-svg"></svg>
  <div class="bklit-sankey-tip" id="{chart_id}-tip">
    <div class="lbl" id="{chart_id}-tip-lbl"></div>
    <div class="val" id="{chart_id}-tip-val"></div>
  </div>
</div>
<script>
(function() {{
  var DATA = {data_json};
  var CHART_H = {height};
  var wrap = document.getElementById("{chart_id}");
  var svgEl = document.getElementById("{chart_id}-svg");
  var tip = document.getElementById("{chart_id}-tip");
  var tipLbl = document.getElementById("{chart_id}-tip-lbl");
  var tipVal = document.getElementById("{chart_id}-tip-val");

  var ANIM_MS = 1100;
  var SPRING_BOUNCE = 0.6;
  var NODE_WIDTH = 16;
  var NODE_PAD = 24;
  var MARGIN = {{ top: 40, right: 180, bottom: 40, left: 180 }};

  function nodeColor(i) {{
    var n = DATA.nodes[i];
    return (n && n.color) ? n.color : "#a855f7";
  }}

  function springCurve(durationSec, bounce) {{
    var mass = 1;
    var w = (2 * Math.PI) / durationSec;
    var stiffness = w * w * mass;
    var dampRatio = Math.max(0.05, 0.2 + (1 - bounce) * 0.75);
    var damping = 2 * dampRatio * Math.sqrt(stiffness * mass);
    var steps = 120;
    var dt = durationSec / steps;
    var pos = 0, vel = 0;
    var pts = [];
    for (var i = 0; i <= steps; i++) {{
      pts.push({{ t: i / steps, y: pos }});
      var f = -stiffness * (pos - 1);
      var d = -damping * vel;
      vel += ((f + d) / mass) * dt;
      pos += vel * dt;
    }}
    return function(t) {{
      t = Math.max(0, Math.min(1, t));
      for (var j = 1; j < pts.length; j++) {{
        if (t <= pts[j].t) {{
          var a = pts[j - 1], b = pts[j];
          var r = (t - a.t) / (b.t - a.t || 1);
          return a.y + (b.y - a.y) * r;
        }}
      }}
      return pts[pts.length - 1].y;
    }};
  }}

  var springEase = springCurve(ANIM_MS / 1000, SPRING_BOUNCE);
  var hoveredNode = null;
  var hoveredLink = null;
  var rafIds = [];
  var linkEls = [];
  var nodeEls = [];
  var labelEls = [];
  var graph = null;
  var tipVisible = false;
  var tipText = "";
  var clearHoverTimer = null;

  function cancelAnims() {{
    rafIds.forEach(cancelAnimationFrame);
    rafIds = [];
  }}

  function animateValue(from, to, delayMs, durationMs, onUpdate, onDone) {{
    var start = null;
    function frame(ts) {{
      if (!start) start = ts;
      var elapsed = ts - start - delayMs;
      if (elapsed < 0) {{ rafIds.push(requestAnimationFrame(frame)); return; }}
      var t = Math.min(1, elapsed / durationMs);
      var v = from + (to - from) * springEase(t);
      onUpdate(v);
      if (t < 1) rafIds.push(requestAnimationFrame(frame));
      else if (onDone) onDone();
    }}
    rafIds.push(requestAnimationFrame(frame));
  }}

  function showTip(x, y, lbl, val) {{
    var txt = lbl + "|" + val;
    if (tipText !== txt) {{
      tipLbl.textContent = lbl;
      tipVal.textContent = val;
      tipText = txt;
    }}
    tip.style.transform = "translate3d(" + x + "px," + (y - 12) + "px,0) translate(-50%,-100%)";
    if (!tipVisible) {{
      tip.classList.add("visible");
      tipVisible = true;
    }}
  }}

  function hideTip() {{
    tip.classList.remove("visible");
    tipVisible = false;
    tipText = "";
  }}

  function tipAt(ev, lbl, val) {{
    var r = wrap.getBoundingClientRect();
    showTip(ev.clientX - r.left, ev.clientY - r.top, lbl, val);
  }}

  function isNodeConnected(nodeIdx) {{
    if (hoveredNode === nodeIdx) return true;
    if (hoveredLink !== null && graph) {{
      var lk = graph.links[hoveredLink];
      return lk && (lk.source.index === nodeIdx || lk.target.index === nodeIdx);
    }}
    if (hoveredNode !== null && graph) {{
      return graph.links.some(function(lk) {{
        return (lk.source.index === hoveredNode && lk.target.index === nodeIdx) ||
               (lk.target.index === hoveredNode && lk.source.index === nodeIdx);
      }});
    }}
    return false;
  }}

  function isLinkHighlighted(i) {{
    if (hoveredLink === i) return true;
    if (hoveredNode !== null && graph) {{
      var lk = graph.links[i];
      return lk && (lk.source.index === hoveredNode || lk.target.index === hoveredNode);
    }}
    return false;
  }}

  var fadeRaf = null;
  function updateFade() {{
    if (fadeRaf) return;
    fadeRaf = requestAnimationFrame(function() {{
      fadeRaf = null;
      var any = hoveredNode !== null || hoveredLink !== null;
      linkEls.forEach(function(el, i) {{
        if (!el) return;
        var hi = isLinkHighlighted(i);
        el.classList.toggle("is-hi", any && hi);
        el.classList.toggle("is-dim", any && !hi);
      }});
      nodeEls.forEach(function(item) {{
        if (!item) return;
        var hi = isNodeConnected(item.index);
        item.rect.classList.toggle("is-hi", any && hi);
        item.rect.classList.toggle("is-dim", any && !hi);
        item.labels.forEach(function(lbl, j) {{
          lbl.classList.toggle("is-dim", any && !hi);
        }});
      }});
    }});
  }}

  function setHover(node, link) {{
    clearTimeout(clearHoverTimer);
    if (hoveredNode === node && hoveredLink === link) return;
    hoveredNode = node;
    hoveredLink = link;
    updateFade();
  }}

  function scheduleClearHover() {{
    clearTimeout(clearHoverTimer);
    clearHoverTimer = setTimeout(function() {{
      setHover(null, null);
      hideTip();
    }}, 48);
  }}

  function buildChart() {{
    cancelAnims();
    linkEls = [];
    nodeEls = [];
    labelEls = [];

    var w = wrap.clientWidth || 800;
    var h = CHART_H;
    svgEl.setAttribute("width", w);
    svgEl.setAttribute("height", h);
    svgEl.innerHTML = "";

    var svg = d3.select(svgEl);
    var innerW = w - MARGIN.left - MARGIN.right;
    var innerH = h - MARGIN.top - MARGIN.bottom;

    var sankeyGen = d3.sankey()
      .nodeWidth(NODE_WIDTH)
      .nodePadding(NODE_PAD)
      .nodeAlign(d3.sankeyCenter)
      .extent([[0, 0], [innerW, innerH]]);

    var nodes = DATA.nodes.map(function(n) {{ return Object.assign({{}}, n); }});
    var links = DATA.links.map(function(l) {{ return Object.assign({{}}, l); }});
    graph = sankeyGen({{ nodes: nodes, links: links }});

    var defs = svg.append("defs");
    graph.links.forEach(function(lk, i) {{
      var sid = lk.source.index;
      var tid = lk.target.index;
      var g = defs.append("linearGradient")
        .attr("id", "{chart_id}-lg-" + i)
        .attr("gradientUnits", "userSpaceOnUse")
        .attr("x1", lk.source.x1)
        .attr("x2", lk.target.x0)
        .attr("y1", 0)
        .attr("y2", 0);
      g.append("stop").attr("offset", "0%").attr("stop-color", nodeColor(sid));
      g.append("stop").attr("offset", "100%").attr("stop-color", nodeColor(tid));
    }});

    var gRoot = svg.append("g").attr("transform", "translate(" + MARGIN.left + "," + MARGIN.top + ")");
    var linkLayer = gRoot.append("g").attr("class", "links");
    var nodeLayer = gRoot.append("g").attr("class", "nodes");
    var labelLayer = gRoot.append("g").attr("class", "labels");
    var linkPath = d3.sankeyLinkHorizontal();

    graph.links.forEach(function(lk, i) {{
      var pathD = linkPath(lk);
      if (!pathD) {{ linkEls[i] = null; return; }}
      var pathEl = linkLayer.append("path")
        .attr("class", "bklit-link")
        .attr("data-link", i)
        .attr("d", pathD)
        .attr("stroke", "url(#{chart_id}-lg-" + i + ")")
        .attr("stroke-width", Math.max(1, lk.width));

      linkEls[i] = pathEl.node();
      var len = pathEl.node().getTotalLength();
      pathEl
        .attr("stroke-dasharray", len + " " + len)
        .attr("stroke-dashoffset", len);

      var linkDelay = ANIM_MS * 0.2 + (i / graph.links.length) * ANIM_MS * 0.32;
      animateValue(len, 0, linkDelay, ANIM_MS * 0.8, function(v) {{
        pathEl.attr("stroke-dashoffset", v);
      }});

      pathEl
        .on("mouseenter", function(ev) {{
          setHover(null, i);
          tipAt(ev, lk.source.name + " → " + lk.target.name, lk.value.toLocaleString("pt-PT") + " casos");
        }})
        .on("mousemove", function(ev) {{
          tipAt(ev, lk.source.name + " → " + lk.target.name, lk.value.toLocaleString("pt-PT") + " casos");
        }})
        .on("mouseleave", function() {{
          scheduleClearHover();
        }});
    }});

    graph.nodes.forEach(function(nd, i) {{
      var x = nd.x0;
      var y = nd.y0;
      var nw = nd.x1 - nd.x0;
      var nh = nd.y1 - nd.y0;
      var left = x < innerW / 2;
      var fill = nodeColor(i);

      var gNode = nodeLayer.append("g")
        .attr("transform", "translate(" + x + "," + (y + nh) + ") scale(1,0)")
        .style("cursor", "pointer");

      var rect = gNode.append("rect")
        .attr("class", "bklit-node-rect")
        .attr("x", 0)
        .attr("y", -nh)
        .attr("width", nw)
        .attr("height", nh)
        .attr("rx", 4)
        .attr("fill", fill)
        .style("opacity", 0);

      var nodeDelay = (i / graph.nodes.length) * ANIM_MS * 0.24;
      animateValue(0, 1, nodeDelay, ANIM_MS * 0.6, function(v) {{
        gNode.attr("transform", "translate(" + x + "," + (y + nh) + ") scale(1," + v + ")");
        rect.style("opacity", v);
      }}, function() {{
        rect.style("opacity", null);
      }});

      var displayVal = 0;
      graph.links.forEach(function(lk) {{
        if (lk.source.index === i) displayVal += lk.value;
        if (lk.target.index === i) displayVal += lk.value;
      }});

      var nameX = left ? x - 12 : x + nw + 12;
      var nameAnchor = left ? "end" : "start";
      var nameLbl = labelLayer.append("text")
        .attr("class", "bklit-sankey-label")
        .attr("x", nameX)
        .attr("y", y + nh / 2 - 4)
        .attr("text-anchor", nameAnchor)
        .style("opacity", 0)
        .text(nd.name);
      var valLbl = labelLayer.append("text")
        .attr("class", "bklit-sankey-label val")
        .attr("x", nameX)
        .attr("y", y + nh / 2 + 10)
        .attr("text-anchor", nameAnchor)
        .style("opacity", 0)
        .text(displayVal.toLocaleString("pt-PT"));

      var lblDelay = nodeDelay + ANIM_MS * 0.18;
      animateValue(0, 1, lblDelay, ANIM_MS * 0.35, function(v) {{
        nameLbl.style("opacity", v);
        valLbl.style("opacity", v * 0.65);
      }}, function() {{
        nameLbl.style("opacity", null);
        valLbl.style("opacity", null);
      }});

      gNode
        .on("mouseenter", function(ev) {{
          setHover(i, null);
          tipAt(ev, nd.name, displayVal.toLocaleString("pt-PT") + " casos");
        }})
        .on("mousemove", function(ev) {{
          tipAt(ev, nd.name, displayVal.toLocaleString("pt-PT") + " casos");
        }})
        .on("mouseleave", function() {{
          scheduleClearHover();
        }});

      nodeEls[i] = {{ index: i, rect: rect.node(), labels: [nameLbl.node(), valLbl.node()] }};
    }});

    gRoot.on("mouseleave", function() {{
      clearTimeout(clearHoverTimer);
      setHover(null, null);
      hideTip();
    }});
  }}

  buildChart();
}})();
</script>
</body>
</html>
        """,
        height=height,
        scrolling=False,
    )


def render_linear_iso_bars(
    labels: list[str],
    values: list[float],
    colors: list[str] | None = None,
    *,
    height: int = 400,
    value_prefix: str = "€",
) -> None:
    """Barras isométricas 2.5D (CSS 3D + proximidade) — insp. Linear FIG 0.4."""
    if not labels:
        return
    if colors is None:
        colors = [NEON["primary"]] * len(labels)
    items = [
        {"label": lab, "value": float(val), "color": col}
        for lab, val, col in zip(labels, values, colors)
    ]
    chart_id = f"liso_{abs(hash(json.dumps(items, sort_keys=True))) & 0xFFFFFF:06x}"
    items_json = json.dumps(items, ensure_ascii=False)
    prefix_json = json.dumps(value_prefix)

    components.html(
        f"""
<!DOCTYPE html>
<html lang="pt">
<head>
<meta charset="utf-8"/>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 100%;
    height: 100%;
    overflow: hidden;
    background: transparent;
    font-family: Inter, system-ui, sans-serif;
  }}
  .liso-wrap {{
    width: 100%;
    height: 100%;
    background: #18191B;
    border: 1px solid rgba(183, 148, 244, 0.12);
    border-radius: 10px;
    overflow: hidden;
  }}
  .liso-layout {{
    display: flex;
    width: 100%;
    height: 100%;
    min-height: 0;
  }}
  .liso-chart-area {{
    flex: 1;
    min-width: 0;
    position: relative;
    height: 100%;
    overflow: hidden;
  }}
  .liso-scene {{
    width: 100%;
    height: 100%;
    perspective: 1600px;
    perspective-origin: 50% 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: grab;
    user-select: none;
    touch-action: none;
    background:
      linear-gradient(rgba(255,255,255,0.04) 1px, transparent 1px) 0 100% / 100% 28px,
      radial-gradient(ellipse at 46% 100%, rgba(255,255,255,0.04), transparent 62%);
  }}
  .liso-scene.is-dragging {{
    cursor: grabbing;
  }}
  .liso-world {{
    position: relative;
    display: flex;
    align-items: flex-end;
    gap: var(--gap, 12px);
    height: 178px;
    padding-bottom: 2px;
    transform-style: preserve-3d;
    will-change: transform;
  }}
  .liso-slot {{
    position: relative;
    flex-shrink: 0;
    transform-style: preserve-3d;
  }}
  .liso-focus-beam {{
    position: absolute;
    left: 0;
    bottom: 0;
    width: var(--beam-w, 14px);
    height: 100%;
    pointer-events: none;
    opacity: 0;
    transform-origin: bottom left;
    transform-style: preserve-3d;
    border: 1px solid rgba(255,255,255,0.14);
    background: rgba(255,255,255,0.055);
    border-radius: 2px;
  }}
  .liso-bar3d {{
    --bar-w: 14px;
    --depth: 8px;
    --color: #73bf69;
    --color-dark: #4f8f49;
    --color-light: #8fd888;
    position: relative;
    width: var(--bar-w);
    transform-origin: bottom center;
    transform-style: preserve-3d;
    will-change: transform, opacity, filter;
  }}
  .liso-bar3d .face {{
    position: absolute;
    backface-visibility: hidden;
  }}
  .liso-bar3d .f-front {{
    width: var(--bar-w);
    height: 100%;
    background: var(--color);
    transform: translateZ(calc(var(--depth) * 0.5));
    border: 1px solid rgba(255,255,255,0.11);
    border-radius: 1px;
    box-shadow: inset 0 0 0 1px rgba(255,255,255,0.03);
  }}
  .liso-bar3d .f-edge {{
    width: var(--depth);
    height: 100%;
    left: var(--bar-w);
    background: var(--color-dark);
    transform: rotateY(90deg);
    transform-origin: left center;
    border: 1px solid rgba(255,255,255,0.06);
    opacity: 0.9;
  }}
  .liso-bar3d .f-top {{
    width: var(--bar-w);
    height: var(--depth);
    top: 0;
    left: 0;
    background: var(--color-light);
    transform: rotateX(90deg) translateY(calc(var(--depth) * -0.5));
    transform-origin: bottom center;
    border: 1px solid rgba(255,255,255,0.1);
    opacity: 0.95;
    background-image: radial-gradient(rgba(255,255,255,0.18) 0.55px, transparent 0.55px);
    background-size: 3px 3px;
  }}
  .liso-bar3d .f-back {{
    width: var(--bar-w);
    height: 100%;
    background: var(--color-dark);
    transform: translateZ(calc(var(--depth) * -0.5));
    border: 1px solid rgba(255,255,255,0.05);
    opacity: 0.78;
  }}
  .liso-legend {{
    width: 148px;
    flex-shrink: 0;
    padding: 14px 12px 14px 8px;
    overflow-y: auto;
    border-left: 1px solid rgba(255, 255, 255, 0.06);
    scrollbar-width: thin;
  }}
  .liso-legend-item {{
    display: flex;
    align-items: flex-start;
    gap: 7px;
    padding: 5px 0;
    font-size: 10px;
    line-height: 1.35;
    color: rgba(226, 232, 240, 0.72);
    cursor: pointer;
  }}
  .liso-legend-item .swatch {{
    width: 8px;
    height: 8px;
    border-radius: 2px;
    flex-shrink: 0;
    margin-top: 2px;
  }}
  .liso-legend-item .lbl {{
    flex: 1;
    min-width: 0;
    word-break: break-word;
  }}
  .liso-tip {{
    position: absolute;
    left: 50%;
    bottom: 10px;
    transform: translateX(-50%) translateY(4px);
    font-size: 11px;
    color: rgba(226, 232, 240, 0.92);
    white-space: nowrap;
    pointer-events: none;
    opacity: 0;
    transition: opacity 0.42s cubic-bezier(0.22, 1, 0.36, 1),
                transform 0.42s cubic-bezier(0.22, 1, 0.36, 1);
  }}
  .liso-wrap.has-hover .liso-tip {{
    opacity: 1;
    transform: translateX(-50%) translateY(0);
  }}
  .liso-orbit-hint {{
    position: absolute;
    top: 8px;
    right: 10px;
    font-size: 9px;
    letter-spacing: 0.02em;
    color: rgba(226, 232, 240, 0.38);
    pointer-events: none;
    user-select: none;
  }}
</style>
</head>
<body>
<div class="liso-wrap" id="{chart_id}">
  <div class="liso-layout">
    <div class="liso-chart-area">
      <div class="liso-scene">
        <div class="liso-world" id="{chart_id}-world">
          <div class="liso-focus-beam" id="{chart_id}-beam"></div>
        </div>
      </div>
      <div class="liso-tip" id="{chart_id}-tip"></div>
      <div class="liso-orbit-hint">↻ arrastar · duplo-clique repor</div>
    </div>
    <div class="liso-legend" id="{chart_id}-legend"></div>
  </div>
</div>
<script>
(function () {{
  var items = {items_json};
  var prefix = {prefix_json};
  var wrap = document.getElementById("{chart_id}");
  var world = document.getElementById("{chart_id}-world");
  var beam = document.getElementById("{chart_id}-beam");
  var tip = document.getElementById("{chart_id}-tip");
  var legend = document.getElementById("{chart_id}-legend");
  var chartArea = wrap.querySelector(".liso-chart-area");
  var scene = wrap.querySelector(".liso-scene");
  if (!wrap || !world || !beam || !legend || !items.length || !scene) return;

  var rotX = 0;
  var rotY = 0;
  var isDragging = false;
  var dragPointerId = null;
  var lastDragX = 0;
  var lastDragY = 0;

  function clamp(v, lo, hi) {{
    return Math.max(lo, Math.min(hi, v));
  }}

  function applyWorldRotation() {{
    world.style.transform = "rotateX(" + rotX.toFixed(2) + "deg) rotateY(" + rotY.toFixed(2) + "deg)";
  }}

  applyWorldRotation();

  var maxV = 0;
  items.forEach(function (d) {{ if (d.value > maxV) maxV = d.value; }});
  if (!maxV) maxV = 1;

  var maxPx = 156;
  var barNodes = [];
  var n = items.length;
  var barW = Math.max(12, Math.min(18, Math.floor(240 / Math.max(n, 1))));
  var depth = Math.max(6, Math.min(10, Math.round(barW * 0.52)));
  var gap = 10;
  world.style.setProperty("--gap", gap + "px");
  beam.style.setProperty("--beam-w", barW + "px");

  function shade(hex, factor) {{
    var h = hex.replace("#", "");
    var r = parseInt(h.slice(0, 2), 16);
    var g = parseInt(h.slice(2, 4), 16);
    var b = parseInt(h.slice(4, 6), 16);
    r = Math.max(0, Math.min(255, Math.round(r * factor)));
    g = Math.max(0, Math.min(255, Math.round(g * factor)));
    b = Math.max(0, Math.min(255, Math.round(b * factor)));
    return "#" + [r, g, b].map(function (v) {{ return v.toString(16).padStart(2, "0"); }}).join("");
  }}

  function fmt(v) {{
    return prefix + v.toLocaleString("pt-PT", {{ maximumFractionDigits: 0 }});
  }}

  function smoothstep(t) {{
    t = Math.max(0, Math.min(1, t));
    return t * t * (3 - 2 * t);
  }}

  function waveInfluence(i, focus) {{
    var d = Math.abs(i - focus);
    var span = 3.35;
    if (d >= span) return 0;
    var t = 1 - d / span;
    var core = smoothstep(t);
    return core * Math.exp(-(d * d) / 2.15);
  }}

  items.forEach(function (item, i) {{
    var hPx = Math.max(18, Math.round((item.value / maxV) * maxPx));
    var slot = document.createElement("div");
    slot.className = "liso-slot";

    var bar = document.createElement("div");
    bar.className = "liso-bar3d";
    bar.style.height = hPx + "px";
    bar.style.setProperty("--bar-w", barW + "px");
    bar.style.setProperty("--depth", depth + "px");
    bar.style.setProperty("--color", item.color);
    bar.style.setProperty("--color-dark", shade(item.color, 0.58));
    bar.style.setProperty("--color-light", shade(item.color, 1.18));
    bar.style.opacity = "0";
    bar.style.transition = "opacity 0.7s cubic-bezier(0.22,1,0.36,1) " + (0.08 + i * 0.04) + "s";
    bar.innerHTML = '<div class="face f-front"></div><div class="face f-edge"></div><div class="face f-top"></div><div class="face f-back"></div>';
    slot.appendChild(bar);
    world.appendChild(slot);
    requestAnimationFrame(function () {{ bar.style.opacity = "1"; }});

    barNodes.push({{ el: bar, slot: slot, index: i }});

    var leg = document.createElement("div");
    leg.className = "liso-legend-item";
    leg.dataset.index = String(i);
    var swatch = document.createElement("span");
    swatch.className = "swatch";
    swatch.style.background = item.color;
    var lbl = document.createElement("span");
    lbl.className = "lbl";
    lbl.textContent = item.label;
    leg.appendChild(swatch);
    leg.appendChild(lbl);
    legend.appendChild(leg);
  }});

  var legendItems = legend.querySelectorAll(".liso-legend-item");
  var focusCurrent = 0;
  var focusTarget = 0;
  var barInfl = items.map(function () {{ return 0; }});
  var isActive = false;
  var lastTipIndex = -1;
  var lastFrame = performance.now();

  function barCenters() {{
    return barNodes.map(function (n) {{
      var r = n.el.getBoundingClientRect();
      return r.left + r.width * 0.5;
    }});
  }}

  function indexFromClientX(clientX) {{
    var centers = barCenters();
    if (!centers.length) return 0;
    if (clientX <= centers[0]) return 0;
    if (clientX >= centers[centers.length - 1]) return centers.length - 1;
    for (var i = 0; i < centers.length - 1; i++) {{
      if (clientX >= centers[i] && clientX <= centers[i + 1]) {{
        var t = (clientX - centers[i]) / (centers[i + 1] - centers[i]);
        return i + t;
      }}
    }}
    return 0;
  }}

  function focusLocalX(focus) {{
    if (!barNodes.length) return 0;
    var lo = Math.max(0, Math.min(barNodes.length - 1, Math.floor(focus)));
    var hi = Math.min(barNodes.length - 1, lo + 1);
    var t = focus - lo;
    var xLo = barNodes[lo].slot.offsetLeft;
    var xHi = barNodes[hi].slot.offsetLeft;
    return xLo * (1 - t) + xHi * t;
  }}

  function setFocus(index, active) {{
    focusTarget = clamp(index, 0, items.length - 1);
    isActive = active;
    wrap.classList.toggle("has-hover", active);
  }}

  function renderFrame(now) {{
    var dt = Math.min(40, now - lastFrame);
    lastFrame = now;
    var alpha = 1 - Math.pow(0.0008, dt / 16.67);
    var focusK = 1 - Math.pow(0.00004, dt / 16.67);
    var barK = 1 - Math.pow(0.00012, dt / 16.67);

    focusCurrent += (focusTarget - focusCurrent) * focusK * 0.42;
    if (!isActive) {{
      focusCurrent += (0 - focusCurrent) * focusK * 0.18;
      if (Math.abs(focusCurrent) < 0.004) focusCurrent = 0;
    }}

    var nearest = Math.round(focusCurrent);
    var peakInfl = isActive ? waveInfluence(nearest, focusCurrent) : 0;
    var beamOp = isActive ? 0.22 + peakInfl * 0.78 : 0;
    beam.style.opacity = String(beamOp);
    beam.style.transform = "translateX(" + focusLocalX(focusCurrent) + "px)";

    barNodes.forEach(function (node, i) {{
      var target = isActive ? waveInfluence(i, focusCurrent) : 0;
      var dist = Math.abs(i - focusCurrent);
      var lag = 0.22 + Math.min(dist, 4.5) * 0.11;
      barInfl[i] += (target - barInfl[i]) * barK * lag;
      if (!isActive) barInfl[i] += (0 - barInfl[i]) * barK * 0.14;

      var inf = barInfl[i];
      var lift = inf * 14;
      var z = inf * 10;
      var scale = 1 + inf * 0.07;
      var op = (isActive || inf > 0.008) ? (0.34 + inf * 0.66) : 1;
      var bright = 1 + inf * 0.18;
      node.el.style.transform =
        "translateY(" + (-lift).toFixed(2) + "px) translateZ(" + z.toFixed(2) +
        "px) scaleY(" + scale.toFixed(4) + ")";
      node.el.style.opacity = op.toFixed(3);
      node.el.style.filter = "brightness(" + bright.toFixed(3) + ")";
      node.slot.style.zIndex = String(Math.round(inf * 100));
    }});

    legendItems.forEach(function (el, i) {{
      var inf = barInfl[i];
      el.style.opacity = isActive || inf > 0.02 ? (0.28 + inf * 0.72).toFixed(3) : "1";
      el.style.color = inf > 0.42 ? "#e2e8f0" : "rgba(226, 232, 240, 0.72)";
    }});

    if (isActive && nearest !== lastTipIndex) {{
      lastTipIndex = nearest;
      tip.textContent = items[nearest].label + " · " + fmt(items[nearest].value);
    }}
    if (!isActive) lastTipIndex = -1;

    requestAnimationFrame(renderFrame);
  }}

  chartArea.addEventListener("mousemove", function (e) {{
    if (!isDragging) setFocus(indexFromClientX(e.clientX), true);
  }});
  chartArea.addEventListener("mouseleave", function () {{
    setFocus(0, false);
    tip.textContent = "";
  }});

  scene.addEventListener("pointerdown", function (e) {{
    if (e.button !== 0) return;
    isDragging = true;
    dragPointerId = e.pointerId;
    lastDragX = e.clientX;
    lastDragY = e.clientY;
    scene.classList.add("is-dragging");
    if (scene.setPointerCapture) scene.setPointerCapture(e.pointerId);
  }});

  scene.addEventListener("pointermove", function (e) {{
    if (!isDragging || e.pointerId !== dragPointerId) return;
    var dx = e.clientX - lastDragX;
    var dy = e.clientY - lastDragY;
    lastDragX = e.clientX;
    lastDragY = e.clientY;
    rotY += dx * 0.38;
    rotX -= dy * 0.3;
    rotX = clamp(rotX, 4, 72);
    rotY = clamp(rotY, -88, 88);
    applyWorldRotation();
  }});

  function endOrbitDrag(e) {{
    if (!isDragging) return;
    if (e && e.pointerId !== dragPointerId) return;
    isDragging = false;
    dragPointerId = null;
    scene.classList.remove("is-dragging");
    if (scene.releasePointerCapture && e) {{
      try {{ scene.releasePointerCapture(e.pointerId); }} catch (err) {{}}
    }}
  }}

  scene.addEventListener("pointerup", endOrbitDrag);
  scene.addEventListener("pointercancel", endOrbitDrag);
  scene.addEventListener("lostpointercapture", endOrbitDrag);

  scene.addEventListener("dblclick", function () {{
    rotX = 0;
    rotY = 0;
    applyWorldRotation();
  }});

  legend.addEventListener("mousemove", function (e) {{
    var item = e.target.closest(".liso-legend-item");
    if (!item) return;
    setFocus(parseFloat(item.dataset.index), true);
  }});
  legend.addEventListener("mouseleave", function () {{
    setFocus(0, false);
    tip.textContent = "";
  }});

  requestAnimationFrame(renderFrame);
}})();
</script>
</body>
</html>
        """,
        height=height,
        scrolling=False,
    )


def chart_defaults(fig, height=350):
    """Layout Neon-style: grid opaco, sem glow, tipografia Inter + legendas mono."""
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor=NEON["surface"],
        font=dict(family="Inter, system-ui, sans-serif", color=NEON["text"], size=12),
        margin=dict(t=36, b=52, l=52, r=20),
        hovermode="x unified",
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.22,
            xanchor="right",
            x=1,
            bgcolor="rgba(0,0,0,0)",
            font=dict(family="ui-monospace, monospace", size=11, color=NEON["legend"]),
        ),
        hoverlabel=dict(
            bgcolor=NEON["surface_deep"],
            bordercolor=NEON["border"],
            font=dict(family="ui-monospace, monospace", size=11, color=NEON["text"]),
        ),
    )
    axis_style = dict(
        showgrid=True,
        gridcolor=NEON["grid"],
        gridwidth=1,
        showline=False,
        zeroline=False,
        tickfont=dict(color=NEON["axis"], size=11),
        title_font=dict(color=NEON["text_muted"], size=11),
    )
    fig.update_xaxes(**axis_style)
    fig.update_yaxes(**axis_style)
    return fig


def add_kpi_anomaly_zones(fig, df_kpi: pd.DataFrame, window: int = 14):
    """Sombreia intervalos contínuos onde |x - média_móvel| > 2*desvio_móvel."""
    kpi_palette = NEON_SERIES[:5]
    dates = df_kpi.index
    for i, kpi in enumerate(df_kpi.columns):
        series = df_kpi[kpi].astype(float)
        rolling_mean = series.rolling(window, min_periods=max(5, window // 2)).mean()
        rolling_std = series.rolling(window, min_periods=max(5, window // 2)).std()
        z_upper = rolling_mean + 2 * rolling_std
        z_lower = rolling_mean - 2 * rolling_std
        anomaly_mask = (series > z_upper) | (series < z_lower)
        anomaly_mask = anomaly_mask.fillna(False)

        fig.add_trace(
            go.Scatter(
                x=dates,
                y=series,
                name=kpi,
                line=dict(color=kpi_palette[i % len(kpi_palette)], width=1.5, shape="hv"),
                opacity=0.92,
            )
        )

        in_zone = False
        zone_start = None
        for j, (ts, is_anom) in enumerate(zip(dates, anomaly_mask)):
            if bool(is_anom) and not in_zone:
                zone_start = ts
                in_zone = True
            elif (not bool(is_anom)) and in_zone:
                fig.add_vrect(
                    x0=zone_start,
                    x1=ts,
                    fillcolor="rgba(239,68,68,0.12)",
                    layer="below",
                    line_width=0,
                )
                in_zone = False
        if in_zone and zone_start is not None:
            fig.add_vrect(
                x0=zone_start,
                x1=dates[-1],
                fillcolor="rgba(239,68,68,0.12)",
                layer="below",
                line_width=0,
            )


D = generate_data()

active_idx = sync_nav_state()
nav = NAV_PAGES[active_idx]
inject_collaboration_sidebar_styles()
inject_collaboration_intel_script()

with st.sidebar:
    collaboration_sidebar_fragment(D)

render_interactive_curtain()
_notif_feed, _notif_total = build_notification_feed(D, active_idx)
render_notification_panel(_notif_feed, _notif_total)
fin_dock_fragment(D, active_idx)
render_kkpk_nav_transition()
render_nav_bridge()
render_upperquad_transitions()

render_brand_logo()
render_inkwell_hub(active_idx, height=580)

# ═══════════════════════════════════════════════════════════════════════════
# PÁGINA 1 — PRODUÇÃO
# ═══════════════════════════════════════════════════════════════════════════
if nav == NAV_PAGES[0]:
    st.markdown('<div class="tab-header">Produção</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="tab-subheader">Execução de fabrico, lotes, AQL e inspeção total na planta</div>',
        unsafe_allow_html=True,
    )

    df_prod = D["daily_production"]
    last_prod = int(df_prod["producao"].iloc[-1])
    defect_today = float(df_prod["defeito_pct"].iloc[-1])
    defect_prev = float(df_prod["defeito_pct"].iloc[-30])
    uptime = D["uptime_pct"]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Produção diária (unidades)", f"{last_prod:,}", f"{last_prod - 50000:+,} vs meta 50k")
    c2.metric("Taxa de defeito (%)", f"{defect_today:.2f}", f"{defect_today - defect_prev:+.2f} vs há 30 dias", delta_color="inverse")
    c3.metric("AQL (índice)", f"{D['aql_score']:.2f}", "Meta < 1,5")
    c4.metric("Uptime (%)", f"{uptime:.1f}%", "+0,3 pp vs média trimestral")

    st.markdown('<div class="section-title">Produção diária e meta (12 meses)</div>', unsafe_allow_html=True)
    fig_prod = go.Figure()
    fig_prod.add_trace(
        go.Scatter(
            x=df_prod["data"],
            y=df_prod["producao"],
            name="Produção real",
            mode="lines",
            fill="tozeroy",
            fillcolor="rgba(115,191,105,0.15)",
            line=dict(color=NEON["primary"], width=1.5, shape="hv"),
        )
    )
    fig_prod.add_trace(
        go.Scatter(
            x=df_prod["data"],
            y=df_prod["target"],
            name="Meta diária (50k)",
            line=dict(color=NEON["orange"], width=1.5, dash="dash"),
            fill="tozeroy",
            fillcolor="rgba(232, 145, 45, 0.10)",
        )
    )
    fig_prod.update_xaxes(title="Data")
    fig_prod.update_yaxes(title="Unidades")
    chart_defaults(fig_prod, height=300)
    st.plotly_chart(fig_prod, use_container_width=True)

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown('<div class="section-title">Taxa de defeito por linha × mês (%)</div>', unsafe_allow_html=True)
        fig_heat = go.Figure(
            go.Heatmap(
                z=D["defect_heatmap"].values,
                x=MONTHS_PT,
                y=D["defect_heatmap"].index.tolist(),
                colorscale=[
                    [0.0, "#2C6D4C"],
                    [0.35, "#28B875"],
                    [0.65, "#f0f075"],
                    [1.0, "#ff4c79"],
                ],
                text=np.round(D["defect_heatmap"].values, 2),
                texttemplate="%{text}",
                colorbar=dict(tickcolor=NEON["axis"], tickfont=dict(color=NEON["axis"])),
            )
        )
        chart_defaults(fig_heat, height=280)
        st.plotly_chart(fig_heat, use_container_width=True)

    with col_b:
        st.markdown('<div class="section-title">Estado dos lotes por mês</div>', unsafe_allow_html=True)
        df_batch = D["batch_status"]
        colors = {"Aprovado": "#73bf69", "Pendente": "#f0f075", "Rejeitado": "#ff4c79"}
        fig_batch = go.Figure()
        for col_name, color in colors.items():
            fig_batch.add_trace(go.Bar(name=col_name, x=MONTHS_PT, y=df_batch[col_name], marker_color=color))
        fig_batch.update_layout(barmode="stack")
        chart_defaults(fig_batch, height=280)
        st.plotly_chart(fig_batch, use_container_width=True)

    col_c, col_d = st.columns([1, 2])
    with col_c:
        st.markdown('<div class="section-title">AQL atual (aceitação)</div>', unsafe_allow_html=True)
        aql_val = D["aql_score"]
        fig_aql = go.Figure(
            go.Indicator(
                mode="gauge+number+delta",
                value=aql_val,
                delta={"reference": 1.5, "relative": False, "valueformat": ".2f"},
                number={"valueformat": ".2f", "font": {"size": 30, "color": NEON["accent"]}},
                title={"text": "AQL (meta &lt; 1,5)", "font": {"size": 13, "color": NEON["text_muted"]}},
                gauge={
                    "axis": {"range": [0, 2.5], "tickcolor": NEON["border"]},
                    "bar": {"color": NEON["primary"]},
                    "bgcolor": NEON["surface_deep"],
                    "steps": [
                        {"range": [0, 1.5], "color": "#1f3d2a"},
                        {"range": [1.5, 2.5], "color": "#3d1f1f"},
                    ],
                    "threshold": {
                        "line": {"color": NEON["orange"], "width": 2},
                        "thickness": 0.8,
                        "value": 1.5,
                    },
                },
            )
        )
        fig_aql.update_layout(
            height=240,
            margin=dict(t=48, b=8, l=16, r=16),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor=NEON["surface"],
        )
        st.plotly_chart(fig_aql, use_container_width=True)

    with col_d:
        st.markdown('<div class="section-title">Últimos 10 lotes</div>', unsafe_allow_html=True)
        df_lots = D["batches"].sort_values("Timestamp", ascending=False).reset_index(drop=True)
        st.dataframe(df_lots, use_container_width=True, hide_index=True)


# ═══════════════════════════════════════════════════════════════════════════
# TAB 2
# ═══════════════════════════════════════════════════════════════════════════
elif nav == NAV_PAGES[1]:
    st.markdown('<div class="tab-header">Manutenção preditiva</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="tab-subheader">Ativos críticos, ordens de trabalho e alertas de falha</div>',
        unsafe_allow_html=True,
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Equipamentos monitorizados", "24", "+2 novos sensores")
    c2.metric("Alertas ativos", "8", "+3 vs semana anterior", delta_color="inverse")
    c3.metric("Uptime médio (%)", "96,8%", "+0,5 pp")
    c4.metric("Custo manutenção (€/mês)", "€18 400", "−12% corretiva")

    eq_df = D["equipment"]
    st.markdown('<div class="section-title">Health score — equipamentos críticos</div>', unsafe_allow_html=True)
    eq_cols = st.columns(4)
    for i, row in eq_df.iterrows():
        with eq_cols[i]:
            fig_eq = make_gauge(float(row["health"]), row["equipamento"], threshold=70, suffix="")
            st.plotly_chart(fig_eq, use_container_width=True)

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown('<div class="section-title">Health score vs dias desde última manutenção</div>', unsafe_allow_html=True)
        fig_scat = go.Figure(
            go.Scatter(
                x=eq_df["dias_manut"],
                y=eq_df["health"],
                mode="markers+text",
                marker=dict(
                    size=np.clip(eq_df["custo"] / 35, 12, 42),
                    color=eq_df["health"],
                    colorscale=[[0.0, NEON["alert"]], [0.5, NEON["yellow"]], [1.0, NEON["primary"]]],
                    showscale=True,
                    colorbar=dict(title="Health", tickcolor=NEON["axis"], tickfont=dict(color=NEON["axis"])),
                    line=dict(color=NEON["surface_deep"], width=1),
                ),
                text=eq_df["equipamento"],
                textposition="top center",
                textfont=dict(color=NEON["text"], size=11),
            )
        )
        fig_scat.update_xaxes(title="Dias desde manutenção")
        fig_scat.update_yaxes(title="Health (0–100)")
        chart_defaults(fig_scat, height=300)
        st.plotly_chart(fig_scat, use_container_width=True)

    with col_b:
        st.markdown('<div class="section-title">Eventos de falha: previsto vs real (por mês)</div>', unsafe_allow_html=True)
        df_fail = D["failures"]
        fig_fail = go.Figure()
        fig_fail.add_trace(
            go.Scatter(
                x=df_fail["mes"],
                y=df_fail["previsto"],
                name="Previsto (modelo)",
                mode="lines+markers",
                line=dict(color="#73bf69", width=2.5),
                marker=dict(size=8),
            )
        )
        fig_fail.add_trace(
            go.Scatter(
                x=df_fail["mes"],
                y=df_fail["real"],
                name="Real (activos)",
                mode="lines+markers",
                line=dict(color="#ff4c79", width=2.5, dash="dot"),
                marker=dict(size=8),
            )
        )
        chart_defaults(fig_fail, height=300)
        st.plotly_chart(fig_fail, use_container_width=True)

    st.markdown('<div class="section-title">Custo por tipo de manutenção (€) — correção desce com preditiva</div>', unsafe_allow_html=True)
    df_mc = D["maint_costs"]
    fig_mc = go.Figure()
    mc_colors = {"Preventiva": "#73bf69", "Corretiva": "#ff4c79", "Preditiva": "#00E599"}
    for col_name, color in mc_colors.items():
        fig_mc.add_trace(go.Bar(name=col_name, x=MONTHS_PT, y=df_mc[col_name], marker_color=color))
    fig_mc.update_layout(barmode="group")
    chart_defaults(fig_mc, height=280)
    st.plotly_chart(fig_mc, use_container_width=True)

    st.markdown('<div class="section-title">Alertas recentes</div>', unsafe_allow_html=True)
    df_alerts = D["alerts"].copy()
    st.dataframe(df_alerts, use_container_width=True, hide_index=True)


# ═══════════════════════════════════════════════════════════════════════════
# TAB 3
# ═══════════════════════════════════════════════════════════════════════════
elif nav == NAV_PAGES[2]:
    st.markdown('<div class="tab-header">Qualidade & regulamentar</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="tab-subheader">CAPA, reclamações e ciclo de vida documental</div>',
        unsafe_allow_html=True,
    )

    df_certs_kpi = D["certifications"]
    expiring_90 = int((df_certs_kpi["Dias Restantes"] <= 90).sum())
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("CAPAs abertas", "18", "+3 vs mês anterior", delta_color="inverse")
    c2.metric("Reclamações (mês)", "23", "−5 vs mês anterior")
    c3.metric("Certificações activas", str(len(df_certs_kpi)), "Sem lapsos")
    c4.metric(
        "A expirar (90 dias)",
        str(expiring_90),
        "Planear re-submissão",
        delta_color="inverse",
    )

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown('<div class="section-title">Estado das CAPAs</div>', unsafe_allow_html=True)
        capa = D["capa_status"]
        fig_capa = go.Figure(
            go.Pie(
                labels=list(capa.keys()),
                values=list(capa.values()),
                hole=0.55,
                marker_colors=["#ff4c79", "#f0f075", "#73bf69", "#00E599"],
            )
        )
        fig_capa.update_traces(textinfo="percent+label", textfont_color="#e2e8f0")
        chart_defaults(fig_capa, height=300)
        st.plotly_chart(fig_capa, use_container_width=True)

    with col_b:
        st.markdown('<div class="section-title">Reclamações por mercado × mês</div>', unsafe_allow_html=True)
        df_comp = D["complaints"]
        fig_comp = go.Figure()
        for i, mkt in enumerate(MARKETS_MAIN):
            fig_comp.add_trace(
                go.Bar(name=mkt, x=MONTHS_PT, y=df_comp[mkt], marker_color=MKT_COLORS_MAIN[i])
            )
        fig_comp.update_layout(barmode="stack")
        chart_defaults(fig_comp, height=300)
        st.plotly_chart(fig_comp, use_container_width=True)

    st.markdown('<div class="section-title">Cronograma regulamentar (tipo × mercado, até expiração)</div>', unsafe_allow_html=True)
    df_c = D["certifications"].copy()
    df_c["inicio_dt"] = pd.to_datetime(df_c["Início"])
    df_c["fim_dt"] = pd.to_datetime(df_c["Expira"])
    df_c["label"] = df_c["Mercado"] + " · " + df_c["Certificação"]
    pal = {">6 meses": "#73bf69", "3–6 meses": "#f0f075", "<3 meses": "#ff4c79"}
    fig_gantt = px.timeline(
        df_c,
        x_start="inicio_dt",
        x_end="fim_dt",
        y="label",
        color="Estado",
        color_discrete_map=pal,
        category_orders={"label": df_c.sort_values("fim_dt")["label"].tolist()},
        hover_data={
            "Mercado": True,
            "Certificação": True,
            "Expira": True,
            "Dias Restantes": True,
            "inicio_dt": False,
            "fim_dt": False,
            "label": False,
            "Estado": False,
        },
    )
    fig_gantt.update_traces(marker_line=dict(width=0))
    fig_gantt.update_yaxes(autorange="reversed", title="")
    fig_gantt.update_xaxes(title="Linha temporal")
    chart_defaults(fig_gantt, height=max(320, len(df_c) * 14))
    st.plotly_chart(fig_gantt, use_container_width=True)

    st.markdown('<div class="section-title">Reclamações por tipo e severidade (treemap)</div>', unsafe_allow_html=True)
    df_tree = D["complaint_treemap"]
    fig_tree = px.treemap(
        df_tree,
        path=["Tipo", "Severidade"],
        values="Contagem",
        color="Contagem",
        color_continuous_scale=["#242628", NEON["primary"], NEON["alert"]],
    )
    fig_tree.update_traces(textinfo="label+value", textfont_color="#ffffff")
    chart_defaults(fig_tree, height=320)
    st.plotly_chart(fig_tree, use_container_width=True)


# ═══════════════════════════════════════════════════════════════════════════
# TAB 4
# ═══════════════════════════════════════════════════════════════════════════
elif nav == NAV_PAGES[3]:
    st.markdown('<div class="tab-header">Comercial & parceiros</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="tab-subheader">Receita, pipeline e parceiros de distribuição</div>',
        unsafe_allow_html=True,
    )

    total_rev = int(D["revenue_monthly"].iloc[-1].sum())
    prev_rev = int(D["revenue_monthly"].iloc[-2].sum())
    yoy_growth = 14.3

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Receita mensal (€)", f"€{total_rev:,.0f}", f"€{total_rev - prev_rev:+,.0f} vs mês anterior")
    c2.metric("Crescimento YoY", f"{yoy_growth}%", "+2,1 pp")
    c3.metric("Parceiros activos", "10", "+2 no trimestre")
    c4.metric("Pipeline total (€)", f"€{D['pipeline']['Valor'].iloc[0]:,.0f}", "+€45k esta semana")

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown('<div class="section-title">Receita por país (Maio 2026)</div>', unsafe_allow_html=True)
        rev_last = D["revenue_monthly"].iloc[-1].reset_index()
        rev_last.columns = ["Mercado", "Receita"]
        rev_last = rev_last.sort_values("Receita", ascending=True)
        colors_bar = ["#ffa64c" if m in MARKETS_EXPANSION else "#73bf69" for m in rev_last["Mercado"]]
        render_linear_iso_bars(
            rev_last["Mercado"].tolist(),
            rev_last["Receita"].tolist(),
            colors_bar,
            height=400,
        )

    with col_b:
        st.markdown(
            '<div class="section-title">Globo de receitas — Maio 2026</div>',
            unsafe_allow_html=True,
        )
        render_revenue_globe(rev_last.to_dict("records"), height=400)

    st.markdown('<div class="section-title">Funil de vendas</div>', unsafe_allow_html=True)
    df_pipe = D["pipeline"]
    fig_funnel = go.Figure(
        go.Funnel(
            x=df_pipe["Valor"],
            y=df_pipe["Fase"],
            textinfo="value+percent initial",
            marker_color=["#73bf69", "#00E599", "#f0f075", "#ffa64c", "#ff4c79"],
            textfont=dict(color="#0e1117", size=13),
        )
    )
    chart_defaults(fig_funnel, height=260)
    st.plotly_chart(fig_funnel, use_container_width=True)

    st.markdown('<div class="section-title">Tendência mensal de receita por mercado (12 meses)</div>', unsafe_allow_html=True)
    df_rev_all = D["revenue_monthly"]
    fig_rev_trend = go.Figure()
    for i, mkt in enumerate(MARKETS_ALL):
        col = MKT_COLORS_ALL[i]
        lw = 2.6 if mkt in MARKETS_MAIN else 1.2
        op = 1.0 if mkt in MARKETS_MAIN else 0.55
        fig_rev_trend.add_trace(
            go.Scatter(x=MONTHS_PT, y=df_rev_all[mkt], name=mkt, line=dict(color=col, width=lw), opacity=op)
        )
    chart_defaults(fig_rev_trend, height=320)
    st.plotly_chart(fig_rev_trend, use_container_width=True)

    col_c, col_d = st.columns(2)
    with col_c:
        st.markdown('<div class="section-title">Top 10 parceiros por receita</div>', unsafe_allow_html=True)
        df_p = D["partners"].sort_values("Receita", ascending=True).tail(10)
        render_linear_iso_bars(
            df_p["Parceiro"].tolist(),
            df_p["Receita"].tolist(),
            [NEON["purple"]] * len(df_p),
            height=320,
        )

    with col_d:
        st.markdown('<div class="section-title">Performance: receita vs satisfação (tamanho = anos parceria)</div>', unsafe_allow_html=True)
        df_p2 = D["partners"]
        fig_pscat = go.Figure(
            go.Scatter(
                x=df_p2["Satisfação"],
                y=df_p2["Receita"],
                mode="markers+text",
                marker=dict(
                    size=df_p2["Anos"] * 4,
                    color=df_p2["Receita"],
                    colorscale="Viridis",
                    showscale=True,
                    colorbar=dict(title="€", tickcolor="#a0aec0"),
                    line=dict(color="#0e1117", width=1),
                ),
                text=df_p2["Parceiro"],
                textposition="top center",
                textfont=dict(color="#e2e8f0", size=10),
            )
        )
        fig_pscat.update_xaxes(title="Satisfação (1–5)")
        fig_pscat.update_yaxes(title="Receita (€)")
        chart_defaults(fig_pscat, height=320)
        st.plotly_chart(fig_pscat, use_container_width=True)


# ═══════════════════════════════════════════════════════════════════════════
# TAB 5
# ═══════════════════════════════════════════════════════════════════════════
elif nav == NAV_PAGES[4]:
    st.markdown('<div class="tab-header">KPIs & anomalias</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="tab-subheader">Correlações automáticas e zonas de desvio estatístico</div>',
        unsafe_allow_html=True,
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Anomalias detetadas (mês)", "19", "+5 vs anterior", delta_color="inverse")
    c2.metric("Anomalias resolvidas", "15", "79% taxa")
    c3.metric("Tempo médio resolução", "6,4 h", "−1,2 h")
    c4.metric("Score saúde global", "87%", "+2 pp")

    st.markdown('<div class="section-title">KPIs com zonas de anomalia (±2σ média móvel 14d)</div>', unsafe_allow_html=True)
    df_kpi = D["kpi_timeseries"]
    fig_kpi = go.Figure()
    add_kpi_anomaly_zones(fig_kpi, df_kpi, window=14)
    chart_defaults(fig_kpi, height=400)
    st.plotly_chart(fig_kpi, use_container_width=True)

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown('<div class="section-title">Frequência de alertas por KPI × semana</div>', unsafe_allow_html=True)
        df_w = D["anomaly_by_kpi_week"]
        n_show = min(52, df_w.shape[1])
        fig_ah = go.Figure(
            go.Heatmap(
                z=df_w.iloc[:, :n_show].values,
                x=list(df_w.columns[:n_show]),
                y=df_w.index.tolist(),
                colorscale="YlOrRd",
                text=df_w.iloc[:, :n_show].values,
                texttemplate="%{text}",
            )
        )
        chart_defaults(fig_ah, height=320)
        st.plotly_chart(fig_ah, use_container_width=True)

    with col_b:
        st.markdown('<div class="section-title">Anomalias por categoria (12 meses)</div>', unsafe_allow_html=True)
        totals_by_cat = D["anomaly_counts"].sum()
        fig_abar = go.Figure(
            go.Bar(
                x=totals_by_cat.index,
                y=totals_by_cat.values,
                marker_color=["#73bf69", "#00E599", "#f0f075", "#ffa64c", "#aa99ff"],
                text=totals_by_cat.values,
                textposition="outside",
                textfont=dict(color="#e2e8f0"),
            )
        )
        chart_defaults(fig_abar, height=320)
        st.plotly_chart(fig_abar, use_container_width=True)

    st.markdown('<div class="section-title">Severidade vs tempo até resolução</div>', unsafe_allow_html=True)
    df_ascat = D["anomaly_scatter"]
    cat_colors = {
        "Produção": "#73bf69",
        "Comercial": "#00E599",
        "Qualidade": "#f0f075",
        "Logística": "#ffa64c",
        "Financeiro": "#aa99ff",
    }
    fig_ascat = go.Figure()
    for cat, color in cat_colors.items():
        mask = df_ascat["Categoria"] == cat
        fig_ascat.add_trace(
            go.Scatter(
                x=df_ascat.loc[mask, "Severidade"],
                y=df_ascat.loc[mask, "Tempo Resolução (h)"],
                mode="markers",
                name=cat,
                marker=dict(color=color, size=11, line=dict(color="#0e1117", width=1)),
            )
        )
    fig_ascat.update_xaxes(title="Severidade (1–10)")
    fig_ascat.update_yaxes(title="Horas")
    chart_defaults(fig_ascat, height=280)
    st.plotly_chart(fig_ascat, use_container_width=True)


# ═══════════════════════════════════════════════════════════════════════════
# TAB 6
# ═══════════════════════════════════════════════════════════════════════════
elif nav == NAV_PAGES[5]:
    st.markdown('<div class="tab-header">Saúde dos dados</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="tab-subheader">Pipelines, SLAs de frescura e incidentes de dados</div>',
        unsafe_allow_html=True,
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Tabelas monitorizadas", "14", "+2 novas")
    c2.metric("Pipelines activos", "23", "OK")
    c3.metric("Incidentes (mês)", "12", "+4", delta_color="inverse")
    c4.metric("Freshness score", "78%", "−3 pp", delta_color="inverse")

    col_a, col_b = st.columns([3, 2])
    with col_a:
        st.markdown('<div class="section-title">Frescura por dataset (%)</div>', unsafe_allow_html=True)
        df_fresh = D["data_freshness"]
        color_map = {"green": "#00E599", "orange": "#f0f075", "red": "#ff4c79"}
        fig_fresh = go.Figure(
            go.Bar(
                x=df_fresh["Freshness"],
                y=df_fresh["Dataset"],
                orientation="h",
                marker_color=[color_map[c] for c in df_fresh["Cor"]],
                text=[f"{v:.0f}%" for v in df_fresh["Freshness"]],
                textposition="outside",
                textfont=dict(color="#e2e8f0", size=10),
            )
        )
        fig_fresh.add_vline(
            x=80, line_dash="dash", line_color="#00E599", annotation_text="Alvo 80%", annotation_font_color="#94979E"
        )
        fig_fresh.add_vline(
            x=50, line_dash="dash", line_color="#f0f075", annotation_text="Mínimo 50%", annotation_font_color="#94979E"
        )
        chart_defaults(fig_fresh, height=420)
        st.plotly_chart(fig_fresh, use_container_width=True)

    with col_b:
        st.markdown('<div class="section-title">Incidentes por sistema (treemap)</div>', unsafe_allow_html=True)
        df_inc_tree = D["incident_treemap"]
        fig_inc_tree = px.treemap(
            df_inc_tree,
            path=["Sistema", "Severidade"],
            values="Contagem",
            color="Contagem",
            color_continuous_scale=["#242628", NEON["yellow"], NEON["alert"]],
        )
        fig_inc_tree.update_traces(textinfo="label+value", textfont_color="#ffffff")
        chart_defaults(fig_inc_tree, height=420)
        st.plotly_chart(fig_inc_tree, use_container_width=True)

    st.markdown('<div class="section-title">Qualidade de dados por dimensão — tendência 12 meses</div>', unsafe_allow_html=True)
    df_dq = D["data_quality"]
    fig_dq = go.Figure()
    dq_colors = ["#73bf69", "#00E599", "#f0f075", "#aa99ff"]
    for i, col_name in enumerate(df_dq.columns):
        fig_dq.add_trace(
            go.Scatter(
                x=MONTHS_PT,
                y=df_dq[col_name],
                name=col_name,
                mode="lines+markers",
                line=dict(color=dq_colors[i], width=2),
                marker=dict(size=6),
            )
        )
    fig_dq.add_hline(
        y=80,
        line_dash="dash",
        line_color="#61646B",
        annotation_text="Mínimo 80%",
    )
    chart_defaults(fig_dq, height=280)
    st.plotly_chart(fig_dq, use_container_width=True)

    st.markdown('<div class="section-title">Incidentes recentes</div>', unsafe_allow_html=True)
    df_inc_tbl = D["incidents_table"].copy()
    st.dataframe(df_inc_tbl, use_container_width=True, hide_index=True)


# ═══════════════════════════════════════════════════════════════════════════
# TAB 7
# ═══════════════════════════════════════════════════════════════════════════
elif nav == NAV_PAGES[6]:
    st.markdown('<div class="tab-header">Processos (BPM)</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="tab-subheader">SLAs e filas de aprovação inter-departamentais</div>',
        unsafe_allow_html=True,
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Processos activos", "147", "+12 esta semana")
    c2.metric("SLA compliance", "91,3%", "+2,1 pp")
    c3.metric("Tempo médio conclusão", "12,4 dias", "−1,8 dias")
    c4.metric("Em atraso", "13", "−4 vs semana passada")

    df_sankey = D["sankey_flows"]
    all_nodes = PROCESS_TYPES_BPM + PROCESS_STATUS_BPM
    node_indices = {n: i for i, n in enumerate(all_nodes)}
    sankey_nodes = [
        {"name": n, "color": BK_SANKEY_BPM_COLORS[n]}
        for n in all_nodes
    ]
    sankey_links = [
        {
            "source": node_indices[row["Processo"]],
            "target": node_indices[row["Estado"]],
            "value": float(row["Valor"]),
        }
        for _, row in df_sankey.iterrows()
    ]

    st.markdown('<div class="section-title">Sankey: tipo de processo → estado</div>', unsafe_allow_html=True)
    render_bklit_sankey(sankey_nodes, sankey_links, height=380)

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown('<div class="section-title">Tempo médio vs alvo SLA</div>', unsafe_allow_html=True)
        df_pt = D["process_times"]
        fig_pt = go.Figure()
        fig_pt.add_trace(
            go.Bar(
                name="Média real",
                x=df_pt["Processo"],
                y=df_pt["Média (dias)"],
                marker_color="#73bf69",
                text=np.round(df_pt["Média (dias)"], 1),
                textposition="outside",
            )
        )
        fig_pt.add_trace(
            go.Scatter(
                name="SLA alvo",
                x=df_pt["Processo"],
                y=df_pt["SLA Target"],
                mode="markers+lines",
                marker=dict(color="#ff4c79", size=10, symbol="diamond"),
                line=dict(color="#ff4c79", dash="dash", width=2),
            )
        )
        fig_pt.update_xaxes(tickangle=-20)
        chart_defaults(fig_pt, height=300)
        st.plotly_chart(fig_pt, use_container_width=True)

    with col_b:
        st.markdown('<div class="section-title">Evolução do cumprimento de SLA (%)</div>', unsafe_allow_html=True)
        df_sla = D["sla_trend"]
        fig_sla = go.Figure(
            go.Scatter(
                x=df_sla["Mês"],
                y=df_sla["SLA (%)"],
                fill="tozeroy",
                fillcolor="rgba(183,148,244,0.15)",
                line=dict(color="#73bf69", width=2.5),
                name="SLA %",
            )
        )
        fig_sla.add_hline(
            y=90,
            line_dash="dash",
            line_color="#00E599",
            annotation_text="Alvo 90%",
            annotation_font_color="#00E599",
        )
        chart_defaults(fig_sla, height=300)
        st.plotly_chart(fig_sla, use_container_width=True)

    st.markdown('<div class="section-title">Volume por departamento e estado (barras empilhadas)</div>', unsafe_allow_html=True)
    df_dept = D["dept_processes"]
    fig_dept = go.Figure()
    status_colors_dept = {
        "Em curso": "#73bf69",
        "Concluído": "#00E599",
        "Em atraso": "#ff4c79",
        "Escalado": "#f0f075",
    }
    for status, color in status_colors_dept.items():
        fig_dept.add_trace(go.Bar(name=status, x=df_dept.index, y=df_dept[status], marker_color=color))
    fig_dept.update_layout(barmode="stack")
    chart_defaults(fig_dept, height=280)
    st.plotly_chart(fig_dept, use_container_width=True)


# ═══════════════════════════════════════════════════════════════════════════
# TAB 8
# ═══════════════════════════════════════════════════════════════════════════
elif nav == NAV_PAGES[7]:
    st.markdown('<div class="tab-header">Satisfação de parceiros (VoC)</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="tab-subheader">NPS, CSAT e temas qualitativos do canal parceiro</div>',
        unsafe_allow_html=True,
    )

    global_nps = D["global_nps"]
    at_risk = int(D["partner_voc"]["Em risco"].sum())
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("NPS", str(global_nps), "+5 vs trimestre anterior")
    c2.metric("CSAT médio", f"{D['csat_monthly'].iloc[-1].mean():.1f}/5", "+0,3 vs mês anterior")
    c3.metric("Respostas no mês", "87", "+12")
    c4.metric("Parceiros em risco", str(at_risk), "−1 vs mês anterior")

    col_a, col_b = st.columns([1, 2])
    with col_a:
        st.markdown('<div class="section-title">NPS global (−100 a 100)</div>', unsafe_allow_html=True)
        nps_color = "#00E599" if global_nps >= 50 else ("#f0f075" if global_nps >= 25 else "#ff4c79")
        fig_nps_gauge = go.Figure(
            go.Indicator(
                mode="gauge+number",
                value=global_nps,
                number={"font": {"size": 36, "color": nps_color}},
                title={"text": "Net Promoter Score", "font": {"size": 14, "color": NEON["text_muted"]}},
                gauge={
                    "axis": {"range": [-100, 100], "tickcolor": NEON["border"]},
                    "bar": {"color": nps_color},
                    "bgcolor": NEON["surface_deep"],
                    "borderwidth": 0,
                    "steps": [
                        {"range": [-100, 0], "color": "#3d1f1f"},
                        {"range": [0, 50], "color": "#3d3320"},
                        {"range": [50, 100], "color": "#1f3d2a"},
                    ],
                    "threshold": {
                        "line": {"color": "#e2e8f0", "width": 3},
                        "thickness": 0.75,
                        "value": global_nps,
                    },
                },
            )
        )
        fig_nps_gauge.update_layout(
            height=280,
            margin=dict(t=50, b=20, l=20, r=20),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor=NEON["surface"],
        )
        st.plotly_chart(fig_nps_gauge, use_container_width=True)

    with col_b:
        st.markdown('<div class="section-title">NPS por mercado (segmentos empilhados)</div>', unsafe_allow_html=True)
        df_nps = D["nps_by_market"]
        fig_nps_bar = go.Figure()
        nps_cols = {"Promotores": NEON["accent"], "Passivos": "#94979E", "Detratores": NEON["alert"]}
        for col_name, color in nps_cols.items():
            fig_nps_bar.add_trace(go.Bar(name=col_name, x=df_nps.index, y=df_nps[col_name], marker_color=color))
        fig_nps_bar.update_layout(barmode="stack")
        chart_defaults(fig_nps_bar, height=280)
        st.plotly_chart(fig_nps_bar, use_container_width=True)

    st.markdown('<div class="section-title">Tendência CSAT (12 meses)</div>', unsafe_allow_html=True)
    df_csat = D["csat_monthly"]
    fig_csat = go.Figure()
    for i, mkt in enumerate(MARKETS_MAIN):
        fig_csat.add_trace(
            go.Scatter(
                x=MONTHS_PT,
                y=df_csat[mkt],
                name=mkt,
                mode="lines+markers",
                line=dict(color=MKT_COLORS_MAIN[i], width=2),
                marker=dict(size=6),
            )
        )
    fig_csat.add_hline(y=4.0, line_dash="dash", line_color="#61646B", annotation_text="CSAT alvo 4,0")
    fig_csat.update_yaxes(range=[2.5, 5.2], title="CSAT (1–5)")
    chart_defaults(fig_csat, height=280)
    st.plotly_chart(fig_csat, use_container_width=True)

    col_c, col_d = st.columns(2)
    with col_c:
        st.markdown('<div class="section-title">Temas de feedback (proxy de word cloud)</div>', unsafe_allow_html=True)
        df_themes = D["feedback_themes"]
        fig_themes = go.Figure(
            go.Bar(
                x=df_themes["Frequência"],
                y=df_themes["Tema"],
                orientation="h",
                marker_color=NEON_HEATMAP[: len(df_themes)],
                text=df_themes["Frequência"],
                textposition="outside",
                textfont=dict(color="#e2e8f0", size=11),
            )
        )
        chart_defaults(fig_themes, height=320)
        st.plotly_chart(fig_themes, use_container_width=True)

    with col_d:
        st.markdown('<div class="section-title">Satisfação vs contribuição em receita</div>', unsafe_allow_html=True)
        df_pvoc = D["partner_voc"]
        fig_pvoc = go.Figure()
        for risk, color, symbol in [(False, "#00E599", "circle"), (True, "#ff4c79", "x")]:
            mask = df_pvoc["Em risco"] == risk
            fig_pvoc.add_trace(
                go.Scatter(
                    x=df_pvoc.loc[mask, "Satisfação"],
                    y=df_pvoc.loc[mask, "Receita"],
                    mode="markers+text",
                    name="Parceiro em risco" if risk else "Estável",
                    marker=dict(
                        color=color,
                        size=np.clip(df_pvoc.loc[mask, "Receita"].values / 12000, 10, 28),
                        symbol=symbol,
                        line=dict(color="#0e1117", width=1),
                    ),
                    text=df_pvoc.loc[mask, "Parceiro"],
                    textposition="top center",
                    textfont=dict(color="#e2e8f0", size=10),
                )
            )
        fig_pvoc.add_vline(x=3.5, line_dash="dash", line_color="#f0f075", annotation_text="Limiar 3,5")
        fig_pvoc.update_xaxes(title="Satisfação (1–5)")
        fig_pvoc.update_yaxes(title="Receita (€)")
        chart_defaults(fig_pvoc, height=320)
        st.plotly_chart(fig_pvoc, use_container_width=True)

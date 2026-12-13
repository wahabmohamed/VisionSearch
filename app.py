"""
VisionSearch — Visual Intelligence Platform
Application Streamlit du mini-moteur de recherche d'images par le contenu (Séance 1).

Point d'entrée : configure la page, applique le design system, construit la
navigation puis exécute la page demandée (frontend/pages/*.py).
La logique métier reste dans seance1/tp_seance1.py.

Lancement :  streamlit run app.py   (ou double-clic sur lancer_app.bat)
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # pour trouver seance1/ et frontend/

import streamlit as st

st.set_page_config(
    page_title="VisionSearch — Visual Intelligence Platform",
    page_icon=":material/image_search:",
    layout="wide",
    initial_sidebar_state="expanded",
)

from frontend import components as ui, navigation  # noqa: E402

ui.injecter_styles()
navigation.construire().run()

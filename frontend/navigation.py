"""
Navigation de VisionSearch : registre des pages et barre latérale.

Pour activer une page d'une prochaine séance : passer `disponible=True` dans PAGES
et remplacer le contenu de son fichier dans frontend/pages/.
"""

import os
from dataclasses import dataclass

import streamlit as st

from frontend import VERSION, components as ui, data


@dataclass(frozen=True)
class SpecPage:
    section: str
    titre: str
    fichier: str
    icone: str
    disponible: bool = True
    seance: str = ""
    defaut: bool = False


# Sections du menu : une par séance du TP
ACCUEIL = "Accueil"
SEANCE_1 = "Séance 1"
SEANCE_2 = "Séance 2"
A_VENIR = "Prochaines séances"
THEMES = {SEANCE_1: "Préparation de la base", SEANCE_2: "Couleur et formats"}

PAGES = [
    SpecPage(ACCUEIL, "Vue d'ensemble", "frontend/pages/dashboard.py", ":material/space_dashboard:", defaut=True),
    SpecPage(SEANCE_1, "Explorateur d'images", "frontend/pages/exploration.py", ":material/photo_library:"),
    SpecPage(SEANCE_1, "Analyses statistiques", "frontend/pages/statistiques.py", ":material/monitoring:"),
    SpecPage(SEANCE_1, "Galerie", "frontend/pages/galerie.py", ":material/grid_view:"),
    SpecPage(SEANCE_1, "Harmonisation", "frontend/pages/harmonisation.py", ":material/tune:"),
    SpecPage(SEANCE_1, "Validation des données", "frontend/pages/validation.py", ":material/fact_check:"),
    SpecPage(SEANCE_2, "Représentation", "frontend/pages/representation.py", ":material/data_array:"),
    SpecPage(SEANCE_2, "Espaces de couleurs", "frontend/pages/espaces_couleurs.py", ":material/palette:"),
    SpecPage(SEANCE_2, "Canaux", "frontend/pages/canaux.py", ":material/layers:"),
    SpecPage(SEANCE_2, "Quantification", "frontend/pages/quantification.py", ":material/gradient:"),
    SpecPage(SEANCE_2, "Nuages 3D", "frontend/pages/nuages.py", ":material/scatter_plot:"),
    SpecPage(SEANCE_2, "Tableau colorimétrique", "frontend/pages/tableau_couleur.py", ":material/dashboard:"),
    SpecPage(SEANCE_2, "Formats et compression", "frontend/pages/formats.py", ":material/compress:"),
    SpecPage(A_VENIR, "Extraction de caractéristiques", "frontend/pages/extraction.py",
             ":material/blur_on:", disponible=False, seance="Séance 3"),
    SpecPage(A_VENIR, "Recherche par similarité", "frontend/pages/recherche.py",
             ":material/image_search:", disponible=False, seance="Prochainement"),
]

_SANS_BASE = "__autre__"


def _selecteur_base():
    """Sélecteur de base + indicateur de disponibilité. Met à jour st.session_state.base."""
    bases = data.bases_disponibles()
    options = list(bases.values()) + [_SANS_BASE]
    libelles = {v: k for k, v in bases.items()} | {_SANS_BASE: "Autre dossier…"}

    if "choix_base" not in st.session_state or st.session_state.choix_base not in options:
        st.session_state.choix_base = data.BASE_ORIGINE if data.BASE_ORIGINE in options else options[0]

    choix = st.selectbox("Base d'images", options, key="choix_base", format_func=libelles.get)
    if choix == _SANS_BASE:
        base = st.text_input("Chemin du dossier", key="base_perso",
                             placeholder=r"C:\...\BD_images").strip().strip('"')
    else:
        base = choix
    st.session_state.base = base

    if base and os.path.isdir(base):
        df = data.inventaire(base)
        etat = (f'<span class="vs-point ok"></span>Disponible · {data.fmt_nombre(len(df))} images · '
                f'{df["classe"].nunique() if len(df) else 0} classes')
    else:
        etat = '<span class="vs-point err"></span>Dossier introuvable'
    st.html(f'<div class="vs-base-etat">{etat}</div>')


def construire():
    """Déclare les pages, dessine la barre latérale et renvoie l'objet de navigation."""
    pages = {spec: st.Page(spec.fichier, title=spec.titre, icon=spec.icone, default=spec.defaut)
             for spec in PAGES}
    nav = st.navigation(list(pages.values()), position="hidden")

    with st.sidebar:
        st.html(f'<div class="vs-brand"><div class="vs-brand-logo">{ui.LOGO}</div>'
                f'<div><div class="vs-brand-nom">VisionSearch</div>'
                f'<div class="vs-brand-sous">Computer Vision Workspace</div></div></div>')
        _selecteur_base()

        section = None
        for spec, page in pages.items():
            if spec.section != section:
                section = spec.section
                theme = f'<span>{THEMES[section]}</span>' if section in THEMES else ""
                st.html(f'<div class="vs-nav-section{" seance" if theme else ""}">{section}{theme}</div>')
            if spec.disponible:
                st.page_link(page, label=spec.titre, icon=spec.icone)
            else:
                with st.container(key=f"vsnav-futur-{spec.fichier.split('/')[-1][:-3]}"):
                    st.page_link(page, label=spec.titre, icon=spec.icone, help=f"{spec.seance} — pas encore disponible")

        st.html(f'<div class="vs-pied">VisionSearch v{VERSION} · Séances 1 et 2<br>'
                f'Mini-moteur de recherche d\'images par le contenu</div>')
    return nav

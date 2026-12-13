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


PAGES = [
    SpecPage("WORKSPACE", "Vue d'ensemble", "frontend/pages/dashboard.py", ":material/space_dashboard:", defaut=True),
    SpecPage("WORKSPACE", "Explorateur d'images", "frontend/pages/exploration.py", ":material/photo_library:"),
    SpecPage("WORKSPACE", "Analyses statistiques", "frontend/pages/statistiques.py", ":material/monitoring:"),
    SpecPage("WORKSPACE", "Galerie", "frontend/pages/galerie.py", ":material/grid_view:"),
    SpecPage("DATA PROCESSING", "Harmonisation", "frontend/pages/harmonisation.py", ":material/tune:"),
    SpecPage("DATA PROCESSING", "Validation des données", "frontend/pages/validation.py", ":material/fact_check:"),
    SpecPage("VISUAL INTELLIGENCE", "Extraction de caractéristiques", "frontend/pages/extraction.py",
             ":material/blur_on:", disponible=False, seance="Séance 2"),
    SpecPage("VISUAL INTELLIGENCE", "Recherche par similarité", "frontend/pages/recherche.py",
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
                st.html(f'<div class="vs-nav-section">{section}</div>')
            if spec.disponible:
                st.page_link(page, label=spec.titre, icon=spec.icone)
            else:
                with st.container(key=f"vsnav-futur-{spec.fichier.split('/')[-1][:-3]}"):
                    st.page_link(page, label=spec.titre, icon=spec.icone, help=f"{spec.seance} — pas encore disponible")

        st.html(f'<div class="vs-pied">VisionSearch v{VERSION} · Séance 1<br>'
                f'Mini-moteur de recherche d\'images par le contenu</div>')
    return nav

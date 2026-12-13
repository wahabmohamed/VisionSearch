"""Page « Recherche par similarité » — prévue pour une prochaine séance (pas encore implémentée)."""

import streamlit as st

from frontend import components as ui

ui.page_header(
    "Recherche par similarité",
    "Retrouver les images de la base les plus proches d'une image requête.",
    fil=("Visual intelligence",), meta_extra=[ui.badge("Prochainement", "neutre")])

ui.etat_vide(
    "Disponible lors d'une prochaine séance",
    "La recherche nécessite d'abord l'extraction de caractéristiques (Séance 2). "
    "Aucune recherche ni aucun score de similarité n'est encore calculé.",
    "recherche")
st.html('<div style="height:1.2rem"></div>')
ui.section("Fonctionnalités prévues", "Structure prête à recevoir le moteur de recherche.", eyebrow="Feuille de route")
ui.fonctionnalites_prevues([
    ("televerser", "Image requête", "Import par glisser-déposer et aperçu de l'image recherchée."),
    ("calques", "Choix du descripteur", "Couleur, texture, forme ou combinaison de descripteurs."),
    ("distance", "Métrique de distance", "Euclidienne, Manhattan, intersection d'histogrammes…"),
    ("images", "Résultats", "Grille des k images les plus proches avec leur distance."),
    ("cadre", "Comparaison", "Image requête et résultats côte à côte."),
])

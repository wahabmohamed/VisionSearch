"""Page « Extraction de caractéristiques » — prévue pour la Séance 2 (pas encore implémentée)."""

import streamlit as st

from frontend import components as ui

ui.page_header(
    "Extraction de caractéristiques",
    "Transformer chaque image en vecteur numérique (descripteur) comparable aux autres.",
    fil=("Visual intelligence",), meta_extra=[ui.badge("Séance 2", "neutre")])

ui.etat_vide(
    "Disponible lors d'une prochaine séance",
    "Cette page accueillera l'extraction des descripteurs sur la base harmonisée "
    "(<code>BD_images_resized</code>). Aucun calcul n'est encore effectué.",
    "etincelle")
st.html('<div style="height:1.2rem"></div>')
ui.section("Modules prévus", "Structure prête à recevoir les fonctions de la Séance 2.", eyebrow="Feuille de route")
ui.fonctionnalites_prevues([
    ("palette", "Histogrammes de couleurs", "Distribution des couleurs (RGB, HSV) de chaque image."),
    ("texture", "Descripteurs de textures", "Caractérisation des motifs et de la rugosité visuelle."),
    ("forme", "Descripteurs de formes", "Contours et géométrie des objets présents dans l'image."),
    ("graphe", "Visualisation des caractéristiques", "Affichage des descripteurs extraits pour une image."),
    ("reglages", "Configuration des méthodes", "Choix des descripteurs et de leurs paramètres."),
])

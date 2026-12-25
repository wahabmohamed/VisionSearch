"""Page « Représentation » : chargement Pillow / OpenCV, propriétés et type d'une image (Séance 2, a.a)."""

import os

import streamlit as st

from frontend import components as ui, seance2 as s2

ui.page_header("Représentation",
               "Une image en mémoire est un tableau de nombres : hauteur × largeur × canaux.", fil=s2.FIL)
image, chemin = s2.choisir_image()
version = os.path.getmtime(chemin)

# On lit le fichier d'origine (mode, transparence, taille réels), sauf s'il est très lourd
chemin_test = chemin
if os.path.getsize(chemin) > 5 * 1024**2:
    chemin_test = s2.png_reference(image, chemin)
    ui.panneau("Fichier de plus de 5 Mo : l'analyse porte sur une version réduite.", "info")

try:
    tableau, _, _ = s2.executer("charger_image_pillow", chemin_test, version=version)
    infos, texte_infos, _ = s2.executer("informations_image", tableau)
    nature, texte_type, _ = s2.executer("type_image", tableau)
except Exception as ex:
    ui.etat_vide("Lecture impossible", ui.e(str(ex)[:200]), "erreur")
    st.stop()

ui.rangee_kpi([
    ui.kpi("Dimensions", f"{infos['hauteur']} × {infos['largeur']}", "hauteur × largeur", "cadre"),
    ui.kpi("Canaux", infos["canaux"], nature, "calques"),
    ui.kpi("Type de données", infos["type"], f"{infos['memoire_ko']:.0f} Ko en mémoire", "base"),
    ui.kpi("Valeurs", f"{infos['min']} – {infos['max']}", "minimum – maximum", "graphe"),
])

ui.section("Pillow et OpenCV", "Même fichier, deux ordres de canaux : RGB pour Pillow, BGR pour OpenCV.")
try:
    s2.montrer("comparer_pillow_cv2", chemin_test, version=version)
    ui.panneau("Sans correction, le <b>rouge et le bleu sont inversés</b> avec OpenCV. Il faut appliquer "
               "<code>cv2.cvtColor(img, cv2.COLOR_BGR2RGB)</code>.", "info")
except Exception as ex:
    ui.panneau(f"OpenCV ne lit pas ce fichier : {ui.e(str(ex)[:200])}", "warn")

with st.expander("Sorties de informations_image() et type_image()", icon=":material/terminal:"):
    st.code(texte_infos + texte_type, language=None)

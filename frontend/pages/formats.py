"""Page « Formats et compression » : tailles, pertes et métadonnées EXIF (Séance 2, partie b)."""

import os

import streamlit as st

from frontend import components as ui, seance2 as s2

ui.page_header("Formats et compression",
               "Ce que coûte chaque format, en octets et en qualité, et ce que le fichier dit de la photo.", fil=s2.FIL)
image, chemin = s2.choisir_image()
png = s2.png_reference(image, chemin)
sortie = os.path.join(s2.DOSSIER_TEMP, "resultats")
onglet = st.segmented_control("Analyse", ["Formats", "Qualité JPEG", "Re-compression JPEG", "JPEG, WebP, AVIF",
                                          "Re-compression par format", "Métadonnées"],
                              default="Formats", key="s2_fmt", label_visibility="collapsed") or "Formats"

if onglet == "Formats":
    s2.montrer("comparer_formats", png, dossier=sortie)
elif onglet == "Qualité JPEG":
    qualites = st.multiselect("Qualités", [95, 90, 80, 70, 60, 50, 40, 30, 20, 10, 5], default=[95, 80, 60, 40, 20],
                              max_selections=6, key="s2_fmt_q")
    if qualites:
        s2.montrer("compression_jpeg", png, sorted(qualites, reverse=True), dossier=sortie)
elif onglet == "JPEG, WebP, AVIF":
    q = st.slider("Réglage de qualité", 5, 95, 80, 5, key="s2_fmt_q3")
    s2.montrer("comparer_formats_compresses", png, q, dossier=sortie)
    ui.panneau("Le même réglage ne donne pas la même qualité réelle selon le format : comparez la taille "
               "<b>et</b> l'erreur.", "info")
elif onglet == "Métadonnées":
    s2.montrer("lire_metadonnees", chemin, version=os.path.getmtime(chemin))
    ui.panneau("Une image issue du web ou réenregistrée n'a souvent plus d'EXIF : ces données sont retirées pour "
               "alléger le fichier ou protéger la vie privée, ou perdues à l'export.", "info")
else:
    c1, c2 = st.columns(2)
    n = c1.slider("Ré-enregistrements", 1, 8, 5, key="s2_fmt_n")
    q = c2.slider("Réglage de qualité", 5, 95, 80, 5, key="s2_fmt_q2")
    if onglet == "Re-compression JPEG":
        s2.montrer("recompression_recursive", png, n, q, dossier=sortie)
        ui.panneau("Même grille de blocs et même qualité : l'erreur se stabilise vite. Elle continue de croître si "
                   "l'image est recadrée, redimensionnée ou enregistrée avec une autre qualité.", "info")
    else:
        s2.montrer("recompression_formats", png, n, q, dossier=sortie)

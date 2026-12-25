"""Page « Espaces de couleurs » : fiches, conversions et comparaison avec OpenCV (Séance 2, a.b et a.c)."""

import streamlit as st

from frontend import components as ui, seance2 as s2
from seance2 import tp_seance2 as tp2

ui.page_header("Espaces de couleurs",
               "Une même image, plusieurs façons de coder ses couleurs. Les conversions écrites à la main sont "
               "comparées à celles d'OpenCV.", fil=s2.FIL)
image, _ = s2.choisir_image()
visu, gris, conv, fiches = st.tabs(["Vue d'ensemble", "Vers le gris", "Conversions manuelles", "Fiches"])

with visu:
    s2.montrer("affichage_image_diff_espaces", image)
    ui.panneau("Hors RGB, les couleurs affichées sont <b>artificielles</b> : les trois canaux sont dessinés "
               "comme s'ils étaient R, G et B.", "info")

with gris:
    erreurs = s2.montrer("comparer_conversion_gris", image)
    ui.panneau(f"OpenCV utilise les poids <b>BT.601</b> : l'erreur est presque nulle ({erreurs['BT601']:.3f}). "
               f"La moyenne simple s'en écarte le plus souvent davantage (ici {erreurs['moyenne']:.2f}), car elle "
               "ignore que l'œil est plus sensible au vert.", "info")

with conv:
    choix = st.selectbox("Conversion", list(tp2.CONVERSIONS), format_func=lambda c: c.replace("2", " → "),
                         key="s2_conv")
    erreur = s2.montrer("comparer_conversion", image, choix)
    ui.panneau(f"Erreur moyenne de <b>{erreur:.3f}</b> niveau sur 255. L'écart restant vient des arrondis en uint8.",
               "ok" if erreur < 1 else "warn")

with fiches:
    for titre, nom in (("Les espaces", "lister_espaces_couleurs"), ("Conversions OpenCV", "lister_conversion_espaces"),
                       ("Espaces absents de cv2.cvtColor", "Lister_autres_espaces")):
        ui.section(titre)
        st.dataframe(s2.executer(nom)[0], hide_index=True, width="stretch")
        st.caption(f"Fonction du TP : `{nom}()`")

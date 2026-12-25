"""Page « Nuages 3D » : distribution des couleurs dans un espace (Séance 2, a.f)."""

import streamlit as st

from frontend import components as ui, seance2 as s2
from seance2 import tp_seance2 as tp2

ui.page_header("Nuages 3D", "Chaque pixel devient un point, placé selon ses composantes et dessiné dans sa vraie "
               "couleur.", fil=s2.FIL)
image, _ = s2.choisir_image()
espace = st.segmented_control("Espace", tp2.ESPACES_3D, default="RGB", key="s2_3d_espace") or "RGB"
inter, ech, quant = st.tabs(["Interactif", "Complet et échantillonné", "Avant / après quantification"])

with inter:
    with ui.carte("s2-inter"):
        fig = tp2.afficher_nuage_3D_interactif(image, espace, afficher=False)
        st.plotly_chart(fig, width="stretch", key="s2_plot3d", config={"displaylogo": False})
        st.caption("Glissez pour tourner, molette pour zoomer. 15 000 points au maximum. "
                   "Fonction du TP : `afficher_nuage_3D_interactif()`")

with ech:
    mode = st.segmented_control("Pixels utilisés", ["Aléatoire", "Uniforme", "Tous"], default="Aléatoire",
                                key="s2_3d_mode") or "Aléatoire"
    if mode == "Aléatoire":
        taux = st.slider("Taux (%)", 1, 100, 10, key="s2_3d_taux")
        s2.montrer("nuage_3d_espace_aleatoire", image, espace, taux / 100)
    elif mode == "Uniforme":
        pas = st.slider("Pas (pixels)", 2, 30, 10, key="s2_3d_pas")
        s2.montrer("nuage_3d_espace_uniforme", image, espace, pas)
    else:
        s2.montrer("nuage_3d_espace", image, espace)

with quant:
    niveaux = [c.slider(f"Niveaux {x}", 2, 16, 6, key=f"s2_3d_{x}") for c, x in zip(st.columns(3), "RGB")]
    s2.montrer("nuage_3d_image_quantifiee", image, *niveaux, espace)

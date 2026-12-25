"""Page « Quantification » : quantification uniforme des couleurs (Séance 2, a.e)."""

import streamlit as st

from frontend import components as ui, seance2 as s2
from seance2 import tp_seance2 as tp2

ui.page_header("Quantification",
               "Réduire le nombre de couleurs : chaque valeur est remplacée par le centre de son intervalle.", fil=s2.FIL)
image, _ = s2.choisir_image()
gris, canal_, rgb, hsv = st.tabs(["Niveaux de gris", "Une composante", "RGB", "HSV / HSL"])

with gris:
    n = st.select_slider("Niveaux", [2, 4, 8, 16, 32, 64, 128, 256], value=8, key="s2_q_gris")
    s2.montrer("quantifier_gris", image, n)

with canal_:
    c1, c2, c3 = st.columns(3)
    espace = c1.selectbox("Espace", tp2.ESPACES, index=tp2.ESPACES.index("HSV"), key="s2_q_esp")
    noms = tp2.CANAUX[espace]
    canal = c2.selectbox("Composante", range(len(noms)), format_func=lambda i, n=noms: f"{n[i][0]} : {n[i][1]}",
                         key=f"s2_q_canal_{espace}")
    n = c3.slider("Niveaux", 2, 64, 12, key="s2_q_n")
    s2.montrer("quantifier_canal", image, canal, n, espace)

with rgb:
    c = st.columns(3)
    niveaux = [col.slider(f"Niveaux {x}", 2, 32, 6, key=f"s2_q_{x}") for col, x in zip(c, "RGB")]
    s2.montrer("quantifier_rgb", image, *niveaux)

with hsv:
    c = st.columns(4)
    espace = c[0].selectbox("Espace", ["HSV", "HSL"], key="s2_q_hs")
    h = c[1].slider("Niveaux H", 2, 36, 12, key="s2_q_h")
    s = c[2].slider("Niveaux S", 1, 16, 4, key="s2_q_s")
    v = c[3].slider(f"Niveaux {espace[2]}", 2, 16, 4, key="s2_q_v")
    s2.montrer("quantifier_hsv_hsl", image, h, s, v, espace)

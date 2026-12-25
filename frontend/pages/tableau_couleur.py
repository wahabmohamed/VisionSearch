"""Page « Tableau colorimétrique » : tableau de bord de la Séance 2 (a.g)."""

import streamlit as st

from frontend import components as ui, seance2 as s2
from seance2 import tp_seance2 as tp2

ui.page_header("Tableau colorimétrique",
               "L'image, sa version quantifiée, leurs espaces de couleurs et leurs nuages de points.", fil=s2.FIL)
image, _ = s2.choisir_image()
c = st.columns([1, 1, 1, 2, 1])
niveaux = [col.slider(f"Niveaux {x}", 2, 16, 6, key=f"s2_tb_{x}") for col, x in zip(c, "RGB")]
espaces = c[3].multiselect("Espaces affichés", [e for e in tp2.ESPACES if e != "RGB"], default=["HSV", "Lab", "YCbCr"],
                           max_selections=4, key="s2_tb_esp")
espace_3d = c[4].selectbox("Nuage 3D", tp2.ESPACES_3D, key="s2_tb_3d")

quantifiee = s2.executer("quantifier_rgb", image, *niveaux, afficher=False)[0]
avant, apres = tp2.nombre_couleurs(image), tp2.nombre_couleurs(quantifiee)
ui.rangee_kpi([
    ui.kpi("Couleurs d'origine", f"{avant:,}".replace(",", " "), "couleurs distinctes", "palette"),
    ui.kpi("Après quantification", apres, f"{niveaux[0] * niveaux[1] * niveaux[2]} possibles", "texture"),
    ui.kpi("Réduction", f"{(1 - apres / avant) * 100:.1f}", "couleurs supprimées", "graphe", unite="%"),
    ui.kpi("Erreur moyenne", f"{tp2.erreur_moyenne(image, quantifiee):.2f}", "sur 255", "distance"),
])
s2.montrer("tableau_de_bord", image, *niveaux, espaces=tuple(espaces), espace_3d=espace_3d, texte=False)

"""Page « Explorateur d'images » : gestionnaire visuel du dataset (filtres, grille, tableau, détails)."""

import math
import os

import numpy as np
import streamlit as st

from frontend import components as ui, data
from seance1 import tp_seance1 as tp

base, df = ui.exiger_base()
df = df.assign(conforme=data.conformite(df))

ui.page_header(
    "Explorateur d'images",
    "Parcourez la base, filtrez par classe, format, dimensions ou poids, et inspectez chaque image.")

# --- Panneau de filtres ------------------------------------------------------------------
classes = sorted(df["classe"].unique(), key=lambda c: (df.loc[df["classe"] == c, "id_classe"].iloc[0], c))
with st.container(border=True, key="vsfiltres-explo"):
    ui.section("Filtres", eyebrow="Recherche")
    c1, c2, c3, c4 = st.columns([1.6, 1.2, 1.2, 1.1])
    texte = c1.text_input("Rechercher", placeholder="Nom de classe ou de fichier…", key="ex_texte",
                          icon=":material/search:")
    classe = c2.selectbox("Classe", ["Toutes les classes"] + classes, key="ex_classe")
    formats = c3.multiselect("Format réel", sorted(df["format_reel"].dropna().unique()), key="ex_formats",
                             placeholder="Tous les formats")
    etat = c4.selectbox("État", ["Toutes", "Conformes à la cible", "Non conformes",
                                 "Extension trompeuse", "Nom hors convention"], key="ex_etat")
    c1, c2, c3 = st.columns([1.6, 1.6, 1])
    lmin, lmax = int(np.nanmin(df["largeur"])), int(np.nanmax(df["largeur"]))
    largeur = c1.slider("Largeur (px)", lmin, max(lmax, lmin + 1), (lmin, max(lmax, lmin + 1)), key="ex_larg")
    tmax = int(math.ceil(df["taille_ko"].max()))
    poids = c2.slider("Poids (Ko)", 0, max(tmax, 1), (0, max(tmax, 1)), step=10, key="ex_poids")
    tri = c3.selectbox("Trier par", ["Classe", "Poids décroissant", "Largeur décroissante", "Ratio"], key="ex_tri")

# --- Application des filtres --------------------------------------------------------------
f = df
if texte:
    t = texte.lower()
    f = f[f["classe"].str.lower().str.contains(t, regex=False) | f["fichier"].str.lower().str.contains(t, regex=False)]
if classe != "Toutes les classes":
    f = f[f["classe"] == classe]
if formats:
    f = f[f["format_reel"].isin(formats)]
masques = {"Conformes à la cible": f["conforme"], "Non conformes": ~f["conforme"],
           "Extension trompeuse": f["extension_trompeuse"], "Nom hors convention": ~f["nom_conforme"]}
if etat in masques:
    f = f[masques[etat]]
f = f[f["largeur"].between(*largeur) | f["largeur"].isna()]
f = f[f["taille_ko"].between(*poids)]
f = {"Classe": f.sort_values(["id_classe", "fichier"]),
     "Poids décroissant": f.sort_values("taille_ko", ascending=False),
     "Largeur décroissante": f.sort_values("largeur", ascending=False),
     "Ratio": f.sort_values("ratio")}[tri]

# --- Barre d'outils ------------------------------------------------------------------------
st.html('<div style="height:.4rem"></div>')
g, d = st.columns([3, 1], vertical_alignment="center")
with g:
    filtre_txt = f" sur {len(df)}" if len(f) != len(df) else ""
    st.html(f'<div class="vs-section-titre">{len(f)} image{"s" if len(f) > 1 else ""}'
            f'<span style="color:var(--vs-texte-3);font-weight:500">{filtre_txt}</span></div>')
with d:
    vue = st.segmented_control("Affichage", ["Grille", "Tableau"], default="Grille", key="ex_vue",
                               label_visibility="collapsed", width="stretch")
vue = vue or "Grille"

if f.empty:
    ui.etat_vide("Aucune image ne correspond", "Modifiez ou réinitialisez les filtres pour élargir la recherche.",
                 "recherche")
    st.stop()

# --- Pagination (remise à 1 quand les filtres changent) -------------------------------------
par_page = 20 if vue == "Grille" else 50
signature = (texte, classe, tuple(formats), etat, largeur, poids, tri, vue)
if st.session_state.get("ex_signature") != signature:
    st.session_state.ex_signature = signature
    st.session_state.ex_page = 1
n_pages = max(1, math.ceil(len(f) / par_page))
page = min(st.session_state.get("ex_page", 1), n_pages)
morceau = f.iloc[(page - 1) * par_page: page * par_page]

if vue == "Grille":
    ui.grille_images(morceau, colonnes=5, prefixe=f"ex{page}", cote=300)
else:
    t1, t2 = st.columns([2.2, 1], gap="medium")
    tableau = morceau.assign(
        apercu=[data.vignette_uri(c, 72) for c in morceau["chemin"]],
        dimensions=[data.fmt_dims(l, h) for l, h in zip(morceau["largeur"], morceau["hauteur"])],
    )[["apercu", "fichier", "classe", "format_reel", "extension", "dimensions", "ratio", "taille_ko", "conforme"]]
    with t1:
        sel = st.dataframe(
            tableau, hide_index=True, width="stretch", height=min(38 * len(tableau) + 40, 720),
            on_select="rerun", selection_mode="single-row", key=f"ex_table_{page}",
            column_config={
                "apercu": st.column_config.ImageColumn("Aperçu", width="small"),
                "fichier": st.column_config.TextColumn("Fichier"),
                "classe": st.column_config.TextColumn("Classe"),
                "format_reel": st.column_config.TextColumn("Format réel"),
                "extension": st.column_config.TextColumn("Ext."),
                "dimensions": st.column_config.TextColumn("Dimensions"),
                "ratio": st.column_config.NumberColumn("Ratio", format="%.2f"),
                "taille_ko": st.column_config.NumberColumn("Poids (Ko)", format="%.0f"),
                "conforme": st.column_config.CheckboxColumn("Conforme"),
            })
    with t2, ui.carte("ex-detail"):
        lignes = sel.selection.rows if sel and sel.selection else []
        if not lignes:
            ui.etat_vide("Aucune image sélectionnée", "Cliquez sur une ligne du tableau pour afficher ses détails.",
                         "images")
        else:
            ligne = morceau.iloc[lignes[0]].to_dict()
            ui.image_ou_vide(ligne["chemin"], 520, carree=False)
            st.html(f'<div class="vs-img-nom" style="font-size:1rem;margin-top:.4rem">{ui.e(ligne["fichier"])}</div>'
                    f'<div class="vs-img-classe">{ui.e(ligne["classe"])}</div>'
                    f'<div class="vs-img-meta">{ui.badges_image(ligne)}</div>')
            if st.button("Voir tous les détails", icon=":material/open_in_full:", width="stretch"):
                ui.dialogue_image(ligne)

# --- Pagination ----------------------------------------------------------------------------
if n_pages > 1:
    p1, p2, p3 = st.columns([1, 2, 1], vertical_alignment="center")
    if p1.button("Précédent", icon=":material/chevron_left:", disabled=page <= 1, width="stretch"):
        st.session_state.ex_page = page - 1
        st.rerun()
    p2.html(f'<div style="text-align:center;color:var(--vs-texte-2);font-size:.85rem">Page <b>{page}</b> sur {n_pages}'
            f' · images {(page - 1) * par_page + 1}–{min(page * par_page, len(f))}</div>')
    if p3.button("Suivant", icon=":material/chevron_right:", icon_position="right", disabled=page >= n_pages,
                 width="stretch"):
        st.session_state.ex_page = page + 1
        st.rerun()

# --- Fonctions du TP --------------------------------------------------------------------------
st.html('<div style="height:1rem"></div>')
with st.expander("Arborescence de la base — explorer_base() / lister_images()", icon=":material/account_tree:"):
    _, texte_arbo, _ = data.executer(tp.explorer_base, base)
    st.code(texte_arbo, language=None, height=360)

"""Page « Validation des données » : rapport verifier_harmonisation() et contrôles qualité d'une base."""

import os

import pandas as pd
import streamlit as st

from frontend import components as ui, data
from seance1 import tp_seance1 as tp

base, _ = ui.exiger_base()

ui.page_header(
    "Validation des données",
    "Vérifier qu'une base respecte le format et la résolution cibles avant l'extraction de caractéristiques.",
    fil=("Data processing",))

bases = data.bases_disponibles()
if not any(data.meme_chemin(base, c) for c in bases.values()):
    bases[data.nom_base(base)] = base
defaut = data.DOSSIER_SORTIE if os.path.isdir(data.DOSSIER_SORTIE) else base
fmt_def, taille_def = data.cible_actuelle()

with st.container(border=True, key="vsfiltres-valid"):
    c1, c2, c3, c4 = st.columns([2, 1, 1, 1])
    noms = list(bases)
    choix = c1.selectbox("Base à valider", noms, key="v_base",
                         index=next((i for i, n in enumerate(noms) if data.meme_chemin(bases[n], defaut)), 0))
    fmt = c2.selectbox("Format attendu", ["jpg", "png"], index=0 if fmt_def == "jpg" else 1,
                       format_func=str.upper, key="v_fmt")
    larg = c3.number_input("Largeur attendue", 16, 2048, int(taille_def[0]), step=16, key="v_larg")
    haut = c4.number_input("Hauteur attendue", 16, 2048, int(taille_def[1]), step=16, key="v_haut")
cible = bases[choix]
taille = (int(larg), int(haut))


@st.cache_data(show_spinner="Validation en cours…", max_entries=16)
def valider(chemin, signature, fmt, taille):
    rapport, texte, _ = data.executer(tp.verifier_harmonisation, chemin, fmt, taille)
    return rapport, texte


rapport, texte = valider(cible, data.signature_base(cible), fmt, taille)
df = data.inventaire(cible)
total = rapport["nb_total"]
taux = rapport["nb_bien_formatees"] / total if total else 0

st.html('<div style="height:.4rem"></div>')
ui.rangee_kpi([
    ui.kpi("Nb total d'images", total, ui.e(choix), "images"),
    ui.kpi("Bien formatées", rapport["nb_bien_formatees"], f"{fmt.upper()} · {taille[0]}×{taille[1]}", "valide",
           "ok" if taux == 1 else "warn", progression=taux),
    ui.kpi("Format incorrect", rapport["nb_format_incorrect"], "extension ou contenu", "fichier",
           "err" if rapport["nb_format_incorrect"] else "ok"),
    ui.kpi("Taille incorrecte", rapport["nb_taille_incorrecte"], "dimensions différentes", "cadre",
           "err" if rapport["nb_taille_incorrecte"] else "ok"),
])
st.html('<div style="height:.8rem"></div>')
if taux == 1:
    ui.panneau(f"<b>Base validée.</b> Les {total} images sont au format {fmt.upper()} et mesurent "
               f"{taille[0]}×{taille[1]} px : elle est prête pour l'extraction de caractéristiques.", "ok")
else:
    ui.panneau(f"<b>Base non conforme</b> : {total - rapport['nb_bien_formatees']} image(s) à corriger. "
               "Lancez l'harmonisation pour obtenir une base uniforme.", "warn")

g, d = st.columns([1, 1.25], gap="medium")
with g, ui.carte("v-qualite"):
    ui.section("Contrôles qualité", "Cohérence de la base, indépendamment de la cible.")
    ui.controles(data.controles_qualite(df))
with d, ui.carte("v-listes"):
    ui.section("Images non conformes", "Listes renvoyées par verifier_harmonisation().")
    lignes = ([{"Image": p, "Problème": "Format incorrect"} for p in rapport["liste_format_incorrect"]]
              + [{"Image": p, "Problème": "Taille incorrecte"} for p in rapport["liste_taille_incorrecte"]])
    if lignes:
        st.dataframe(pd.DataFrame(lignes), hide_index=True, width="stretch", height=360)
    else:
        ui.etat_vide("Aucune anomalie", "Toutes les images respectent le format et la taille attendus.", "valide")

with st.expander("Rapport texte (format de l'énoncé)", icon=":material/description:"):
    st.code(texte, language=None)

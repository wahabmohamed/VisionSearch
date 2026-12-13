"""Page « Galerie » : tirage aléatoire d'images (même principe que afficher_k_images du TP)."""

import random

import streamlit as st

from frontend import components as ui

base, df = ui.exiger_base()

actions = ui.page_header(
    "Galerie",
    "Découvrez la base au hasard pour repérer d'un coup d'œil sa diversité et ses principaux défis.",
    actions=True)

if "gal_graine" not in st.session_state:
    st.session_state.gal_graine = 0
with actions:
    if st.button("Nouveau tirage", icon=":material/shuffle:", type="primary", width="stretch"):
        st.session_state.gal_graine += 1

classes = sorted(df["classe"].unique(), key=lambda c: (df.loc[df["classe"] == c, "id_classe"].iloc[0], c))
with st.container(border=True, key="vsfiltres-gal"):
    c1, c2, c3 = st.columns([2, 1.3, 1.2])
    choix = c1.multiselect("Classes", classes, key="gal_classes", placeholder="Toutes les classes")
    k = c2.slider("Nombre d'images (k)", 1, 40, 15, key="gal_k")
    densite = c3.segmented_control("Taille des vignettes", ["Petite", "Moyenne", "Grande"], default="Moyenne",
                                   key="gal_taille", width="stretch") or "Moyenne"

pool = df[df["classe"].isin(choix)] if choix else df
# Tirage reproductible : la graine ne change qu'avec « Nouveau tirage » (pas à chaque interaction)
rng = random.Random(st.session_state.gal_graine)
indices = sorted(rng.sample(range(len(pool)), min(k, len(pool))))
tirage = pool.iloc[indices]

colonnes = {"Petite": 8, "Moyenne": 5, "Grande": 3}[densite]
cote = {"Petite": 220, "Moyenne": 300, "Grande": 480}[densite]
st.html(f'<div class="vs-section-desc" style="margin:.6rem 0 .8rem">Tirage n° {st.session_state.gal_graine + 1}'
        f' · {len(tirage)} image(s) parmi {len(pool)}</div>')
ui.grille_images(tirage, colonnes=colonnes, prefixe=f"gal{st.session_state.gal_graine}", cote=cote)

"""Page « Canaux » : décomposition d'une image et images multi-canaux (Séance 2, a.d)."""

import hashlib
import os

import streamlit as st

from frontend import components as ui, seance2 as s2
from seance2 import tp_seance2 as tp2

ui.page_header("Canaux", "Séparer la luminance (les détails) de la chrominance (la couleur).", fil=s2.FIL)
image, _ = s2.choisir_image()
tous, un, complet, multi = st.tabs(["Tous les canaux", "Un seul canal", "Comparaison avec RGB", "Images multi-canaux"])

with tous:
    c1, c2 = st.columns([1, 1])
    espace = c1.selectbox("Espace", tp2.ESPACES, key="s2_can_espace")
    colorise = c2.segmented_control("Affichage", ["Niveaux de gris", "Colorisé"], default="Niveaux de gris",
                                    key="s2_can_mode")
    s2.montrer("afficher_canaux_couleur" if colorise == "Colorisé" else "afficher_canaux", image, espace)

with un:
    c1, c2 = st.columns(2)
    espace = c1.selectbox("Espace", tp2.ESPACES, key="s2_un_espace")
    noms = tp2.CANAUX[espace]
    canal = c2.selectbox("Canal", range(len(noms)), format_func=lambda i, n=noms: f"{n[i][0]} : {n[i][1]}",
                         key=f"s2_un_canal_{espace}")
    s2.montrer("afficher_canal", image, canal, espace, largeur=520)

with complet:
    cible = st.selectbox("Espace cible", [e for e in tp2.ESPACES if e != "RGB"], key="s2_complet")
    s2.montrer("visualiser_espace_complet", image, cible)

with multi:
    envoi = st.file_uploader("Image multi-canaux (.npy ou TIFF, facultatif)", type=["npy", "tif", "tiff"],
                             key="s2_multi")
    noms_bandes = None
    if envoi is None:
        cube, noms_bandes = tp2.image_multispectrale_simulee(), list(tp2.BANDES)
        ui.panneau("Scène satellite <b>simulée</b> à 6 bandes (eau, végétation, sol, ville). Ce n'est pas une vraie "
                   "acquisition : envoyez un fichier pour étudier des données réelles.", "warn")
    else:
        octets = envoi.getvalue()
        cible = os.path.join(s2.DOSSIER_TEMP, "multi",
                             hashlib.sha1(octets).hexdigest()[:12] + os.path.splitext(envoi.name)[1].lower())
        os.makedirs(os.path.dirname(cible), exist_ok=True)
        with open(cible, "wb") as f:
            f.write(octets)
        try:
            cube = tp2.charger_multicanaux(cible)
        except Exception as ex:
            ui.panneau(f"Fichier illisible : {ui.e(str(ex)[:200])}", "err")
            st.stop()
    n = 1 if cube.ndim == 2 else cube.shape[2]
    noms = noms_bandes or [f"Canal {i}" for i in range(n)]
    if n > 40:
        ui.panneau(f"{n} canaux : seuls les 40 premiers sont affichés.", "info")
        cube, noms, n = cube[:, :, :40], noms[:40], 40
    s2.montrer("afficher_multicanaux_gris", cube, noms)

    ui.section("Pseudo-couleur", "Colorier un canal, ou en combiner trois : les couleurs obtenues sont artificielles.")
    canal = st.selectbox("Canal à coloriser", range(n), index=min(3, n - 1), format_func=lambda i, n=noms: n[i],
                         key=f"s2_multi_canal_{n}")
    s2.montrer("afficher_canal_colorisé", cube, canal)
    if n >= 3:
        defauts = (3, 2, 1) if n >= 4 else (0, 1, 2)
        canaux = tuple(col.selectbox(f"{lettre} ←", range(n), index=d, format_func=lambda i, n=noms: n[i],
                                     key=f"s2_rec_{lettre}_{n}")
                       for col, lettre, d in zip(st.columns(3), "RGB", defauts))
        s2.montrer("afficher_reconstruction_RGB", cube, canaux, largeur=520)
        if noms_bandes and canaux == (3, 2, 1):
            ui.panneau("Avec le proche infrarouge affiché en rouge, la <b>végétation</b> ressort en rouge vif : "
                       "elle réfléchit fortement cette bande.", "info")

"""Page « Analyses statistiques » : un onglet par analyse (Plotly) + fonction matplotlib du TP."""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

from frontend import components as ui, data, graphiques as gr
from seance1 import tp_seance1 as tp

base, df = ui.exiger_base()
lisibles = df[df["lisible"]]

ui.page_header(
    "Analyses statistiques",
    "Comprendre l'hétérogénéité de la base avant de la traiter : effectifs, formats, poids, dimensions, "
    "résolutions et ratios d'aspect.")


def livrable(fonction, *args, cle, **kwargs):
    """Exécute à la demande la fonction matplotlib du TP (livrable universitaire)."""
    with st.expander(f"Fonction du TP : {fonction.__name__}() — version matplotlib", icon=":material/school:"):
        if st.toggle("Exécuter la fonction", key=f"mpl-{cle}"):
            with st.spinner(f"Exécution de {fonction.__name__}()…"):
                _, texte, figures = data.executer(fonction, *args, **kwargs)
            for fig in figures:
                st.pyplot(fig)
                plt.close(fig)
            if texte.strip():
                st.code(texte, language=None)


def stats(serie):
    s = pd.Series(serie).dropna()
    return s.min(), s.median(), s.mean(), s.max()


onglets = st.tabs(["Cardinalité", "Formats", "Tailles", "Dimensions", "Résolutions", "Ratios d'aspect"])

# --- Cardinalité ------------------------------------------------------------------------------
with onglets[0]:
    g, d = st.columns([3, 1], vertical_alignment="bottom")
    g.html('<p class="vs-section-desc">Chaque classe doit contenir le même nombre d\'images : une base '
           'déséquilibrée favoriserait certaines classes lors de la recherche.</p>')
    nbi = d.number_input("Images attendues par classe", 1, 50, 5, key="st_nbi")
    par_classe = df.groupby(["id_classe", "classe"]).size().reset_index(name="images")
    incompletes = par_classe[par_classe["images"] < nbi]
    trop = par_classe[par_classe["images"] > nbi]
    ui.rangee_kpi([
        ui.kpi("Classes", len(par_classe), "sous-dossiers de la base", "calques"),
        ui.kpi("Complètes", len(par_classe) - len(incompletes) - len(trop), f"exactement {nbi} images", "valide", "ok"),
        ui.kpi("Incomplètes", len(incompletes), f"moins de {nbi} images", "alerte" if len(incompletes) else "valide", "err" if len(incompletes) else "ok"),
        ui.kpi("Surchargées", len(trop), f"plus de {nbi} images", "alerte" if len(trop) else "valide", "warn" if len(trop) else "ok"),
    ])
    with ui.carte("st-card"):
        ui.section("Nombre d'images par classe")
        ui.graphique(gr.cardinalite(df, nbi), "st-card", 360, legende=False)
    if len(incompletes) or len(trop):
        ui.panneau("<b>Classes à corriger :</b> " + ", ".join(
            f"{r.classe} ({r.images})" for r in pd.concat([incompletes, trop]).itertuples()), "warn")
    else:
        ui.panneau(f"Les {len(par_classe)} classes contiennent exactement <b>{nbi}</b> images.", "ok")
    with st.expander("Données détaillées", icon=":material/table:"):
        st.dataframe(par_classe.rename(columns={"id_classe": "Id", "classe": "Classe", "images": "Images"}),
                     hide_index=True, width="stretch")
    livrable(tp.verifier_cardinalite, base, nbi, cle="card")

# --- Formats ------------------------------------------------------------------------------------
with onglets[1]:
    st.html('<p class="vs-section-desc">Le format conditionne la compression et la compatibilité avec les '
            'bibliothèques. L\'extension peut mentir : le format réel est lu dans l\'en-tête du fichier.</p>')
    reels = df["format_reel"].value_counts()
    tromp = df[df["extension_trompeuse"]]
    ui.rangee_kpi([ui.kpi(fmt, n, f"{n / len(df) * 100:.1f} % des images", "fichier") for fmt, n in reels.items()]
                  + [ui.kpi("Extensions trompeuses", len(tromp), "extension ≠ contenu", "alerte",
                            "warn" if len(tromp) else "ok")])
    g, d = st.columns(2, gap="medium")
    with g, ui.carte("st-fmt-ext"):
        ui.section("Selon l'extension", "Ce que calcule formats_images() du TP.")
        ui.graphique(gr.formats(df, "format_ext"), "st-fmt-ext", 300)
    with d, ui.carte("st-fmt-reel"):
        ui.section("Selon le contenu réel", "Format détecté par Pillow à l'ouverture du fichier.")
        ui.graphique(gr.formats(df, "format_reel"), "st-fmt-reel", 300)
    if len(tromp):
        ui.panneau(f"<b>{len(tromp)} fichier(s)</b> ont une extension qui ne correspond pas à leur contenu. "
                   "L'harmonisation les convertit d'après leur format réel.", "warn")
        with st.expander("Fichiers à extension trompeuse", icon=":material/table:", expanded=False):
            st.dataframe(tromp[["classe", "fichier", "extension", "format_reel"]].rename(columns={
                "classe": "Classe", "fichier": "Fichier", "extension": "Extension", "format_reel": "Format réel"}),
                hide_index=True, width="stretch")
    livrable(tp.formats_images, base, cle="fmt")

# --- Tailles ---------------------------------------------------------------------------------------
with onglets[2]:
    st.html('<p class="vs-section-desc">Le poids des fichiers révèle les images très lourdes (photos haute '
            'résolution, PNG non compressés) qui ralentissent les traitements.</p>')
    mn, med, moy, mx = stats(df["taille_ko"])
    q1, q3 = np.percentile(df["taille_ko"], [25, 75])
    seuil = q3 + 1.5 * (q3 - q1)
    extremes = df[df["taille_ko"] > seuil].sort_values("taille_ko", ascending=False)
    ui.rangee_kpi([
        ui.kpi("Minimum", data.fmt_taille(mn), "fichier le plus léger", "poids"),
        ui.kpi("Médiane", data.fmt_taille(med), f"moyenne {data.fmt_taille(moy)}", "poids"),
        ui.kpi("Maximum", data.fmt_taille(mx), "fichier le plus lourd", "poids", "warn"),
        ui.kpi("Valeurs extrêmes", len(extremes), f"au-delà de {data.fmt_taille(seuil)} (Q3 + 1,5·IQR)", "alerte",
               "warn" if len(extremes) else "ok"),
    ])
    g, d = st.columns([1.4, 1], gap="medium")
    with g, ui.carte("st-tailles"):
        ui.section("Distribution des tailles", "Échelle logarithmique.")
        ui.graphique(gr.tailles(df), "st-tailles", 320, legende=False)
    with d, ui.carte("st-tailles-box"):
        ui.section("Boîte à moustaches", "Les points isolés sont les fichiers extrêmes.")
        ui.graphique(gr.boites([df["taille_ko"]], ["Poids"], titre="Ko (échelle log)", log=True),
                     "st-tailles-box", 320, legende=False)
    with st.expander(f"Fichiers extrêmes ({len(extremes)})", icon=":material/table:"):
        st.dataframe(extremes[["classe", "fichier", "format_reel", "taille_ko"]].rename(columns={
            "classe": "Classe", "fichier": "Fichier", "format_reel": "Format", "taille_ko": "Poids (Ko)"}),
            hide_index=True, width="stretch",
            column_config={"Poids (Ko)": st.column_config.NumberColumn(format="%.0f")})
    livrable(tp.taille_fichiers, base, cle="tailles")

# --- Dimensions ----------------------------------------------------------------------------------------
with onglets[3]:
    st.html('<p class="vs-section-desc">Les dimensions déterminent le redimensionnement nécessaire : '
            'les petites images seront agrandies, les grandes fortement réduites.</p>')
    lmn, lmed, _, lmx = stats(lisibles["largeur"])
    hmn, hmed, _, hmx = stats(lisibles["hauteur"])
    petites = lisibles[(lisibles["largeur"] < 224) | (lisibles["hauteur"] < 224)]
    ui.rangee_kpi([
        ui.kpi("Largeur médiane", int(lmed), f"de {int(lmn)} à {int(lmx)} px", "cadre", unite="px"),
        ui.kpi("Hauteur médiane", int(hmed), f"de {int(hmn)} à {int(hmx)} px", "cadre", unite="px"),
        ui.kpi("Plus grande image", f"{lisibles['megapixels'].max():.0f}", "mégapixels", "images", "warn", unite="MP"),
        ui.kpi("Sous 224 px", len(petites), "seront agrandies (perte de netteté)", "alerte",
               "warn" if len(petites) else "ok"),
    ])
    g, d = st.columns([1.4, 1], gap="medium")
    with g, ui.carte("st-dims"):
        ui.section("Histogrammes des largeurs et des hauteurs")
        ui.graphique(gr.dimensions(lisibles), "st-dims", 320)
    with d, ui.carte("st-dims-box"):
        ui.section("Boîtes à moustaches", "Mise en évidence des extrêmes.")
        ui.graphique(gr.boites([lisibles["largeur"], lisibles["hauteur"]], ["Largeur", "Hauteur"],
                               couleurs=["#4F46E5", "#8B5CF6"], titre="Pixels"), "st-dims-box", 320, legende=False)
    with st.expander("Données détaillées", icon=":material/table:"):
        st.dataframe(lisibles[["classe", "fichier", "largeur", "hauteur", "megapixels"]].rename(columns={
            "classe": "Classe", "fichier": "Fichier", "largeur": "Largeur", "hauteur": "Hauteur",
            "megapixels": "Mégapixels"}), hide_index=True, width="stretch",
            column_config={"Mégapixels": st.column_config.NumberColumn(format="%.2f")})
    livrable(tp.dimensions_images, base, cle="dims")

# --- Résolutions -----------------------------------------------------------------------------------------
with onglets[4]:
    st.html('<p class="vs-section-desc">Chaque point est une image. Les points sur la diagonale y = x sont '
            'carrés ; au-dessus, portrait ; en dessous, paysage.</p>')
    orient = lisibles["orientation"].value_counts()
    ui.rangee_kpi([
        ui.kpi("Paysage", int(orient.get("Paysage", 0)), "largeur > hauteur", "ratio"),
        ui.kpi("Portrait", int(orient.get("Portrait", 0)), "largeur < hauteur", "ratio"),
        ui.kpi("Carrées", int(orient.get("Carrée", 0)), "largeur = hauteur", "cadre"),
        ui.kpi("Résolutions distinctes", lisibles[["largeur", "hauteur"]].drop_duplicates().shape[0],
               "couples largeur × hauteur", "calques"),
    ])
    with ui.carte("st-res"):
        ui.section("Largeur vs hauteur", "Survolez un point pour identifier l'image ; une couleur par format réel.")
        ui.graphique(gr.resolutions(lisibles), "st-res", 460)
    livrable(tp.resolutions_images, base, cle="res")

# --- Ratios ------------------------------------------------------------------------------------------------
with onglets[5]:
    st.html('<p class="vs-section-desc">Le ratio largeur / hauteur indique la déformation subie lors d\'un '
            'redimensionnement en 224×224 sans conservation du ratio.</p>')
    rmn, rmed, _, rmx = stats(lisibles["ratio"])
    extremes_r = lisibles[(lisibles["ratio"] > 2) | (lisibles["ratio"] < .5)].sort_values("ratio")
    ui.rangee_kpi([
        ui.kpi("Ratio médian", f"{rmed:.2f}", "largeur / hauteur", "ratio"),
        ui.kpi("Minimum", f"{rmn:.2f}", "image la plus « portrait »", "ratio"),
        ui.kpi("Maximum", f"{rmx:.2f}", "image la plus « panoramique »", "ratio"),
        ui.kpi("Ratios extrêmes", len(extremes_r), "< 0,5 ou > 2 : forte déformation", "alerte",
               "warn" if len(extremes_r) else "ok"),
    ])
    with ui.carte("st-ratios"):
        ui.section("Distribution des ratios d'aspect")
        ui.graphique(gr.ratios(lisibles), "st-ratios", 340, legende=False)
    if len(extremes_r):
        ui.panneau(f"<b>{len(extremes_r)} image(s)</b> ont un ratio extrême : préférez l'option "
                   "« conserver le ratio » lors de l'harmonisation pour ne pas les déformer.", "warn")
        with st.expander("Images aux ratios extrêmes", icon=":material/table:"):
            st.dataframe(extremes_r[["classe", "fichier", "largeur", "hauteur", "ratio"]], hide_index=True,
                         width="stretch", column_config={"ratio": st.column_config.NumberColumn(format="%.2f")})
    livrable(tp.ratio_aspect_images, base, cle="ratios")

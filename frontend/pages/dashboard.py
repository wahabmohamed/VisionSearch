"""Page « Vue d'ensemble » : vitrine du projet et tableau de bord de la base."""

import numpy as np
import streamlit as st

from frontend import components as ui, data, graphiques as gr, navigation

base, df = ui.exiger_base()

actions = ui.page_header(
    "Vue d'ensemble",
    "Synthèse de la base d'images : composition, qualité et état du pipeline de recherche par le contenu.",
    fil=(), actions=True)
with actions:
    c1, c2 = st.columns(2)
    if c1.button("Explorer", icon=":material/photo_library:", width="stretch"):
        st.switch_page("frontend/pages/exploration.py")
    if c2.button("Harmoniser", icon=":material/tune:", type="primary", width="stretch"):
        st.switch_page("frontend/pages/harmonisation.py")

# --- Hero -------------------------------------------------------------------------
classes = sorted(df["classe"].unique(), key=lambda c: (df.loc[df["classe"] == c, "id_classe"].iloc[0], c))
choix = [classes[int(i)] for i in np.linspace(0, len(classes) - 1, min(8, len(classes)))]
figures = []
for cls in choix:
    ligne = df[df["classe"] == cls].iloc[0]
    uri = data.vignette_uri(ligne["chemin"], 180, carree="recadree")
    if uri:
        figures.append(f'<figure><img src="{uri}" alt="{ui.e(cls)}"><figcaption>{ui.e(cls)}</figcaption></figure>')
st.html(
    f'<div class="vs-hero"><div>'
    f'<span class="vs-hero-eyebrow">{ui.icone("etincelle", 13)} Content-Based Image Retrieval · Séances 1 et 2</span>'
    f'<h2 class="vs-hero-titre">Explore, analyse et <em>transforme</em> tes données visuelles.</h2>'
    f'<p class="vs-hero-texte">VisionSearch prépare une base d\'images pour la recherche par le contenu : '
    f'inventaire, contrôle qualité, statistiques et harmonisation des formats et des résolutions, '
    f'avant l\'extraction de caractéristiques et le calcul de similarité.</p></div>'
    f'<div class="vs-mosaique">{"".join(figures)}</div></div>')
st.html('<div style="height:1.1rem"></div>')

# --- Travail par séance ---------------------------------------------------------------
ui.section("Le TP, séance par séance", "Chaque page correspond à une partie de l'énoncé.")
RESUMES = {
    navigation.SEANCE_1: "Explorer la base, mesurer son hétérogénéité, puis l'harmoniser en JPEG 224×224.",
    navigation.SEANCE_2: "Comprendre les pixels : espaces de couleurs, canaux, quantification, 3D et compression.",
}
for col, (seance, resume) in zip(st.columns(2, gap="medium"), RESUMES.items()):
    with col, ui.carte(f"dash-{seance[-1]}"):
        ui.section(navigation.THEMES[seance], resume, eyebrow=seance)
        gauche, droite = st.columns(2)
        pages = [p for p in navigation.PAGES if p.section == seance]
        for i, p in enumerate(pages):
            (gauche if i < (len(pages) + 1) // 2 else droite).page_link(p.fichier, label=p.titre, icon=p.icone)
st.html('<div style="height:1.1rem"></div>')

# --- KPI ----------------------------------------------------------------------------
n_classes = df["classe"].nunique()
completes = int((df.groupby("classe").size() == 5).sum())
formats = sorted(df["format_reel"].dropna().unique())
tromp = int(df["extension_trompeuse"].sum())
th = data.taux_harmonisation()
if th:
    taux, ok, total = th
    kpi_h = ui.kpi("Taux d'harmonisation", f"{taux * 100:.0f}", f"{ok}/{total} conformes dans BD_images_resized",
                   "bouclier", "ok" if taux == 1 else "warn", unite="%", progression=taux)
else:
    kpi_h = ui.kpi("Taux d'harmonisation", "0", "Harmonisation pas encore lancée", "bouclier", "warn",
                   unite="%", progression=0)
ui.rangee_kpi([
    ui.kpi("Images", data.fmt_nombre(len(df)), f"Poids total {data.fmt_taille(df['taille_ko'].sum())}", "images"),
    ui.kpi("Classes", n_classes, f"{completes}/{n_classes} complètes (5 images)", "calques",
           "ok" if completes == n_classes else "warn", progression=completes / n_classes),
    ui.kpi("Formats détectés", len(formats), " · ".join(formats) + (f" — {tromp} extensions trompeuses" if tromp else ""),
           "fichier", "ok" if len(formats) == 1 else "warn"),
    kpi_h,
])
st.html('<div style="height:1.1rem"></div>')

# --- Tableau de bord ------------------------------------------------------------------
g1, g2 = st.columns([1, 2], gap="medium")
with g1, ui.carte("dash-formats"):
    ui.section("Formats d'images", "Format réel, lu dans le contenu du fichier.")
    ui.graphique(gr.formats(df), "dash-formats", 290)
with g2, ui.carte("dash-classes"):
    ui.section("Images par classe", "Chaque classe doit contenir 5 images.")
    ui.graphique(gr.cardinalite(df), "dash-classes", 290, legende=False)

g1, g2, g3 = st.columns(3, gap="medium")
with g1, ui.carte("dash-res"):
    ui.section("Résolutions", "Largeur vs hauteur ; la diagonale correspond aux images carrées.")
    ui.graphique(gr.resolutions(df), "dash-res", 280, legende=False)
with g2, ui.carte("dash-tailles"):
    ui.section("Tailles de fichiers", "Échelle logarithmique : de quelques Ko à plusieurs Mo.")
    ui.graphique(gr.tailles(df), "dash-tailles", 280, legende=False)
with g3, ui.carte("dash-ratios"):
    ui.section("Ratios d'aspect", "Largeur / hauteur ; 1 = image carrée.")
    ui.graphique(gr.ratios(df), "dash-ratios", 280, legende=False)

g1, g2 = st.columns([1, 1.6], gap="medium")
with g1, ui.carte("dash-qualite"):
    ui.section("Qualité du dataset", "Contrôles automatiques sur la base sélectionnée.")
    ui.controles(data.controles_qualite(df))
with g2, ui.carte("dash-apercu"):
    ui.section("Aperçu du dataset", "Une image par classe, réparties sur toute la base.")
    apercu = df.drop_duplicates("classe")
    idx = np.linspace(0, len(apercu) - 1, min(8, len(apercu))).astype(int)
    ui.grille_images(apercu.iloc[idx], colonnes=4, prefixe="dash", cote=260)

# --- Pipeline CBIR -------------------------------------------------------------------
st.html('<div style="height:.6rem"></div>')
ui.section("Pipeline CBIR", "De la base d'images brute aux résultats de recherche.", eyebrow="Feuille de route")
harmonise = bool(th and th[0] == 1)
ui.pipeline([
    ("Base d'images", f"{len(df)} images, {n_classes} classes", "fait", "Terminé"),
    ("Harmonisation", "JPEG · 224×224 · vérification", "fait" if harmonise else "dispo",
     "Terminé" if harmonise else "Disponible"),
    ("Analyse des couleurs", "Espaces, canaux, quantification", "dispo", "Disponible"),
    ("Extraction de caractéristiques", "Couleur, texture, forme", "futur", "Séance 3"),
    ("Calcul de similarité", "Distances entre descripteurs", "futur", "Prochainement"),
    ("Résultats", "Images les plus proches", "futur", "Prochainement"),
])

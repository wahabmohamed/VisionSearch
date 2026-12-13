"""
Composants visuels réutilisables de VisionSearch.

Les composants d'affichage produisent du HTML (classes .vs-*, voir styles.css) ;
les composants interactifs utilisent les widgets natifs de Streamlit.
"""

import base64
import functools
import html
import os

import numpy as np
import streamlit as st

from frontend import data, theme

# --- Icônes (tracés SVG style « lucide », trait 2 px) ----------------------------
_TRACES = {
    "images": '<rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="9" cy="9" r="2"/><path d="m21 15-3.1-3.1a2 2 0 0 0-2.8 0L6 21"/>',
    "dossier": '<path d="M20 20a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.7-.9l-.8-1.2A2 2 0 0 0 7.9 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z"/>',
    "calques": '<path d="m12.8 2.2a2 2 0 0 0-1.7 0L2.6 6.1a1 1 0 0 0 0 1.8l8.6 3.9a2 2 0 0 0 1.7 0l8.6-3.9a1 1 0 0 0 0-1.8Z"/><path d="m22 17.6-9.2 4.2a2 2 0 0 1-1.7 0L2 17.6"/><path d="m22 12.6-9.2 4.2a2 2 0 0 1-1.7 0L2 12.6"/>',
    "valide": '<circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/>',
    "alerte": '<path d="m21.7 18-8-14a2 2 0 0 0-3.5 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.7-3"/><path d="M12 9v4"/><path d="M12 17h.01"/>',
    "erreur": '<circle cx="12" cy="12" r="10"/><path d="m15 9-6 6"/><path d="m9 9 6 6"/>',
    "bouclier": '<path d="M20 13c0 5-3.5 7.5-7.7 9a1 1 0 0 1-.7 0C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.2-2.7a1.2 1.2 0 0 1 1.5 0C14.5 3.8 17 5 19 5a1 1 0 0 1 1 1z"/><path d="m9 12 2 2 4-4"/>',
    "recherche": '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
    "fichier": '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/><path d="M14 2v4a2 2 0 0 0 2 2h4"/>',
    "cadre": '<path d="M8 3H5a2 2 0 0 0-2 2v3"/><path d="M21 8V5a2 2 0 0 0-2-2h-3"/><path d="M3 16v3a2 2 0 0 0 2 2h3"/><path d="M16 21h3a2 2 0 0 0 2-2v-3"/>',
    "base": '<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5v14a9 3 0 0 0 18 0V5"/><path d="M3 12a9 3 0 0 0 18 0"/>',
    "fleche": '<path d="M5 12h14"/><path d="m12 5 7 7-7 7"/>',
    "info": '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/>',
    "etincelle": '<path d="M9.9 15.5A2 2 0 0 0 8.5 14l-6.1-1.6a.5.5 0 0 1 0-1L8.5 9.9A2 2 0 0 0 9.9 8.5l1.6-6.1a.5.5 0 0 1 1 0l1.6 6.1A2 2 0 0 0 15.5 9.9l6.1 1.6a.5.5 0 0 1 0 1l-6.1 1.6a2 2 0 0 0-1.4 1.4l-1.6 6.1a.5.5 0 0 1-1 0z"/>',
    "palette": '<circle cx="13.5" cy="6.5" r="1.5"/><circle cx="17.5" cy="10.5" r="1.5"/><circle cx="8.5" cy="7.5" r="1.5"/><circle cx="6.5" cy="12.5" r="1.5"/><path d="M12 2C6.5 2 2 6.5 2 12s4.5 10 10 10c.9 0 1.6-.8 1.6-1.7 0-.4-.2-.8-.4-1.1-.3-.3-.4-.7-.4-1.1a1.6 1.6 0 0 1 1.6-1.7h2c3.1 0 5.6-2.5 5.6-5.6C22 6 17.5 2 12 2z"/>',
    "texture": '<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/>',
    "forme": '<path d="M12 3 2 21h20Z"/>',
    "graphe": '<path d="M3 3v18h18"/><path d="M18 17V9"/><path d="M13 17V5"/><path d="M8 17v-3"/>',
    "reglages": '<path d="M20 7h-9"/><path d="M14 17H5"/><circle cx="17" cy="17" r="3"/><circle cx="7" cy="7" r="3"/>',
    "televerser": '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m17 8-5-5-5 5"/><path d="M12 3v12"/>',
    "distance": '<path d="M2 12h20"/><path d="m6 8-4 4 4 4"/><path d="m18 8 4 4-4 4"/>',
    "horloge": '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
    "poids": '<path d="M12 3v18"/><path d="m19 8 3 8a5 5 0 0 1-6 0zV7"/><path d="M3 7h1a17 17 0 0 0 8-2 17 17 0 0 0 8 2h1"/><path d="m5 8 3 8a5 5 0 0 1-6 0zV7"/><path d="M7 21h10"/>',
    "ratio": '<rect x="2" y="6" width="20" height="12" rx="2"/>',
}


_TRACES["logo"] = ('<path d="M4 8V6a2 2 0 0 1 2-2h2"/><path d="M16 4h2a2 2 0 0 1 2 2v2"/>'
                   '<path d="M4 16v2a2 2 0 0 0 2 2h2"/><circle cx="11.5" cy="11.5" r="3.6"/>'
                   '<path d="m14.2 14.2 4.3 4.3"/>')


@functools.lru_cache(maxsize=None)
def _masque(nom):
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="black" '
           'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
           f'{_TRACES.get(nom, _TRACES["info"])}</svg>')
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


def icone(nom, taille=16):
    """Icône monochrome : masque CSS (st.html filtre les balises <svg>), couleur = currentColor."""
    return (f'<span class="vs-ico" aria-hidden="true" style="width:{taille}px;height:{taille}px;'
            f'--vs-ico:url({_masque(nom)})"></span>')


LOGO = icone("logo", 22)

e = html.escape


# --- Styles --------------------------------------------------------------------

@functools.lru_cache(maxsize=1)
def _css():
    with open(os.path.join(os.path.dirname(__file__), "styles.css"), encoding="utf-8") as f:
        return theme.variables_css() + f.read()


def injecter_styles():
    st.html(f"<style>{_css()}</style>")


# --- Briques HTML ------------------------------------------------------------------

def badge(texte, ton="neutre"):
    return f'<span class="vs-badge {ton}">{e(str(texte))}</span>'


def chip(texte, nom_icone=None):
    ic = icone(nom_icone, 13) if nom_icone else ""
    return f'<span class="vs-chip">{ic}{e(str(texte))}</span>'


def page_header(titre, description, fil=("Workspace",), actions=False, meta_extra=()):
    """En-tête de page : fil d'Ariane, titre, description, base active.
    Si actions=True, renvoie une colonne à droite pour y placer les boutons de la page."""
    base = st.session_state.get("base", "")
    df = data.inventaire(base) if base and os.path.isdir(base) else None
    elements_fil = ["VisionSearch", *fil]
    fil_html = ' <span>›</span> '.join(f"<span>{e(x)}</span>" for x in elements_fil)
    fil_html += f' <span>›</span> <span class="actif">{e(titre)}</span>'
    meta = [chip(data.nom_base(base), "base")]
    if df is not None and not df.empty:
        meta.append(chip(f"{data.fmt_nombre(len(df))} images · {df['classe'].nunique()} classes", "images"))
    meta += list(meta_extra)
    bloc = (f'<div class="vs-header"><div class="vs-fil">{fil_html}</div>'
            f'<h1 class="vs-titre">{e(titre)}</h1><p class="vs-desc">{description}</p>'
            f'<div class="vs-header-meta">{"".join(meta)}</div></div>')
    if actions:
        gauche, droite = st.columns([2.6, 1.5], vertical_alignment="bottom")
        with gauche:
            st.html(bloc)
        st.html('<div class="vs-separateur"></div>')
        return droite
    st.html(bloc + '<div class="vs-separateur"></div>')
    return None


def section(titre, description="", eyebrow=""):
    eb = f'<div class="vs-section-eyebrow">{e(eyebrow)}</div>' if eyebrow else ""
    desc = f'<p class="vs-section-desc">{description}</p>' if description else ""
    st.html(f'<div class="vs-section">{eb}<h3 class="vs-section-titre">{e(titre)}</h3>{desc}</div>')


def kpi(label, valeur, sous_texte="", nom_icone="images", ton="", unite="", progression=None):
    barre = ""
    if progression is not None:
        p = max(0.0, min(1.0, float(progression)))
        couleur = {"ok": "var(--vs-succes)", "warn": "var(--vs-avertissement)",
                   "err": "var(--vs-erreur)"}.get(ton, "var(--vs-primaire)")
        barre = f'<div class="vs-kpi-barre"><span style="width:{p * 100:.1f}%;background:{couleur}"></span></div>'
    u = f"<small>{e(unite)}</small>" if unite else ""
    return (f'<div class="vs-kpi"><div class="vs-kpi-haut"><span class="vs-kpi-label">{e(label)}</span>'
            f'<span class="vs-kpi-icone {ton}">{icone(nom_icone)}</span></div>'
            f'<div class="vs-kpi-valeur">{e(str(valeur))}{u}</div>'
            f'<div class="vs-kpi-sous">{sous_texte}</div>{barre}</div>')


def rangee_kpi(cartes):
    """Affiche une liste de KPI (sorties de kpi()) sur une rangée."""
    for col, carte in zip(st.columns(len(cartes)), cartes):
        with col:
            st.html(carte)


def panneau(texte, ton="info", nom_icone=None):
    nom_icone = nom_icone or {"info": "info", "ok": "valide", "warn": "alerte", "err": "erreur"}[ton]
    st.html(f'<div class="vs-panneau {ton}">{icone(nom_icone)}<div>{texte}</div></div>')


def etat_vide(titre, texte, nom_icone="images"):
    st.html(f'<div class="vs-vide"><div class="vs-vide-icone">{icone(nom_icone)}</div>'
            f'<div class="vs-vide-titre">{e(titre)}</div><div class="vs-vide-texte">{texte}</div></div>')


def controles(liste):
    """Liste de contrôles qualité : [(statut 'ok'|'warn'|'err', titre, détail), ...]."""
    ic = {"ok": "valide", "warn": "alerte", "err": "erreur"}
    lignes = "".join(
        f'<div class="vs-controle"><span class="vs-controle-icone {s}">{icone(ic[s])}</span>'
        f'<div class="vs-controle-texte"><div class="vs-controle-titre">{e(t)}</div>'
        f'<div class="vs-controle-detail">{d}</div></div>'
        f'{badge({"ok": "OK", "warn": "À surveiller", "err": "Erreur"}[s], s)}</div>'
        for s, t, d in liste)
    st.html(f'<div class="vs-controles">{lignes}</div>')


def pipeline(etapes):
    """Étapes [(titre, description, statut 'fait'|'dispo'|'futur', libellé)]."""
    tons = {"fait": "ok", "dispo": "info", "futur": "neutre"}
    blocs = []
    for i, (titre, desc, statut, libelle) in enumerate(etapes, 1):
        fleche = (f'<span class="vs-etape-fleche">{icone("fleche")}</span>' if i < len(etapes) else "")
        num = "✓" if statut == "fait" else str(i)
        blocs.append(f'<div class="vs-etape {statut}"><span class="vs-etape-num">{num}</span>'
                     f'<div class="vs-etape-titre">{e(titre)}</div><div class="vs-etape-desc">{e(desc)}</div>'
                     f'{badge(libelle, tons[statut])}{fleche}</div>')
    st.html(f'<div class="vs-pipeline">{"".join(blocs)}</div>')


def fonctionnalites_prevues(items):
    """Grille de fonctionnalités prévues : [(icône, titre, texte)]."""
    cartes = "".join(f'<div class="vs-prevu"><span class="vs-kpi-icone">{icone(i)}</span>'
                     f'<div class="vs-prevu-titre">{e(t)}</div><div class="vs-prevu-texte">{e(x)}</div></div>'
                     for i, t, x in items)
    st.html(f'<div class="vs-grille-prevu">{cartes}</div>')


def carte(cle, border=True):
    """Conteneur blanc arrondi (stylé via la clé vscard-*)."""
    return st.container(border=border, key=f"vscard-{cle}")


def graphique(fig, cle, hauteur=320, legende=True):
    theme.styler_figure(fig, hauteur=hauteur, legende=legende)
    st.plotly_chart(fig, width="stretch", config=theme.CONFIG_PLOTLY, key=f"plot-{cle}")


# --- Images ------------------------------------------------------------------------

def badges_image(ligne):
    """Format (badge, orange si l'extension ment) + dimensions · poids en texte compact."""
    fmt_ton = "warn" if ligne.get("extension_trompeuse") else "info"
    dims = data.fmt_dims(ligne.get("largeur"), ligne.get("hauteur")).replace(" ", "")
    meta = f'{dims} · {data.fmt_taille(ligne.get("taille_ko"))}'
    return (badge(ligne.get("format_reel") or "?", fmt_ton)
            + f'<span class="vs-img-dim" title="{e(meta)}">{e(meta)}</span>')


def image_ou_vide(chemin, cote=320, carree=True):
    donnees = data.vignette(chemin, cote, carree)
    if donnees is None:
        st.html(f'<div class="vs-vide" style="padding:1.2rem">{icone("erreur")}'
                f'<div class="vs-vide-texte">Image illisible</div></div>')
    else:
        st.image(donnees, width="stretch")


def carte_image(ligne, cle, cote=320, details=True):
    with st.container(border=True, key=f"vsimg-{cle}"):
        image_ou_vide(ligne["chemin"], cote)
        st.html(f'<div><div class="vs-img-nom" title="{e(ligne["fichier"])}">{e(ligne["fichier"])}</div>'
                f'<div class="vs-img-classe">{e(ligne["classe"])}</div>'
                f'<div class="vs-img-meta">{badges_image(ligne)}</div></div>')
        if details and st.button("Détails", key=f"btn-{cle}", icon=":material/open_in_full:",
                                 type="tertiary", width="stretch"):
            dialogue_image(ligne)


def grille_images(df, colonnes=5, prefixe="g", cote=320, details=True):
    lignes = df.to_dict("records")
    for i in range(0, len(lignes), colonnes):
        for j, (col, ligne) in enumerate(zip(st.columns(colonnes, gap="small"), lignes[i:i + colonnes])):
            with col:
                carte_image(ligne, f"{prefixe}-{i + j}", cote, details)


@st.dialog("Détails de l'image", width="large")
def dialogue_image(ligne):
    gauche, droite = st.columns([1.45, 1], gap="large")
    with gauche:
        donnees = data.vignette(ligne["chemin"], 1000, carree=False)
        if donnees is None:
            etat_vide("Image illisible", e(ligne.get("erreur", "")), "erreur")
        else:
            st.image(donnees, width="stretch")
    with droite:
        pb = data.problemes_image(ligne)
        fmt_c, taille_c = data.cible_actuelle()
        conforme = not [p for p in pb if not p.startswith("Nom")]
        statut = badge("Conforme à la cible", "ok") if conforme else badge("Non conforme", "warn")
        ratio = ligne.get("ratio")
        ratio_txt = f"{ratio:.2f}" if ratio is not None and not np.isnan(ratio) else "—"
        st.html(
            f'<div class="vs-section-eyebrow">{e(ligne["classe"])}</div>'
            f'<h3 class="vs-section-titre" style="font-size:1.25rem">{e(ligne["fichier"])}</h3>'
            f'<div style="margin:.5rem 0 1rem">{statut}</div>'
            f'<dl class="vs-meta">'
            f'<dt>Format réel</dt><dd>{e(str(ligne.get("format_reel")))}</dd>'
            f'<dt>Extension</dt><dd>{e(ligne["extension"])}</dd>'
            f'<dt>Dimensions</dt><dd>{data.fmt_dims(ligne.get("largeur"), ligne.get("hauteur"))} px</dd>'
            f'<dt>Ratio L/H</dt><dd>{ratio_txt} · {e(str(ligne.get("orientation", "—")))}</dd>'
            f'<dt>Poids</dt><dd>{data.fmt_taille(ligne.get("taille_ko"))}</dd>'
            f'<dt>Cible</dt><dd>{fmt_c.upper()} · {taille_c[0]}×{taille_c[1]}</dd>'
            f'</dl><div style="height:.9rem"></div>'
            f'<div class="vs-chemin">{e(os.path.abspath(ligne["chemin"]))}</div>')
        if pb:
            st.html('<div style="height:.6rem"></div>' + "".join(
                f'<div class="vs-controle"><span class="vs-controle-icone warn">{icone("alerte")}</span>'
                f'<div class="vs-controle-texte"><div class="vs-controle-detail">{e(p)}</div></div></div>'
                for p in pb))


# --- Garde-fous --------------------------------------------------------------------

def exiger_base():
    """Renvoie (base, inventaire) ou arrête la page avec un état vide explicite."""
    base = st.session_state.get("base", "")
    if not base or not os.path.isdir(base):
        etat_vide("Base introuvable",
                  f"Le dossier <code>{e(base)}</code> n'existe pas. Choisissez une base dans la barre latérale.",
                  "dossier")
        st.stop()
    df = data.inventaire(base)
    if df.empty:
        etat_vide("Aucune image", "Ce dossier ne contient aucun sous-dossier de classe avec des images.",
                  "images")
        st.stop()
    return base, df

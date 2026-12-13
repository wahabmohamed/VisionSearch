"""
Couche de données du frontend : inventaire de la base (mis en cache), vignettes optimisées,
détection des bases disponibles et exécution des fonctions du TP (tp_seance1.py).

La logique métier reste dans tp_seance1.py : ce module ne fait que lire et préparer
les données pour l'affichage.
"""

import base64
import io
import os
import re
from contextlib import redirect_stdout

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st
from PIL import Image, ImageOps

from seance1 import tp_seance1 as tp

# --- Emplacements -------------------------------------------------------------
BASE_ORIGINE = r"C:\Users\moham\Downloads\BD_images\BD_images"
RACINE = os.path.dirname(BASE_ORIGINE)
NOM_COPIE = "BD_images_harmonisee"
NOM_SORTIE = "BD_images_resized"
DOSSIER_COPIE = os.path.join(RACINE, NOM_COPIE)
DOSSIER_SORTIE = os.path.join(RACINE, NOM_SORTIE)

# Cible d'harmonisation par défaut (énoncé : JPEG, 224×224)
CIBLE_FORMAT = "jpg"
CIBLE_TAILLE = (224, 224)

FOND_VIGNETTE = (241, 245, 249)   # --vs-surface-2


def meme_chemin(a, b):
    return os.path.normcase(os.path.abspath(a)) == os.path.normcase(os.path.abspath(b))


def bases_disponibles():
    """Bases connues présentes sur le disque : {libellé: chemin}."""
    candidates = [
        ("Base d'origine", BASE_ORIGINE),
        ("Copie harmonisée (JPEG)", DOSSIER_COPIE),
        (f"Base redimensionnée", DOSSIER_SORTIE),
    ]
    return {nom: chemin for nom, chemin in candidates if os.path.isdir(chemin)}


def nom_base(chemin):
    for nom, c in bases_disponibles().items():
        if meme_chemin(c, chemin):
            return nom
    return os.path.basename(os.path.normpath(chemin))


def est_dossier_de_sortie(chemin):
    return meme_chemin(chemin, DOSSIER_COPIE) or meme_chemin(chemin, DOSSIER_SORTIE)


def cible_actuelle():
    """Format et taille visés : ceux de la dernière harmonisation, sinon ceux de l'énoncé."""
    h = st.session_state.get("harmonisation")
    if h:
        return h["format"], tuple(h["taille"])
    return CIBLE_FORMAT, CIBLE_TAILLE


# --- Inventaire ------------------------------------------------------------------

def signature_base(base):
    """Empreinte légère de la base (nb de fichiers, dates) : invalide le cache si elle change."""
    n, derniere = 0, 0.0
    try:
        for d in os.scandir(base):
            if d.is_dir():
                derniere = max(derniere, d.stat().st_mtime)
                for f in os.scandir(d.path):
                    n += 1
                    derniere = max(derniere, f.stat().st_mtime)
    except OSError:
        return "absente"
    return f"{n}-{derniere:.0f}"


def _nom_conforme(fichier, id_classe):
    """Convention de l'énoncé : imageXXY (XX = id de la classe sur 2 chiffres, Y = 1..5)."""
    stem = os.path.splitext(fichier)[0]
    return bool(re.fullmatch(rf"image{id_classe:02d}[1-9]", stem))


@st.cache_data(show_spinner="Analyse de la base…", max_entries=8)
def _inventaire(base, signature):
    lignes = []
    for classe, chemin in tp._toutes_images(base):
        fichier = os.path.basename(chemin)
        ext = os.path.splitext(fichier)[1].lower()
        id_cls = tp._id_classe(classe)
        ligne = {
            "classe": classe,
            "id_classe": id_cls,
            "fichier": fichier,
            "chemin": chemin,
            "extension": ext,
            "format_ext": tp.NOM_FORMAT.get(ext, "AUTRE"),
            "format_reel": None,
            "format_pil": None,
            "largeur": np.nan,
            "hauteur": np.nan,
            "taille_ko": os.path.getsize(chemin) / 1024,
            "mtime": os.path.getmtime(chemin),
            "lisible": True,
            "erreur": "",
            "nom_conforme": _nom_conforme(fichier, id_cls) if id_cls < 10**6 else False,
        }
        try:
            with Image.open(chemin) as img:
                # MPO = JPEG « multi-images » produit par certains appareils photo : c'est bien du JPEG
                ligne["format_reel"] = {"MPO": "JPEG"}.get(img.format, img.format or "AUTRE")
                ligne["format_pil"] = img.format   # valeur brute, utilisée par convertir_images()
                ligne["largeur"], ligne["hauteur"] = img.size
        except Exception as e:  # fichier corrompu ou format inattendu
            ligne["lisible"] = False
            ligne["erreur"] = str(e)[:120]
        lignes.append(ligne)

    df = pd.DataFrame(lignes)
    if df.empty:
        return df
    df["ratio"] = df["largeur"] / df["hauteur"]
    df["orientation"] = np.select(
        [df["largeur"] > df["hauteur"], df["largeur"] < df["hauteur"]],
        ["Paysage", "Portrait"], "Carrée")
    df["extension_trompeuse"] = df["lisible"] & (df["format_ext"] != df["format_reel"])
    df["megapixels"] = df["largeur"] * df["hauteur"] / 1e6
    return df


def inventaire(base):
    """DataFrame de toutes les images de la base (une ligne par image)."""
    return _inventaire(base, signature_base(base))


def conformite(df, format_cible=None, taille=None):
    """Série booléenne : image au format et à la taille cibles (extension comprise)."""
    if format_cible is None or taille is None:
        format_cible, taille = cible_actuelle()
    fmt_pil = {"jpg": "JPEG", "jpeg": "JPEG", "png": "PNG"}.get(format_cible, format_cible.upper())
    ext_ok = {"jpg": {".jpg"}, "jpeg": {".jpg", ".jpeg"}}.get(format_cible, {"." + format_cible})
    return (df["format_reel"].eq(fmt_pil) & df["extension"].isin(ext_ok)
            & df["largeur"].eq(taille[0]) & df["hauteur"].eq(taille[1]))


def problemes_image(ligne, format_cible=None, taille=None):
    """Liste lisible des écarts d'une image par rapport à la cible."""
    if format_cible is None or taille is None:
        format_cible, taille = cible_actuelle()
    fmt_pil = {"jpg": "JPEG", "jpeg": "JPEG", "png": "PNG"}.get(format_cible, format_cible.upper())
    pb = []
    if not ligne["lisible"]:
        return ["Fichier illisible"]
    if ligne["extension_trompeuse"]:
        pb.append(f"Extension trompeuse ({ligne['extension']} mais contenu {ligne['format_reel']})")
    if ligne["format_reel"] != fmt_pil:
        pb.append(f"Format {ligne['format_reel']} au lieu de {fmt_pil}")
    if (ligne["largeur"], ligne["hauteur"]) != tuple(taille):
        pb.append(f"Taille {int(ligne['largeur'])}×{int(ligne['hauteur'])} au lieu de {taille[0]}×{taille[1]}")
    if not ligne["nom_conforme"]:
        pb.append("Nom hors convention imageXXY")
    return pb


def taux_harmonisation():
    """Conformité de la base redimensionnée (BD_images_resized) : (taux, conformes, total) ou None."""
    if not os.path.isdir(DOSSIER_SORTIE):
        return None
    dfr = inventaire(DOSSIER_SORTIE)
    if dfr.empty:
        return None
    ok = int(conformite(dfr).sum())
    return ok / len(dfr), ok, len(dfr)


def controles_qualite(df, nbi_cls=5):
    """Contrôles qualité du dataset : [(statut, titre, détail)] — statut 'ok' | 'warn' | 'err'."""
    res = []
    par_classe = df.groupby("classe").size()
    incompletes = par_classe[par_classe != nbi_cls]
    res.append(("ok" if incompletes.empty else "warn", "Cardinalité des classes",
                f"{len(par_classe) - len(incompletes)}/{len(par_classe)} classes contiennent {nbi_cls} images"))
    illisibles = int((~df["lisible"]).sum())
    res.append(("ok" if illisibles == 0 else "err", "Fichiers lisibles",
                f"{len(df) - illisibles}/{len(df)} images s'ouvrent correctement"))
    tromp = int(df["extension_trompeuse"].sum())
    res.append(("ok" if tromp == 0 else "warn", "Cohérence extension / contenu",
                "Aucune extension trompeuse" if tromp == 0 else f"{tromp} fichier(s) dont l'extension ne correspond pas au contenu"))
    n_fmt = df["format_reel"].nunique()
    res.append(("ok" if n_fmt == 1 else "warn", "Homogénéité des formats",
                f"{n_fmt} format(s) : {', '.join(sorted(df['format_reel'].dropna().unique()))}"))
    d = df[df["lisible"]]
    uniforme = d[["largeur", "hauteur"]].drop_duplicates().shape[0] == 1
    res.append(("ok" if uniforme else "warn", "Homogénéité des résolutions",
                "Toutes les images ont la même taille" if uniforme else
                f"De {int(d['largeur'].min())} à {int(d['largeur'].max())} px de large"))
    noms = int((~df["nom_conforme"]).sum())
    res.append(("ok" if noms == 0 else "warn", "Convention de nommage imageXXY",
                "Tous les noms sont conformes" if noms == 0 else f"{noms} fichier(s) hors convention"))
    lourds = int((df["taille_ko"] > 5 * 1024).sum())
    res.append(("ok" if lourds == 0 else "warn", "Fichiers volumineux (> 5 Mo)",
                "Aucun" if lourds == 0 else f"{lourds} fichier(s), jusqu'à {fmt_taille(df['taille_ko'].max())}"))
    return res


# --- Vignettes -------------------------------------------------------------------

@st.cache_data(show_spinner=False, max_entries=4000)
def _vignette(chemin, cote, mtime, carree):
    try:
        with Image.open(chemin) as img:
            img.draft("RGB", (cote * 2, cote * 2))       # décodage JPEG réduit : rapide
            img = ImageOps.exif_transpose(img)
            if img.mode in ("RGBA", "LA", "P"):
                img = img.convert("RGBA")
                fond = Image.new("RGB", img.size, (255, 255, 255))
                fond.paste(img, mask=img.split()[-1])
                img = fond
            else:
                img = img.convert("RGB")
            if carree == "recadree":   # carré plein (mosaïque décorative) : recadrage centré, sans déformation
                img = ImageOps.fit(img, (cote, cote), Image.LANCZOS)
            else:
                img.thumbnail((cote, cote), Image.LANCZOS)
                if carree:   # cadre uniforme SANS déformer ni rogner
                    img = ImageOps.pad(img, (cote, cote), color=FOND_VIGNETTE)
            tampon = io.BytesIO()
            img.save(tampon, "JPEG", quality=85)
            return tampon.getvalue()
    except Exception:
        return None


def vignette(chemin, cote=320, carree=True):
    """Vignette JPEG (bytes) légère ; None si l'image est illisible."""
    try:
        mtime = os.path.getmtime(chemin)
    except OSError:
        return None
    return _vignette(chemin, cote, mtime, carree)


def vignette_uri(chemin, cote=96, carree=True):
    donnees = vignette(chemin, cote, carree)
    if donnees is None:
        return None
    return "data:image/jpeg;base64," + base64.b64encode(donnees).decode()


# --- Exécution des fonctions du TP -----------------------------------------------

def executer(fonction, *args, **kwargs):
    """Appelle une fonction de tp_seance1 : renvoie (résultat, texte affiché, figures)."""
    tampon, figures = io.StringIO(), []
    show_original = plt.show
    plt.show = lambda *a, **k: figures.append(plt.gcf())
    try:
        with redirect_stdout(tampon):
            resultat = fonction(*args, **kwargs)
    finally:
        plt.show = show_original
    return resultat, tampon.getvalue(), figures


# --- Formats d'affichage ----------------------------------------------------------

def fmt_taille(ko):
    if ko is None or (isinstance(ko, float) and np.isnan(ko)):
        return "—"
    return f"{ko / 1024:.2f} Mo" if ko >= 1024 else f"{ko:.0f} Ko"


def fmt_dims(l, h):
    if pd.isna(l) or pd.isna(h):
        return "—"
    return f"{int(l)} × {int(h)}"


def fmt_nombre(n):
    return f"{n:,}".replace(",", " ")

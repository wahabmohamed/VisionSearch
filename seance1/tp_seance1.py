"""
Mini-moteur de recherche d'images basé sur le contenu — Séance 1
Préparation, exploration et harmonisation de la base d'images.

Dépendances : pillow, matplotlib, numpy (tkinter pour choisir_image).
"""

import os
import re
import random
import shutil
from collections import Counter

import numpy as np
import matplotlib.pyplot as plt
from PIL import Image

# La base contient une image de 108 Mpx (12000x9000) : on relève la limite anti-"decompression bomb"
Image.MAX_IMAGE_PIXELS = 200_000_000

# Extensions reconnues comme images (en minuscules)
EXTENSIONS_IMAGES = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".gif", ".tif", ".tiff"}

# Normalisation extension -> nom de format
NOM_FORMAT = {
    ".jpg": "JPEG", ".jpeg": "JPEG", ".png": "PNG", ".webp": "WEBP",
    ".bmp": "BMP", ".gif": "GIF", ".tif": "TIFF", ".tiff": "TIFF",
}


# =============================================================================
# Outils internes
# =============================================================================

def _est_image(nom_fichier):
    """True si le fichier a une extension d'image (ignore .DS_Store, etc.)."""
    return os.path.splitext(nom_fichier)[1].lower() in EXTENSIONS_IMAGES


def _id_classe(nom_classe):
    """Extrait l'identifiant numérique de 'Classe_XX' (pour trier 1, 2, ..., 62)."""
    m = re.search(r"(\d+)\s*$", nom_classe)
    return int(m.group(1)) if m else 10**6


def _classes(base):
    """Liste triée (par identifiant) des sous-répertoires de la base."""
    noms = [d for d in os.listdir(base)
            if os.path.isdir(os.path.join(base, d)) and not d.startswith((".", "__"))]
    return sorted(noms, key=lambda d: (_id_classe(d), d.lower()))


def _images_classe(repertoire):
    """Liste triée des noms de fichiers images d'un répertoire de classe."""
    return sorted(f for f in os.listdir(repertoire)
                  if os.path.isfile(os.path.join(repertoire, f)) and _est_image(f))


def _toutes_images(base):
    """Liste de tuples (classe, chemin_complet) pour toutes les images de la base."""
    res = []
    for cls in _classes(base):
        rep = os.path.join(base, cls)
        for f in _images_classe(rep):
            res.append((cls, os.path.join(rep, f)))
    return res


def _dimensions(base):
    """Liste de (chemin, largeur, hauteur) en ouvrant chaque image (lecture de l'en-tête)."""
    res = []
    for _, chemin in _toutes_images(base):
        try:
            with Image.open(chemin) as img:
                res.append((chemin, img.width, img.height))
        except Exception as e:
            print(f"[ERREUR] Impossible d'ouvrir {chemin} : {e}")
    return res


def _titre_image(chemin):
    """Titre 'Classe_XXY' : nom de la classe + numéro tiré du nom de fichier (ex. Ananas_081)."""
    classe = os.path.basename(os.path.dirname(chemin))
    nom_classe = re.sub(r"[_\s]*\d+\s*$", "", classe)
    stem = os.path.splitext(os.path.basename(chemin))[0]
    m = re.search(r"(\d+)$", stem)
    return f"{nom_classe}_{m.group(1)}" if m else f"{nom_classe}_{stem}"


# =============================================================================
# 2.a  Fonctions utilitaires pour naviguer dans la base
# =============================================================================

def choisir_image():
    """Ouvre une boîte de dialogue et retourne le chemin complet de l'image choisie."""
    import tkinter as tk
    from tkinter import filedialog

    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    chemin = filedialog.askopenfilename(
        title="Choisir une image",
        filetypes=[("Images", "*.jpg *.jpeg *.png *.webp *.bmp *.gif *.tif *.tiff"),
                   ("Tous les fichiers", "*.*")],
    )
    root.destroy()
    return os.path.abspath(chemin) if chemin else None


def lister_images(chemin_repertoire):
    """Affiche (et retourne) les noms des images d'un sous-dossier de la base."""
    images = _images_classe(chemin_repertoire)
    print(f"{os.path.basename(os.path.normpath(chemin_repertoire))}/ ({len(images)} images)")
    for f in images:
        print(f"    ├── {f}")
    return images


def explorer_base(base):
    """Parcourt récursivement la base : liste les sous-répertoires et leur contenu."""
    print(f"{os.path.basename(os.path.normpath(base))}/")
    for cls in _classes(base):
        rep = os.path.join(base, cls)
        lister_images(rep)
        # parcours récursif des éventuels sous-sous-répertoires
        for sous in _classes(rep):
            explorer_base(os.path.join(rep, sous))


# =============================================================================
# 2.b  Analyse statistique « sans ouvrir l'image »
# =============================================================================

def compter_classes(base):
    """Retourne (nombre de classes, liste des noms de classes)."""
    classes = _classes(base)
    return len(classes), classes


def compter_images(base):
    """Retourne le nombre total d'images de la base."""
    return len(_toutes_images(base))


def verifier_cardinalite(base, nbi_cls=5, afficher=True, ax=None):
    """Vérifie que chaque classe contient nbi_cls images + diagramme en bandes.
    Retourne un dict {classe: nb_images}."""
    compte = {cls: len(_images_classe(os.path.join(base, cls))) for cls in _classes(base)}

    ok = True
    for cls, n in compte.items():
        if n < nbi_cls:
            print(f"[ALERTE] {cls} est incomplète : {n}/{nbi_cls} images")
            ok = False
        elif n > nbi_cls:
            print(f"[ALERTE] {cls} contient trop d'images : {n}/{nbi_cls}")
            ok = False
    if ok:
        print(f"OK : les {len(compte)} classes contiennent exactement {nbi_cls} images.")

    if afficher or ax is not None:
        nouvelle = ax is None
        if nouvelle:
            fig, ax = plt.subplots(figsize=(16, 5))
        couleurs = ["tab:green" if n == nbi_cls else "tab:red" for n in compte.values()]
        ax.bar(range(len(compte)), list(compte.values()), color=couleurs)
        ax.axhline(nbi_cls, color="k", ls="--", lw=1, label=f"attendu = {nbi_cls}")
        ax.set_xticks(range(len(compte)))
        ax.set_xticklabels(list(compte.keys()), rotation=90, fontsize=7)
        ax.set_ylabel("Nombre d'images")
        ax.set_title("Nombre d'images par classe")
        ax.legend()
        if nouvelle:
            plt.tight_layout()
            plt.show()
    return compte


def formats_images(base, afficher=True, ax=None):
    """Répartition des formats (d'après l'extension) + diagramme circulaire.
    Retourne un Counter {format: nb}."""
    formats = Counter(NOM_FORMAT.get(os.path.splitext(c)[1].lower(), "AUTRE")
                      for _, c in _toutes_images(base))
    total = sum(formats.values())
    for fmt, n in formats.most_common():
        print(f"{fmt:6s}: {n:4d} ({100 * n / total:.1f} %)")

    if afficher or ax is not None:
        nouvelle = ax is None
        if nouvelle:
            fig, ax = plt.subplots(figsize=(6, 6))
        ax.pie(list(formats.values()), labels=list(formats.keys()),
               autopct="%1.1f%%", startangle=90)
        ax.set_title("Répartition des formats")
        if nouvelle:
            plt.show()
    return formats


def taille_fichiers(base, afficher=True, axes=None):
    """Répartition des tailles de fichiers (Ko) + histogramme + boîte à moustaches.
    Retourne un dict {chemin: taille_en_Ko}."""
    tailles = {c: os.path.getsize(c) / 1024 for _, c in _toutes_images(base)}
    v = np.array(list(tailles.values()))
    print(f"Taille min : {v.min():.1f} Ko | max : {v.max() / 1024:.2f} Mo | "
          f"moyenne : {v.mean():.1f} Ko | médiane : {np.median(v):.1f} Ko")
    q1, q3 = np.percentile(v, [25, 75])
    seuil = q3 + 1.5 * (q3 - q1)
    extremes = sorted(((t, c) for c, t in tailles.items() if t > seuil), reverse=True)
    print(f"{len(extremes)} fichier(s) extrême(s) (> {seuil:.0f} Ko) :")
    for t, c in extremes:
        print(f"    {os.path.basename(c):15s} {t / 1024:.2f} Mo")

    if afficher or axes is not None:
        nouvelle = axes is None
        if nouvelle:
            fig, axes = plt.subplots(1, 2, figsize=(13, 4.5))
        axes[0].hist(v, bins=30, color="tab:blue", edgecolor="k")
        axes[0].set_xlabel("Taille (Ko)")
        axes[0].set_ylabel("Nombre d'images")
        axes[0].set_title("Histogramme des tailles de fichiers")
        axes[1].boxplot(v, vert=False)
        axes[1].set_xlabel("Taille (Ko)")
        axes[1].set_title("Boîte à moustaches des tailles")
        if nouvelle:
            plt.tight_layout()
            plt.show()
    return tailles


# =============================================================================
# 2.c  Analyse statistique « avec ouverture de l'image »
# =============================================================================

def dimensions_images(base, afficher=True):
    """Répartition des largeurs/hauteurs : 2 histogrammes + boîtes à moustaches.
    Retourne une liste de (chemin, largeur, hauteur)."""
    dims = _dimensions(base)
    L = np.array([d[1] for d in dims])
    H = np.array([d[2] for d in dims])
    print(f"Largeur : min {L.min()} | max {L.max()} | moyenne {L.mean():.0f} | médiane {np.median(L):.0f}")
    print(f"Hauteur : min {H.min()} | max {H.max()} | moyenne {H.mean():.0f} | médiane {np.median(H):.0f}")

    if afficher:
        fig, axes = plt.subplots(1, 3, figsize=(16, 4.5))
        axes[0].hist(L, bins=30, color="tab:orange", edgecolor="k")
        axes[0].set_title("Histogramme des largeurs")
        axes[0].set_xlabel("Largeur (px)")
        axes[1].hist(H, bins=30, color="tab:purple", edgecolor="k")
        axes[1].set_title("Histogramme des hauteurs")
        axes[1].set_xlabel("Hauteur (px)")
        axes[2].boxplot([L, H], tick_labels=["Largeur", "Hauteur"])
        axes[2].set_title("Boîtes à moustaches")
        axes[2].set_ylabel("Pixels")
        plt.tight_layout()
        plt.show()
    return dims


def resolutions_images(base, afficher=True, ax=None, dims=None):
    """Nuage de points largeur vs hauteur + droite y = x."""
    dims = dims if dims is not None else _dimensions(base)
    L = np.array([d[1] for d in dims])
    H = np.array([d[2] for d in dims])
    carrees = int(np.sum(L == H))
    print(f"Images carrées : {carrees} | paysage (L>H) : {int(np.sum(L > H))} | "
          f"portrait (L<H) : {int(np.sum(L < H))}")

    if afficher or ax is not None:
        nouvelle = ax is None
        if nouvelle:
            fig, ax = plt.subplots(figsize=(7, 7))
        ax.scatter(L, H, s=15, alpha=0.6)
        m = max(L.max(), H.max())
        ax.plot([0, m], [0, m], "r--", label="y = x (carré)")
        ax.set_xlabel("Largeur (px)")
        ax.set_ylabel("Hauteur (px)")
        ax.set_title("Résolutions (largeur vs hauteur)")
        ax.legend()
        if nouvelle:
            plt.show()
    return dims


def ratio_aspect_images(base, afficher=True, ax=None, dims=None):
    """Ratio largeur/hauteur de chaque image + histogramme. Retourne {chemin: ratio}."""
    dims = dims if dims is not None else _dimensions(base)
    ratios = {c: w / h for c, w, h in dims}
    r = np.array(list(ratios.values()))
    print(f"Ratio L/H : min {r.min():.2f} | max {r.max():.2f} | médiane {np.median(r):.2f}")

    if afficher or ax is not None:
        nouvelle = ax is None
        if nouvelle:
            fig, ax = plt.subplots(figsize=(8, 4.5))
        ax.hist(r, bins=30, color="tab:green", edgecolor="k")
        ax.axvline(1, color="r", ls="--", label="ratio = 1 (carré)")
        ax.set_xlabel("Ratio largeur / hauteur")
        ax.set_ylabel("Nombre d'images")
        ax.set_title("Histogramme des ratios d'aspect")
        ax.legend()
        if nouvelle:
            plt.show()
    return ratios


# =============================================================================
# 2.d  Visualisation d'exemples
# =============================================================================

def afficher_image(chemin, ax=None):
    """Affiche une image avec son titre Classe_XXY (ex. Ananas_081)."""
    nouvelle = ax is None
    if nouvelle:
        fig, ax = plt.subplots(figsize=(5, 5))
    with Image.open(chemin) as img:
        ax.imshow(img.convert("RGB"))
    ax.set_title(_titre_image(chemin), fontsize=9)
    ax.axis("off")
    if nouvelle:
        plt.show()


def afficher_classe(repertoire):
    """Affiche toutes les images d'une classe dans une même figure (grille 1×n)."""
    images = _images_classe(repertoire)
    n = len(images)
    fig, axes = plt.subplots(1, n, figsize=(3.2 * n, 3.5), squeeze=False)
    for ax, f in zip(axes[0], images):
        afficher_image(os.path.join(repertoire, f), ax=ax)
    fig.suptitle(os.path.basename(os.path.normpath(repertoire)))
    plt.tight_layout()
    plt.show()


def afficher_k_images(base, k, graine=None):
    """Sélectionne k images aléatoires dans la base et les affiche dans une même figure."""
    toutes = [c for _, c in _toutes_images(base)]
    rng = random.Random(graine)
    choix = rng.sample(toutes, min(k, len(toutes)))
    ncol = min(5, len(choix))
    nlig = int(np.ceil(len(choix) / ncol))
    fig, axes = plt.subplots(nlig, ncol, figsize=(3.2 * ncol, 3.4 * nlig), squeeze=False)
    for ax in axes.flat:
        ax.axis("off")
    for ax, c in zip(axes.flat, choix):
        afficher_image(c, ax=ax)
    plt.tight_layout()
    plt.show()
    return choix


def tableau_de_bord(base, nbi_cls=5):
    """Figure matplotlib regroupant les principales statistiques de la base."""
    dims = _dimensions(base)
    fig = plt.figure(figsize=(18, 11))
    gs = fig.add_gridspec(2, 6)
    ax_fmt = fig.add_subplot(gs[0, 0:2])
    ax_cls = fig.add_subplot(gs[0, 2:6])
    ax_res = fig.add_subplot(gs[1, 0:2])
    ax_rat = fig.add_subplot(gs[1, 2:4])
    gs_t = gs[1, 4:6].subgridspec(2, 1, height_ratios=[3, 1], hspace=0.05)
    ax_th = fig.add_subplot(gs_t[0])
    ax_tb = fig.add_subplot(gs_t[1], sharex=ax_th)

    formats_images(base, ax=ax_fmt)
    verifier_cardinalite(base, nbi_cls, ax=ax_cls)
    resolutions_images(base, ax=ax_res, dims=dims)
    ratio_aspect_images(base, ax=ax_rat, dims=dims)
    taille_fichiers(base, axes=[ax_th, ax_tb])
    ax_tb.set_title("")
    plt.setp(ax_th.get_xticklabels(), visible=False)
    ax_th.set_xlabel("")

    n_cls, _ = compter_classes(base)
    fig.suptitle(f"Tableau de bord — {n_cls} classes, {compter_images(base)} images",
                 fontsize=15)
    plt.tight_layout()
    plt.show()


# =============================================================================
# 3.  Harmonisation de la base
# =============================================================================

def convertir_images(base, format="jpg", supp_orig=False):
    """Convertit si besoin chaque image dans le format choisi ('jpg' ou 'png').
    Supprime l'original si supp_orig=True. Retourne le nombre d'images converties."""
    format = format.lower().lstrip(".")
    if format == "jpeg":
        format = "jpg"
    format_pil = {"jpg": "JPEG", "png": "PNG"}.get(format, format.upper())
    ext_cible = "." + format

    nb = 0
    for _, chemin in _toutes_images(base):
        racine, ext = os.path.splitext(chemin)
        nouveau = racine + ext_cible
        with Image.open(chemin) as img:
            format_reel = img.format
        if format_reel == format_pil:
            # déjà au bon format : on normalise seulement l'extension (.jpeg, .JPG -> .jpg)
            if ext != ext_cible:
                tmp = racine + ".tmp_renommage"
                os.rename(chemin, tmp)
                os.rename(tmp, nouveau)
            continue

        with Image.open(chemin) as img:
            if format_pil == "JPEG":
                # JPEG ne gère pas la transparence : on aplatit sur fond blanc
                if img.mode in ("RGBA", "LA", "P"):
                    img = img.convert("RGBA")
                    fond = Image.new("RGB", img.size, (255, 255, 255))
                    fond.paste(img, mask=img.split()[-1])
                    img = fond
                else:
                    img = img.convert("RGB")
            # on écrit d'abord dans un fichier temporaire : utile quand l'extension
            # ment (ex. un PNG nommé .jpg) et que la cible a le même nom que l'original
            tmp = racine + ".tmp_conversion"
            if format_pil == "JPEG":
                img.save(tmp, "JPEG", quality=95)
            else:
                img.save(tmp, format_pil)
        meme_nom = os.path.normcase(nouveau) == os.path.normcase(chemin)
        if supp_orig and not meme_nom:
            os.remove(chemin)
        if meme_nom or not os.path.exists(nouveau) or supp_orig:
            os.replace(tmp, nouveau)
        else:
            # original conservé et un fichier du même nom existe déjà : on ne l'écrase pas
            nouveau = racine + "_conv" + ext_cible
            os.replace(tmp, nouveau)
        nb += 1
    print(f"{nb} image(s) convertie(s) en {format_pil}.")
    return nb


def redimensionner_images(base, taille=(224, 224), conserver_ratio=False, sortie=None):
    """Redimensionne toutes les images à `taille` et les sauvegarde dans BD_images_resized/.
    - conserver_ratio=False : étirement direct à la taille demandée.
    - conserver_ratio=True  : redimensionnement en gardant le ratio puis
      remplissage (padding noir) pour obtenir exactement `taille`.
    Retourne le chemin du répertoire de sortie."""
    if sortie is None:
        sortie = os.path.join(os.path.dirname(os.path.abspath(base)), "BD_images_resized")
    os.makedirs(sortie, exist_ok=True)

    nb = 0
    for cls, chemin in _toutes_images(base):
        rep_out = os.path.join(sortie, cls)
        os.makedirs(rep_out, exist_ok=True)
        with Image.open(chemin) as img:
            fmt = img.format
            img = img.convert("RGB") if fmt == "JPEG" or img.mode not in ("RGB", "RGBA") else img
            if conserver_ratio:
                copie = img.copy()
                copie.thumbnail(taille, Image.LANCZOS)
                fond = Image.new(copie.mode, taille, (0, 0, 0) if copie.mode == "RGB" else (0, 0, 0, 0))
                fond.paste(copie, ((taille[0] - copie.width) // 2, (taille[1] - copie.height) // 2))
                res = fond
            else:
                res = img.resize(taille, Image.LANCZOS)
            dest = os.path.join(rep_out, os.path.basename(chemin))
            if os.path.splitext(dest)[1].lower() in (".jpg", ".jpeg") and res.mode != "RGB":
                res = res.convert("RGB")
            res.save(dest)
        nb += 1
    print(f"{nb} image(s) redimensionnée(s) en {taille[0]}x{taille[1]} -> {sortie}")
    return sortie


def verifier_harmonisation(base, format="jpg", taille=(224, 224)):
    """Vérifie format et dimensions de toutes les images. Affiche et retourne un rapport."""
    format = format.lower().lstrip(".")
    formats_ok = {"jpg": {"JPEG"}, "jpeg": {"JPEG"}, "png": {"PNG"}}.get(format, {format.upper()})
    ext_ok = {"jpg": {".jpg"}, "jpeg": {".jpg", ".jpeg"}}.get(format, {"." + format})

    total = 0
    mauvais_format, mauvaise_taille = [], []
    for _, chemin in _toutes_images(base):
        total += 1
        try:
            with Image.open(chemin) as img:
                fmt_reel, dims = img.format, img.size
        except Exception:
            mauvais_format.append(chemin)
            continue
        # format correct = extension ET contenu réel conformes
        if os.path.splitext(chemin)[1] not in ext_ok or fmt_reel not in formats_ok:
            mauvais_format.append(chemin)
        if tuple(dims) != tuple(taille):
            mauvaise_taille.append(chemin)

    bien = total - len(set(mauvais_format) | set(mauvaise_taille))
    rapport = {
        "nb_total": total,
        "nb_bien_formatees": bien,
        "nb_format_incorrect": len(mauvais_format),
        "liste_format_incorrect": [os.path.relpath(c, base) for c in mauvais_format],
        "nb_taille_incorrecte": len(mauvaise_taille),
        "liste_taille_incorrecte": [os.path.relpath(c, base) for c in mauvaise_taille],
    }
    print("=" * 50)
    print(f"Nb total d'images                 : {rapport['nb_total']}")
    print(f"Nb d'images bien formatées        : {rapport['nb_bien_formatees']}")
    print(f"Nb d'images avec format incorrect : {rapport['nb_format_incorrect']}")
    print(f"Liste des images avec format incorrect : {rapport['liste_format_incorrect']}")
    print(f"Nb d'images avec taille incorrecte : {rapport['nb_taille_incorrecte']}")
    print(f"Liste des images avec taille incorrecte : {rapport['liste_taille_incorrecte']}")
    print("=" * 50)
    return rapport


# =============================================================================
# Démonstration
# =============================================================================

if __name__ == "__main__":
    BASE = r"C:\Users\moham\Downloads\BD_images\BD_images"   # chemin vers la base (à adapter)

    # 2.a
    lister_images(os.path.join(BASE, "Ananas_8"))
    explorer_base(BASE)

    # 2.b
    n, noms = compter_classes(BASE)
    print(f"\n{n} classes : {noms}")
    print(f"{compter_images(BASE)} images au total\n")
    verifier_cardinalite(BASE, 5)
    formats_images(BASE)
    taille_fichiers(BASE)

    # 2.c
    dimensions_images(BASE)
    resolutions_images(BASE)
    ratio_aspect_images(BASE)

    # 2.d
    afficher_image(os.path.join(BASE, "Ananas_8", "image081.jpg"))
    afficher_classe(os.path.join(BASE, "Table_52"))
    afficher_k_images(BASE, 10)
    tableau_de_bord(BASE)

    # 3. Harmonisation (travailler sur une COPIE pour garder la base d'origine)
    COPIE = os.path.join(os.path.dirname(BASE), "BD_images_harmonisee")
    if not os.path.exists(COPIE):
        shutil.copytree(BASE, COPIE)
    convertir_images(COPIE, format="jpg", supp_orig=True)
    sortie = redimensionner_images(COPIE, taille=(224, 224), conserver_ratio=False)
    verifier_harmonisation(sortie, format="jpg", taille=(224, 224))

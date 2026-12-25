"""II.b — Exploration pratique des formats d'images : tailles, compression, métadonnées EXIF."""

import os

import matplotlib.pyplot as plt
import numpy as np
from PIL import ExifTags, Image, ImageOps, features

from seance2.outils import _afficher_grille, _amplifier, erreur_moyenne, image_difference

DOSSIER_RESULTATS = "resultats_seance2"
FORMATS_PIL = {"jpg": "JPEG", "png": "PNG", "bmp": "BMP", "tiff": "TIFF", "webp": "WEBP", "avif": "AVIF"}
FORMATS_COMPRESSES = ["jpg", "webp"] + (["avif"] if features.check("avif") else [])


# --- Outils internes --------------------------------------------------------------

def _ouvrir_rgb(chemin):
    """Ouvre une image en RGB, dans le bon sens (rotation EXIF appliquée)."""
    with Image.open(chemin) as img:
        return ImageOps.exif_transpose(img).convert("RGB")


def _sortie(dossier, chemin, sous_dossier):
    """Crée et retourne le dossier de sortie, ainsi que le nom de l'image sans extension."""
    nom = os.path.splitext(os.path.basename(chemin))[0]
    dossier = os.path.join(dossier or DOSSIER_RESULTATS, nom, sous_dossier)
    os.makedirs(dossier, exist_ok=True)
    return dossier, nom


def _enregistrer(img, chemin, qualite=None):
    """Enregistre l'image et retourne la taille du fichier en octets."""
    ext = os.path.splitext(chemin)[1][1:].lower()
    options = {"quality": qualite} if qualite is not None and ext in ("jpg", "webp", "avif") else {}
    img.save(chemin, FORMATS_PIL[ext], **options)
    return os.path.getsize(chemin)


def _octets(n):
    return f"{n:,}".replace(",", " ") + " octets"


def _comparer_versions(original, versions, titre):
    """Affiche les versions et leurs différences avec l'originale. versions : [(nom, chemin, taille)]."""
    ref = np.array(original)
    images, diffs, bilan = [], [], []
    for nom, chemin, taille in versions:
        img = np.array(_ouvrir_rgb(chemin))
        diffs.append(_amplifier(image_difference(ref, img)))
        images.append(img)
        bilan.append({"version": nom, "octets": taille, "erreur": erreur_moyenne(ref, img)})
    _afficher_grille([ref, *images, None, *diffs],
                     ["Originale"] + [f"{b['version']}\n{b['octets'] / 1024:.1f} Ko" for b in bilan]
                     + [""] + [f"Différence x10\nerreur = {b['erreur']:.2f}" for b in bilan],
                     colonnes=len(versions) + 1, titre=titre, cote=2.6)
    return bilan


def _imprimer(bilan):
    for b in bilan:
        print(f"  {b['version']:<14} {_octets(b['octets']):>18}   erreur moyenne = {b['erreur']:.3f}")


# --- a. Comparaison des formats ---------------------------------------------------

def comparer_formats(image_path, dossier=None):
    """Enregistre l'image en png, jpg, bmp, tiff et webp, puis compare tailles et erreurs."""
    img = _ouvrir_rgb(image_path)
    sortie, nom = _sortie(dossier, image_path, "formats")
    bilan = []
    for ext in ("png", "jpg", "bmp", "tiff", "webp"):
        chemin = os.path.join(sortie, f"{nom}.{ext}")
        taille = _enregistrer(img, chemin)
        bilan.append({"version": ext, "octets": taille,
                      "erreur": erreur_moyenne(np.array(img), np.array(_ouvrir_rgb(chemin)))})
    print(f"Image {img.width} x {img.height} (fichier de départ : {_octets(os.path.getsize(image_path))})")
    _imprimer(bilan)

    fig, ax = plt.subplots(figsize=(8, 3.5), layout="constrained")
    barres = ax.bar([b["version"] for b in bilan], [b["octets"] / 1024 for b in bilan],
                    color=["#10B981" if b["erreur"] == 0 else "#F59E0B" for b in bilan])
    ax.bar_label(barres, fmt="%.0f Ko")
    ax.set_ylabel("Taille (Ko)")
    ax.set_title("Taille selon le format (vert : sans perte, orange : avec perte)")
    ax.spines[["top", "right"]].set_visible(False)
    plt.show()
    return bilan


# --- b. Effets de la compression --------------------------------------------------

def compression_jpeg(image_path, niveaux_qualite=[95, 80, 60, 40, 20], dossier=None):
    """Enregistre l'image en JPEG à plusieurs qualités et la compare à l'originale."""
    img = _ouvrir_rgb(image_path)
    sortie, nom = _sortie(dossier, image_path, "jpeg_qualites")
    versions = []
    for q in niveaux_qualite:
        chemin = os.path.join(sortie, f"{nom}_q{q}.jpg")
        versions.append((f"qualité {q}", chemin, _enregistrer(img, chemin, q)))
    bilan = _comparer_versions(img, versions, "Compression JPEG selon la qualité")
    _imprimer(bilan)
    return bilan


def _generations(img, sortie, prefixe, ext, n_iter, qualite):
    """Première compression, puis n_iter ré-enregistrements : n_iter + 1 fichiers."""
    versions = []
    for i in range(1, n_iter + 2):
        chemin = os.path.join(sortie, f"{prefixe}_{i}.{ext}")
        versions.append((f"{ext} n°{i}", chemin, _enregistrer(img, chemin, qualite)))
        img = _ouvrir_rgb(chemin)            # l'itération suivante repart du fichier compressé
    return versions


def recompression_recursive(image_path, n_iter=5, qualite=80, dossier=None):
    """Effet de génération : l'image est rouverte et ré-enregistrée en JPEG n_iter fois."""
    img = _ouvrir_rgb(image_path)
    sortie, nom = _sortie(dossier, image_path, "jpeg_recompression")
    versions = _generations(img, sortie, nom, "jpg", n_iter, qualite)
    bilan = _comparer_versions(img, versions, f"Re-compression JPEG répétée (qualité {qualite})")
    _imprimer(bilan)
    return bilan


def comparer_formats_compresses(image_path, qualite=80, dossier=None):
    """Compare JPEG, WebP et AVIF (si disponible) au même réglage de qualité."""
    img = _ouvrir_rgb(image_path)
    sortie, nom = _sortie(dossier, image_path, "formats_compresses")
    versions = []
    for ext in FORMATS_COMPRESSES:
        chemin = os.path.join(sortie, f"{nom}.{ext}")
        versions.append((ext, chemin, _enregistrer(img, chemin, qualite)))
    bilan = _comparer_versions(img, versions, f"Formats compressés (réglage de qualité {qualite})")
    _imprimer(bilan)
    if "avif" not in FORMATS_COMPRESSES:
        print("  AVIF non disponible dans cette version de Pillow.")
    return bilan


def recompression_formats(image_path, n_iter=5, qualite=80, dossier=None):
    """Re-compression répétée en JPEG, WebP et AVIF : tailles, images et erreur cumulée."""
    img = _ouvrir_rgb(image_path)
    sortie, nom = _sortie(dossier, image_path, "recompression_formats")
    bilans = {}
    for ext in FORMATS_COMPRESSES:
        versions = _generations(img, sortie, f"{nom}_{ext}", ext, n_iter, qualite)
        print(f"\n{ext.upper()} :")
        bilans[ext] = _comparer_versions(img, versions, f"Re-compression {ext.upper()} (qualité {qualite})")
        _imprimer(bilans[ext])

    fig, (g, d) = plt.subplots(1, 2, figsize=(11, 3.8), layout="constrained")
    for ext, bilan in bilans.items():
        x = range(1, len(bilan) + 1)
        g.plot(x, [b["erreur"] for b in bilan], "o-", label=ext)
        d.plot(x, [b["octets"] / 1024 for b in bilan], "o-", label=ext)
    g.set(title="Dégradation cumulée", xlabel="Nombre d'enregistrements", ylabel="Erreur moyenne")
    d.set(title="Taille des fichiers", xlabel="Nombre d'enregistrements", ylabel="Ko")
    for ax in (g, d):
        ax.set_ylim(bottom=0)
        ax.grid(alpha=0.3)
        ax.legend()
    plt.show()
    return bilans


# --- c. Métadonnées ---------------------------------------------------------------

def _valeur_lisible(v):
    if isinstance(v, bytes):
        return f"<{len(v)} octets>"
    if isinstance(v, str):
        return v.replace("\x00", "").strip()
    return str(v)


def _degres(dms, ref):
    """(degrés, minutes, secondes) -> degrés décimaux signés."""
    d, m, s = (float(x) for x in dms)
    return (d + m / 60 + s / 3600) * (-1 if ref in ("S", "W") else 1)


def lire_metadonnees(image_path):
    """Affiche et retourne les informations du fichier et ses métadonnées EXIF."""
    with Image.open(image_path) as img:
        fichier = {"Format": img.format, "Mode": img.mode, "Dimensions": f"{img.width} x {img.height}",
                   "Taille": _octets(os.path.getsize(image_path))}
        if "dpi" in img.info:
            fichier["Résolution (dpi)"] = " x ".join(f"{float(x):.0f}" for x in img.info["dpi"])
        fichier["Profil ICC"] = "oui" if img.info.get("icc_profile") else "non"
        fichier["XMP"] = "oui" if img.info.get("xmp") else "non"
        brut = img.getexif()
        exif = {ExifTags.TAGS.get(k, str(k)): _valeur_lisible(v) for k, v in brut.items()
                if k not in (ExifTags.IFD.Exif, ExifTags.IFD.GPSInfo)}
        exif |= {ExifTags.TAGS.get(k, str(k)): _valeur_lisible(v)
                 for k, v in brut.get_ifd(ExifTags.IFD.Exif).items() if k != 0x927C}   # sans MakerNote
        gps = brut.get_ifd(ExifTags.IFD.GPSInfo)
    if 2 in gps and 4 in gps:
        try:
            exif["Position GPS"] = f"{_degres(gps[2], gps.get(1)):.5f}, {_degres(gps[4], gps.get(3)):.5f}"
        except (TypeError, ValueError, ZeroDivisionError):
            pass   # balises GPS présentes mais vides ou mal formées

    print("Informations du fichier :")
    for k, v in fichier.items():
        print(f"  {k:<28}: {v}")
    print(f"Métadonnées EXIF : {len(exif) or 'aucune'}")
    for k, v in exif.items():
        print(f"  {k:<28}: {v[:80]}")
    return {"fichier": fichier, "exif": exif}

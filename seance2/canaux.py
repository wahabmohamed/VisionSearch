"""II.a.d — Visualisation et décomposition des canaux."""

import cv2
import numpy as np
from PIL import Image, ImageSequence

from seance2.espaces import CANAUX, convertir
from seance2.outils import _afficher_grille, _en_rgb


def _etirer(canal):
    """Normalise un canal dans [0, 255] (min -> 0, max -> 255)."""
    canal = canal.astype(np.float64)
    mini, maxi = canal.min(), canal.max()
    if maxi == mini:
        return np.zeros(canal.shape, np.uint8)
    return np.rint((canal - mini) / (maxi - mini) * 255).astype(np.uint8)


def _canal_gris(canal, maximum=255):
    """Canal prêt à afficher en gris ; H (0-179) est étalé sur 0-255."""
    return canal if maximum == 255 else np.rint(canal * (255 / maximum)).astype(np.uint8)


def _coloriser(canal, espace, indice):
    """Version colorisée d'un canal selon sa composante principale."""
    nom = CANAUX[espace][indice][0]
    zero, plein = np.zeros_like(canal), np.full_like(canal, 255)
    if espace == "RGB":
        couches = [zero, zero, zero]
        couches[indice] = canal
        return np.dstack(couches)
    if nom == "H":                          # teinte pure : S et V au maximum
        return cv2.cvtColor(np.dstack([canal, plein, plein]), cv2.COLOR_HSV2RGB)
    if nom == "Cb":
        return np.dstack([zero, zero, canal])
    if nom == "Cr":
        return np.dstack([canal, zero, zero])
    if nom in ("a*", "b*"):                 # clarté fixe, l'autre axe neutre (128)
        neutre, clarte = np.full_like(canal, 128), np.full_like(canal, 160)
        lab = [clarte, canal, neutre] if nom == "a*" else [clarte, neutre, canal]
        return cv2.cvtColor(np.dstack(lab), cv2.COLOR_LAB2RGB)
    if espace == "CMYK" and nom != "K":     # encre : blanc = pas d'encre
        couches = [plein, plein, plein]
        couches[indice] = 255 - canal
        return np.dstack(couches)
    return 255 - canal if espace == "CMYK" else canal   # luminance, saturation, intensité... en gris


def afficher_canaux(image, espace="RGB"):
    """Affiche l'image puis tous ses canaux en niveaux de gris.

    `image` est en RGB. Une image à plus de 4 canaux est affichée telle quelle, canal par canal.
    """
    if image.ndim == 3 and image.shape[2] > 4:
        return afficher_multicanaux_gris(image)
    original, conv = _en_rgb(image), convertir(image, espace)
    noms = CANAUX[espace]
    _afficher_grille([original] + [_canal_gris(conv[:, :, i], m) for i, (_, _, m) in enumerate(noms)],
                     ["Originale"] + [f"{n} : {d}" for n, d, _ in noms],
                     colonnes=len(noms) + 1, titre=f"Canaux de l'espace {espace}")
    print(f"Canaux {espace} (écart-type = contraste du canal) :")
    for i, (n, _, _) in enumerate(noms):
        print(f"  {n:<3} moyenne = {conv[:, :, i].mean():6.1f}   écart-type = {conv[:, :, i].std():5.1f}")


def afficher_canaux_couleur(image, espace="RGB"):
    """Affiche chaque canal colorisé (en haut) et en niveaux de gris (en bas)."""
    original, conv = _en_rgb(image), convertir(image, espace)
    noms = CANAUX[espace]
    couleurs = [_coloriser(conv[:, :, i], espace, i) for i in range(len(noms))]
    gris = [_canal_gris(conv[:, :, i], m) for i, (_, _, m) in enumerate(noms)]
    _afficher_grille([original, *couleurs, None, *gris],
                     ["Originale"] + [f"{n} colorisé" for n, _, _ in noms]
                     + [""] + [f"{n} en gris" for n, _, _ in noms],
                     colonnes=len(noms) + 1, titre=f"Canaux colorisés de l'espace {espace}")


def afficher_canal(image, canal=0, espace="RGB"):
    """Affiche uniquement le canal choisi, avec son nom."""
    noms = CANAUX[espace]
    if not 0 <= canal < len(noms):
        raise ValueError(f"{espace} a {len(noms)} canaux : canal doit être entre 0 et {len(noms) - 1}")
    nom, description, maximum = noms[canal]
    c = convertir(image, espace)[:, :, canal]
    _afficher_grille([_canal_gris(c, maximum)], [f"{nom} : {description}"], colonnes=1,
                     titre=f"Espace {espace}, canal {canal}", cote=4.5)
    return c


def visualiser_espace_complet(image, espace_cible="HSV"):
    """Image originale et ses canaux RGB, puis image convertie et ses canaux."""
    original, conv = _en_rgb(image), convertir(image, espace_cible)
    noms = CANAUX[espace_cible]
    colonnes = len(noms) + 1
    ligne1 = [original] + [original[:, :, i] for i in range(3)] + [None] * (colonnes - 4)
    ligne2 = [conv[:, :, :3]] + [_canal_gris(conv[:, :, i], m) for i, (_, _, m) in enumerate(noms)]
    _afficher_grille(ligne1 + ligne2,
                     ["Originale (RGB)", "R", "G", "B"] + [""] * (colonnes - 4)
                     + [f"Convertie ({espace_cible})\ncouleurs artificielles"] + [f"{n} : {d}" for n, d, _ in noms],
                     colonnes=colonnes, titre=f"RGB et {espace_cible}")


# --- iv. Images multi-canaux ------------------------------------------------------

BANDES = ("Bleu", "Vert", "Rouge", "Proche infrarouge", "Infrarouge moyen", "Thermique")


def image_multispectrale_simulee(taille=256, graine=0):
    """Scène satellite SIMULÉE à 6 bandes (uint16) : eau, végétation, sol nu, ville.

    Ce n'est pas une vraie acquisition : les réflectances sont des ordres de grandeur typiques.
    """
    rng = np.random.default_rng(graine)
    y, x = np.mgrid[0:taille, 0:taille] / taille
    carte = np.full((taille, taille), 2)                                         # sol nu
    carte[(np.sin(7 * x) + np.cos(6 * y) + 0.6 * np.sin(14 * x * y)) > 0.2] = 1  # végétation
    carte[np.abs(y - 0.5 - 0.15 * np.sin(6 * x)) < 0.07] = 0                     # rivière
    ville = (x > 0.62) & (x < 0.92) & (y > 0.08) & (y < 0.34)
    carte[ville] = np.where(((x * 40).astype(int) % 4 == 0) | ((y * 40).astype(int) % 4 == 0), 2, 3)[ville]
    #                       Bleu  Vert  Rouge PIR   IRM   Therm.
    signatures = np.array([[0.08, 0.07, 0.04, 0.02, 0.01, 0.30],    # eau
                           [0.04, 0.09, 0.05, 0.48, 0.22, 0.42],    # végétation
                           [0.12, 0.17, 0.23, 0.30, 0.38, 0.68],    # sol nu
                           [0.20, 0.21, 0.23, 0.25, 0.27, 0.80]])   # ville
    image = signatures[carte] * (1 + 0.07 * rng.standard_normal((taille, taille, 6)))
    return np.clip(image * 10000, 0, 65535).astype(np.uint16)


def charger_multicanaux(chemin):
    """Charge une vraie image multi-canaux : .npy (H, L, C) ou TIFF (chaque page = un canal)."""
    if str(chemin).lower().endswith(".npy"):
        image = np.load(chemin, allow_pickle=False)
        if image.ndim not in (2, 3):
            raise ValueError(f"Tableau à {image.ndim} dimensions : (hauteur, largeur, canaux) attendu")
        return image
    with Image.open(chemin) as img:
        pages = [np.array(p) for p in ImageSequence.Iterator(img)]
    if len({p.shape[:2] for p in pages}) > 1:
        pages = pages[:1]                        # pages de tailles différentes : on garde la première
    return pages[0] if len(pages) == 1 else np.dstack(pages)


def _tranche(image, canal):
    """Extrait un canal d'une image 2D ou 3D."""
    return image if image.ndim == 2 else image[:, :, canal]


def afficher_multicanaux_gris(image, noms=None):
    """Affiche tous les canaux en niveaux de gris, quel que soit leur nombre."""
    n = 1 if image.ndim == 2 else image.shape[2]
    noms = noms or [f"Canal {i}" for i in range(n)]
    _afficher_grille([_etirer(_tranche(image, i)) for i in range(n)], list(noms), colonnes=min(n, 4),
                     titre=f"{n} canaux normalisés" if n > 1 else "1 canal")


def afficher_canal_colorisé(image, canal=0):
    """Affiche le canal choisi en gris, en rouge, en vert et en bleu."""
    c = _etirer(_tranche(image, canal))
    zero = np.zeros_like(c)
    _afficher_grille([c, np.dstack([c, zero, zero]), np.dstack([zero, c, zero]), np.dstack([zero, zero, c])],
                     ["Niveaux de gris", "Rouge", "Vert", "Bleu"], titre=f"Canal {canal} colorisé")


def afficher_reconstruction_RGB(image, canaux=(0, 1, 2)):
    """Recompose une image RGB à partir de trois canaux, chacun normalisé dans [0, 255]."""
    if len(canaux) != 3:
        raise ValueError("Il faut exactement trois canaux (R, G, B).")
    rgb = np.dstack([_etirer(_tranche(image, c)) for c in canaux])
    _afficher_grille([rgb], [f"R = canal {canaux[0]}, G = canal {canaux[1]}, B = canal {canaux[2]}"],
                     colonnes=1, titre="Reconstruction RGB", cote=4.5)
    return rgb

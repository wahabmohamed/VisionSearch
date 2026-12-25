"""II.a.e — Quantification uniforme des couleurs."""

import cv2
import numpy as np

from seance2.espaces import CANAUX, convertir, reconvertir
from seance2.canaux import _canal_gris
from seance2.outils import _afficher_grille, _en_rgb, _en_uint8, erreur_moyenne


def _quantifier(valeurs, niveaux, dynamique=256):
    """Quantification uniforme : chaque valeur devient le centre de son intervalle.

    Exemple de l'énoncé : 4 niveaux sur [0, 255] -> 32, 96, 160, 224.
    """
    if not 1 <= niveaux <= dynamique:
        raise ValueError(f"Le nombre de niveaux doit être entre 1 et {dynamique}")
    pas = dynamique / niveaux
    indice = np.minimum((valeurs / pas).astype(int), niveaux - 1)
    return ((indice + 0.5) * pas).astype(np.uint8)


def nombre_couleurs(image):
    """Nombre de couleurs (ou de niveaux) distinctes réellement présentes."""
    if image.ndim == 2:
        return len(np.unique(image))
    p = image.astype(np.uint32)
    return len(np.unique((p[:, :, 0] << 16) | (p[:, :, 1] << 8) | p[:, :, 2]))


def _bilan(image, quantifiee, unite="Couleurs distinctes"):
    print(f"{unite} : {nombre_couleurs(image)} -> {nombre_couleurs(quantifiee)}"
          f"   |   erreur moyenne = {erreur_moyenne(image, quantifiee):.2f}")


def quantifier_gris(image, niveaux=8, afficher=True):
    """Quantifie une image en niveaux de gris (une image couleur est d'abord convertie)."""
    gris = _en_uint8(image)
    if gris.ndim == 3:
        gris = cv2.cvtColor(_en_rgb(gris), cv2.COLOR_RGB2GRAY)
    res = _quantifier(gris, niveaux)
    if afficher:
        _afficher_grille([gris, res], ["Originale", f"Quantifiée : {niveaux} niveaux"], colonnes=2,
                         titre="Quantification en niveaux de gris", cote=4)
        _bilan(gris, res, "Niveaux distincts")
    return res


def quantifier_canal(image, canal=0, niveaux=12, espace="HSV", afficher=True):
    """Quantifie une seule composante de l'espace choisi, puis reconstruit l'image RGB."""
    original, conv = _en_rgb(image), convertir(image, espace)
    nom, description, maximum = CANAUX[espace][canal]
    avant = conv[:, :, canal].copy()
    quantifie = conv.copy()
    quantifie[:, :, canal] = _quantifier(avant, niveaux, maximum + 1)
    res = reconvertir(quantifie, espace)
    if afficher:
        cmap = "hsv" if nom == "H" else None    # la teinte est plus parlante en couleurs
        _afficher_grille([original, _canal_gris(avant, maximum), _canal_gris(quantifie[:, :, canal], maximum), res],
                         ["Originale", f"{nom} avant", f"{nom} après : {niveaux} niveaux", "Image reconstruite"],
                         titre=f"Quantification de {nom} ({description}), espace {espace}",
                         cmaps=[None, cmap, cmap, None])
        _bilan(original, res)
    return res


def quantifier_rgb(image, niveaux_R=6, niveaux_G=6, niveaux_B=6, afficher=True):
    """Quantifie chaque canal R, G, B : au plus niveaux_R x niveaux_G x niveaux_B couleurs."""
    original = _en_rgb(image)
    res = np.dstack([_quantifier(original[:, :, i], n) for i, n in enumerate((niveaux_R, niveaux_G, niveaux_B))])
    if afficher:
        total = niveaux_R * niveaux_G * niveaux_B
        _afficher_grille([original, res],
                         ["Originale", f"{niveaux_R} x {niveaux_G} x {niveaux_B} = {total} couleurs au plus"],
                         colonnes=2, titre="Quantification RGB", cote=4)
        _bilan(original, res)
    return res


def quantifier_hsv_hsl(image, niveaux_h=12, niveaux_s=4, niveaux_v=4, espace="HSV", afficher=True):
    """Quantifie H, S et V (ou L) puis revient en RGB. En HSL, niveaux_v s'applique à L."""
    if espace not in ("HSV", "HSL"):
        raise ValueError("espace doit être 'HSV' ou 'HSL'")
    original, conv = _en_rgb(image), convertir(image, espace)
    quantifie = np.dstack([_quantifier(conv[:, :, i], n, CANAUX[espace][i][2] + 1)
                           for i, n in enumerate((niveaux_h, niveaux_s, niveaux_v))])
    res = reconvertir(quantifie, espace)
    if afficher:
        total = niveaux_h * niveaux_s * niveaux_v
        _afficher_grille([original, res],
                         ["Originale", f"{niveaux_h} x {niveaux_s} x {niveaux_v} = {total} couleurs au plus"],
                         colonnes=2, titre=f"Quantification {espace}", cote=4)
        _bilan(original, res)
    return res

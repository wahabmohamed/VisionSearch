"""II.a.c — Conversions manuelles entre espaces de couleurs, comparées à OpenCV.

Toutes les fonctions reçoivent et rendent du uint8, avec le même codage qu'OpenCV
(H sur [0, 179], L* sur [0, 255], a*, b*, Cb et Cr centrés sur 128) pour être comparables.
Ordre des canaux : celui du nom de l'espace (H, S, L et Y, Cb, Cr).
"""

import cv2
import numpy as np

from seance2.outils import (_afficher_grille, _amplifier, _en_rgb, erreur_moyenne, image_difference)

POIDS_GRIS = {
    "moyenne": (1 / 3, 1 / 3, 1 / 3),
    "BT601": (0.299, 0.587, 0.114),
    "BT709": (0.2126, 0.7152, 0.0722),
}


def _vers_uint8(x):
    """Arrondi, bornage dans [0, 255], conversion en uint8 (astype seul tronquerait)."""
    return np.clip(np.rint(x), 0, 255).astype(np.uint8)


def _canaux(image):
    """Sépare les canaux en float64 (évite les débordements du uint8)."""
    return [image[:, :, i].astype(np.float64) for i in range(image.shape[2])]


# --- i. Couleur -> niveaux de gris ------------------------------------------------

def conversion_manuelle_rgb2gray(image, methode="moyenne"):
    """Convertit une image RGB en niveaux de gris : 'moyenne', 'BT601' ou 'BT709'."""
    if methode not in POIDS_GRIS:
        raise ValueError(f"Méthode inconnue : {methode}. Choix : {list(POIDS_GRIS)}")
    r, g, b = _canaux(_en_rgb(image))
    pr, pg, pb = POIDS_GRIS[methode]
    return _vers_uint8(pr * r + pg * g + pb * b)


def comparer_conversion_gris(image):
    """Compare les 3 conversions manuelles à OpenCV : images, différences et erreurs moyennes."""
    image = _en_rgb(image)
    # L'image est en RGB (Pillow) : on utilise RGB2GRAY. Pour une image lue par OpenCV : BGR2GRAY.
    ref = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
    manuelles = {m: conversion_manuelle_rgb2gray(image, m) for m in POIDS_GRIS}
    diffs = {m: image_difference(g, ref) for m, g in manuelles.items()}
    erreurs = {m: float(d.mean()) for m, d in diffs.items()}

    _afficher_grille(
        [image, *manuelles.values(), ref, None, *[_amplifier(d) for d in diffs.values()], None],
        ["Originale", *manuelles, "OpenCV", "",
         *[f"|{m} - OpenCV| x10\nerreur moyenne = {erreurs[m]:.3f}" for m in diffs], ""],
        colonnes=5, titre="Conversion en niveaux de gris", cmaps=[None] * 6 + ["inferno"] * 3 + [None])
    print("Erreur moyenne par rapport à OpenCV (sur 255) :")
    for m, err in erreurs.items():
        print(f"  {m:<8} : {err:.3f}  (écart maximal : {diffs[m].max()})")
    return erreurs


# --- ii. Espace 1 -> espace 2 -----------------------------------------------------

def _teinte(r, g, b, maxi, delta):
    """Teinte en degrés [0, 360[ (commune à HSV et HSL) ; 0 pour les gris."""
    d = np.where(delta == 0, 1, delta)
    h = np.where(maxi == r, (g - b) / d, np.where(maxi == g, 2 + (b - r) / d, 4 + (r - g) / d))
    return np.where(delta == 0, 0, (60 * h) % 360)


def _depuis_teinte(h, c, m):
    """Reconstruit R, G, B (dans [0, 1]) depuis la teinte (degrés), le chroma c et le minimum m."""
    canaux = []
    for n in (0, 4, 2):   # décalage de R, G, B sur le cercle des teintes
        k = (n + h / 60) % 6
        canaux.append(m + c * np.clip(np.abs(k - 3) - 1, 0, 1))
    return _vers_uint8(np.dstack(canaux) * 255)


def _coder_teinte(h):
    """Degrés -> codage OpenCV sur 8 bits : H / 2, dans [0, 179]."""
    return np.rint(h / 2) % 180


def conversion_manuelle_RGB2HSV(image):
    r, g, b = [c / 255 for c in _canaux(_en_rgb(image))]
    v = np.maximum(np.maximum(r, g), b)
    delta = v - np.minimum(np.minimum(r, g), b)
    s = np.where(v == 0, 0, delta / np.where(v == 0, 1, v))
    return _vers_uint8(np.dstack([_coder_teinte(_teinte(r, g, b, v, delta)), s * 255, v * 255]))


def conversion_manuelle_HSV2RGB(image):
    h, s, v = _canaux(image)
    s, v = s / 255, v / 255
    c = v * s
    return _depuis_teinte(h * 2, c, v - c)


def conversion_manuelle_RGB2HSL(image):
    r, g, b = [c / 255 for c in _canaux(_en_rgb(image))]
    maxi, mini = np.maximum(np.maximum(r, g), b), np.minimum(np.minimum(r, g), b)
    delta, l = maxi - mini, (maxi + mini) / 2
    denom = 1 - np.abs(2 * l - 1)
    s = np.where(delta == 0, 0, delta / np.where(denom <= 0, 1, denom))
    return _vers_uint8(np.dstack([_coder_teinte(_teinte(r, g, b, maxi, delta)), s * 255, l * 255]))


def conversion_manuelle_HSL2RGB(image):
    h, s, l = _canaux(image)
    s, l = s / 255, l / 255
    c = (1 - np.abs(2 * l - 1)) * s
    return _depuis_teinte(h * 2, c, l - c / 2)


def conversion_manuelle_RGB2YCbCr(image):
    r, g, b = _canaux(_en_rgb(image))
    y = 0.299 * r + 0.587 * g + 0.114 * b
    return _vers_uint8(np.dstack([y, (b - y) * 0.564 + 128, (r - y) * 0.713 + 128]))


def conversion_manuelle_YCbCr2RGB(image):
    y, cb, cr = _canaux(image)
    cb, cr = cb - 128, cr - 128
    return _vers_uint8(np.dstack([y + 1.403 * cr, y - 0.714 * cr - 0.344 * cb, y + 1.773 * cb]))


# sRGB linéaire -> CIE XYZ, blanc de référence D65
M_XYZ = np.array([[0.412453, 0.357580, 0.180423],
                  [0.212671, 0.715160, 0.072169],
                  [0.019334, 0.119193, 0.950227]])
BLANC_D65 = np.array([0.950456, 1.0, 1.088754])


def conversion_manuelle_RGB2Lab(image):
    """RGB -> (linéarisation gamma) -> XYZ -> L*a*b*."""
    rgb = _en_rgb(image) / 255.0
    lin = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    t = lin @ M_XYZ.T / BLANC_D65
    f = np.where(t > 0.008856, np.cbrt(t), 7.787 * t + 16 / 116)
    L = 116 * f[:, :, 1] - 16
    a = 500 * (f[:, :, 0] - f[:, :, 1])
    b = 200 * (f[:, :, 1] - f[:, :, 2])
    return _vers_uint8(np.dstack([L * 255 / 100, a + 128, b + 128]))


def conversion_manuelle_Lab2RGB(image):
    L, a, b = _canaux(image)
    fy = (L * 100 / 255 + 16) / 116
    f = np.dstack([fy + (a - 128) / 500, fy, fy - (b - 128) / 200])
    t = np.where(f > 0.206893, f ** 3, (f - 16 / 116) / 7.787)
    lin = np.clip((t * BLANC_D65) @ np.linalg.inv(M_XYZ).T, 0, 1)
    return _vers_uint8(255 * np.where(lin <= 0.0031308, 12.92 * lin, 1.055 * lin ** (1 / 2.4) - 0.055))


def conversion_manuelle_RGB2CMYK(image):
    """Formule simple, sans profil d'encre. Pas d'équivalent dans cv2.cvtColor."""
    r, g, b = [c / 255 for c in _canaux(_en_rgb(image))]
    blanc = np.maximum(np.maximum(r, g), b)          # = 1 - K
    d = np.where(blanc == 0, 1, blanc)
    encres = [np.where(blanc == 0, 0, (blanc - c) / d) for c in (r, g, b)]
    return _vers_uint8(np.dstack([*encres, 1 - blanc]) * 255)


def conversion_manuelle_CMYK2RGB(image):
    c, m, j, k = [x / 255 for x in _canaux(image)]
    return _vers_uint8(np.dstack([(1 - x) * (1 - k) for x in (c, m, j)]) * 255)


def conversion_manuelle_RGB2I1I2I3(image):
    """Espace d'Ohta : I1 = intensité, I2 et I3 = oppositions de couleurs (centrées sur 128)."""
    r, g, b = _canaux(_en_rgb(image))
    return _vers_uint8(np.dstack([(r + g + b) / 3, (r - b) / 2 + 128, (2 * g - r - b) / 4 + 128]))


def conversion_manuelle_I1I2I32RGB(image):
    i1, i2, i3 = _canaux(image)
    i2, i3 = i2 - 128, i3 - 128
    return _vers_uint8(np.dstack([i1 + i2 - 2 / 3 * i3, i1 + 4 / 3 * i3, i1 - i2 - 2 / 3 * i3]))


_HSL_HLS = [0, 2, 1]       # OpenCV range HSL en H, L, S...
_YCBCR_YCRCB = [0, 2, 1]   # ... et YCbCr en Y, Cr, Cb : même permutation dans les deux sens

# nom : (fonction manuelle, équivalent OpenCV)
CONVERSIONS = {
    "RGB2HSV": (conversion_manuelle_RGB2HSV, lambda x: cv2.cvtColor(x, cv2.COLOR_RGB2HSV)),
    "HSV2RGB": (conversion_manuelle_HSV2RGB, lambda x: cv2.cvtColor(x, cv2.COLOR_HSV2RGB)),
    "RGB2HSL": (conversion_manuelle_RGB2HSL, lambda x: cv2.cvtColor(x, cv2.COLOR_RGB2HLS)[:, :, _HSL_HLS]),
    "HSL2RGB": (conversion_manuelle_HSL2RGB,
                lambda x: cv2.cvtColor(x[:, :, _HSL_HLS].copy(), cv2.COLOR_HLS2RGB)),
    "RGB2YCbCr": (conversion_manuelle_RGB2YCbCr,
                  lambda x: cv2.cvtColor(x, cv2.COLOR_RGB2YCrCb)[:, :, _YCBCR_YCRCB]),
    "YCbCr2RGB": (conversion_manuelle_YCbCr2RGB,
                  lambda x: cv2.cvtColor(x[:, :, _YCBCR_YCRCB].copy(), cv2.COLOR_YCrCb2RGB)),
    "RGB2Lab": (conversion_manuelle_RGB2Lab, lambda x: cv2.cvtColor(x, cv2.COLOR_RGB2LAB)),
    "Lab2RGB": (conversion_manuelle_Lab2RGB, lambda x: cv2.cvtColor(x, cv2.COLOR_LAB2RGB)),
}


def comparer_conversion(image, conversion="RGB2HSV"):
    """Compare une conversion manuelle à OpenCV : images, différence (x10) et erreur par canal.

    `image` est toujours en RGB ; pour X2RGB, elle est d'abord convertie en X par OpenCV.
    """
    image = _en_rgb(image)
    manuelle, opencv = CONVERSIONS[conversion]
    source, cible = conversion.split("2")
    entree = image if source == "RGB" else CONVERSIONS[f"RGB2{source}"][1](image)
    res, ref = manuelle(entree), opencv(entree)

    diff = image_difference(res, ref)
    if cible in ("HSV", "HSL"):   # la teinte est circulaire : 179 et 0 sont voisins
        diff[:, :, 0] = np.minimum(diff[:, :, 0], 180 - diff[:, :, 0])
    erreur = float(diff.mean())
    _afficher_grille([image, res, ref, _amplifier(diff)],
                     ["Originale (RGB)", f"Manuelle ({cible})", f"OpenCV ({cible})",
                      f"Différence x10\nerreur moyenne = {erreur:.3f}"],
                     titre=f"{source} → {cible} : conversion manuelle et OpenCV")
    print(f"{source} -> {cible} : erreur moyenne = {erreur:.4f}, écart maximal = {diff.max()}")
    print("  par canal :", ", ".join(f"{diff[:, :, i].mean():.4f}" for i in range(diff.shape[2])))
    return erreur


def erreur_aller_retour(image, espace="HSV"):
    """Perte due à l'arrondi en uint8 : RGB -> espace -> RGB avec nos fonctions."""
    fonctions = {"HSV": (conversion_manuelle_RGB2HSV, conversion_manuelle_HSV2RGB),
                 "HSL": (conversion_manuelle_RGB2HSL, conversion_manuelle_HSL2RGB),
                 "YCbCr": (conversion_manuelle_RGB2YCbCr, conversion_manuelle_YCbCr2RGB),
                 "Lab": (conversion_manuelle_RGB2Lab, conversion_manuelle_Lab2RGB),
                 "CMYK": (conversion_manuelle_RGB2CMYK, conversion_manuelle_CMYK2RGB),
                 "I1I2I3": (conversion_manuelle_RGB2I1I2I3, conversion_manuelle_I1I2I32RGB)}
    aller, retour = fonctions[espace]
    image = _en_rgb(image)
    return erreur_moyenne(image, retour(aller(image)))

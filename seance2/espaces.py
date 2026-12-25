"""II.a.b — Introduction aux espaces de couleurs."""

import cv2
import numpy as np

from seance2.conversions import (CONVERSIONS, conversion_manuelle_CMYK2RGB, conversion_manuelle_I1I2I32RGB,
                                 conversion_manuelle_RGB2CMYK, conversion_manuelle_RGB2I1I2I3)
from seance2.outils import _afficher_grille, _en_rgb

# Canaux de chaque espace : (symbole, description, valeur maximale en uint8)
CANAUX = {
    "RGB": [("R", "la composante rouge", 255), ("G", "la composante verte", 255), ("B", "la composante bleue", 255)],
    "HSV": [("H", "la teinte", 179), ("S", "la saturation", 255), ("V", "la valeur (luminosité)", 255)],
    "HSL": [("H", "la teinte", 179), ("S", "la saturation", 255), ("L", "la luminosité", 255)],
    "Lab": [("L*", "la clarté", 255), ("a*", "l'axe vert → rouge", 255), ("b*", "l'axe bleu → jaune", 255)],
    "YCbCr": [("Y", "la luminance", 255), ("Cb", "la chrominance bleue", 255), ("Cr", "la chrominance rouge", 255)],
    "I1I2I3": [("I1", "l'intensité", 255), ("I2", "l'opposition rouge - bleu", 255),
               ("I3", "l'opposition vert - magenta", 255)],
    "CMYK": [("C", "le cyan", 255), ("M", "le magenta", 255), ("Y", "le jaune", 255), ("K", "le noir", 255)],
}
ESPACES = list(CANAUX)
ESPACES_3D = [e for e in ESPACES if len(CANAUX[e]) == 3]

_SANS_OPENCV = {"CMYK": (conversion_manuelle_RGB2CMYK, conversion_manuelle_CMYK2RGB),
                "I1I2I3": (conversion_manuelle_RGB2I1I2I3, conversion_manuelle_I1I2I32RGB)}


def convertir(image, espace):
    """RGB -> espace (uint8). OpenCV quand la conversion existe, sinon notre fonction manuelle."""
    if espace not in CANAUX:
        raise ValueError(f"Espace inconnu : {espace}. Choix : {ESPACES}")
    image = _en_rgb(image)
    if espace == "RGB":
        return image
    if espace in _SANS_OPENCV:
        return _SANS_OPENCV[espace][0](image)
    return CONVERSIONS[f"RGB2{espace}"][1](image)


def reconvertir(image, espace):
    """espace -> RGB (inverse de convertir)."""
    if espace == "RGB":
        return image
    if espace in _SANS_OPENCV:
        return _SANS_OPENCV[espace][1](image)
    return CONVERSIONS[f"{espace}2RGB"][1](image)


def lister_espaces_couleurs():
    """Affiche et retourne la fiche de chaque espace de couleurs."""
    cles = ("Espace", "Composantes", "Intervalle théorique", "Codage OpenCV uint8", "Avantages / usages",
            "Inconvénients / limites", "Origine")
    fiches = [dict(zip(cles, f)) for f in [
        ("RGB", "R, G, B", "0 à 255 (ou 0 à 1)", "0-255 (ordre BGR par défaut)",
         "Affichage sur écran, capteurs, stockage des fichiers",
         "Canaux très corrélés, sensible à l'éclairage, non perceptuellement uniforme", "sRGB : HP et Microsoft, norme IEC 61966-2-1"),
        ("HSV", "H (teinte), S (saturation), V (valeur)", "H 0-360°, S 0-1, V 0-1", "H 0-179, S et V 0-255",
         "Sépare la teinte de la luminosité : segmentation, sélection et histogrammes de couleurs",
         "H circulaire et instable pour les gris et les pixels sombres, non perceptuellement uniforme", "A. R. Smith, 1978"),
        ("HSL", "H (teinte), S (saturation), L (luminosité)", "H 0-360°, S 0-1, L 0-1", "H 0-179, L et S 0-255 (ordre HLS)",
         "Choix de couleurs (CSS, design) : blanc à L = 1, noir à L = 0",
         "Mêmes limites que HSV ; S peu fiable près du blanc et du noir", "Joblove et Greenberg, 1978"),
        ("Lab", "L* (clarté), a* (vert-rouge), b* (bleu-jaune)", "L* 0-100, a* et b* environ -128 à 127",
         "L* x 255/100, a* + 128, b* + 128",
         "Approximativement uniforme pour la perception : une distance correspond à un écart de couleur vu",
         "Conversion non linéaire et plus coûteuse, dépend du blanc de référence", "CIE, 1976"),
        ("YCbCr", "Y (luminance), Cb, Cr (chrominances)", "Y 0-255, Cb et Cr centrés sur 128",
         "0-255 (ordre Y, Cr, Cb)", "Compression JPEG et vidéo : la chrominance peut être sous-échantillonnée",
         "Non perceptuellement uniforme ; plusieurs variantes (BT.601, BT.709, plage réduite 16-235)", "UIT-R BT.601"),
        ("CMYK", "C, M, Y, K (cyan, magenta, jaune, noir)", "0 à 100 %", "Absent de cv2.cvtColor",
         "Impression (synthèse soustractive)",
         "Dépend des encres et du papier (profil ICC), gamme plus réduite que le RGB, conversion non unique", "Imprimerie ; ISO 12647"),
        ("I1I2I3", "I1 (intensité), I2 (R-B), I3 (2G-R-B)", "I1 0-255, I2 et I3 -127,5 à 127,5", "Absent de cv2.cvtColor",
         "Composantes presque décorrélées : segmentation, analyse d'images",
         "Peu connu, non perceptuellement uniforme", "Ohta, Kanade et Sakai, 1980"),
        ("XYZ", "X, Y (luminance), Z", "Positives, Y de 0 à 1 (ou 0 à 100)", "0-255",
         "Référence colorimétrique : passage obligé entre deux espaces",
         "Peu intuitif, non perceptuellement uniforme", "CIE, 1931"),
        ("Niveaux de gris", "I (intensité)", "0 à 255", "0-255",
         "Contours, textures, formes : un seul canal, donc calculs plus rapides",
         "Perte définitive de la couleur", "Pondérations UIT-R BT.601 / BT.709"),
    ]]
    for f in fiches:
        print(f"\n=== {f['Espace']} ===")
        for cle in cles[1:]:
            print(f"  {cle:<24}: {f[cle]}")
    return fiches


def lister_conversion_espaces():
    """Affiche et retourne les conversions possibles, avec la constante OpenCV et les précautions."""
    lignes = [
        ("BGR → RGB", "COLOR_BGR2RGB", "Aucune perte : simple permutation. Indispensable après cv2.imread."),
        ("RGB → Gris", "COLOR_RGB2GRAY", "Irréversible. Avec une image BGR, utiliser COLOR_BGR2GRAY."),
        ("Gris → RGB", "COLOR_GRAY2RGB", "Recopie le gris sur 3 canaux : la couleur n'est pas retrouvée."),
        ("RGB → HSV", "COLOR_RGB2HSV", "En uint8, H est divisé par 2 (0-179) : pas de 2°. H vaut 0 pour les gris."),
        ("HSV → RGB", "COLOR_HSV2RGB", "Garder H dans 0-179 en uint8."),
        ("RGB → HSL", "COLOR_RGB2HLS", "Ordre des canaux H, L, S (et non H, S, L)."),
        ("HSL → RGB", "COLOR_HLS2RGB", "Même ordre H, L, S à l'entrée."),
        ("RGB → Lab", "COLOR_RGB2LAB", "En uint8, L* est étalé sur 0-255 et a*, b* décalés de 128. En float32, entrée dans [0, 1]."),
        ("Lab → RGB", "COLOR_LAB2RGB", "Les couleurs hors de la gamme sRGB sont tronquées."),
        ("RGB → YCbCr", "COLOR_RGB2YCrCb", "Ordre Y, Cr, Cb. Arrondi en uint8 : aller-retour pas exact."),
        ("YCbCr → RGB", "COLOR_YCrCb2RGB", "Même ordre Y, Cr, Cb à l'entrée."),
        ("RGB → XYZ", "COLOR_RGB2XYZ", "OpenCV ne linéarise pas le gamma ; Z peut être tronqué à 255."),
        ("XYZ → RGB", "COLOR_XYZ2RGB", "Bornage des valeurs hors gamme."),
        ("RGB → Luv", "COLOR_RGB2LUV", "Plages différentes pour u et v : remises à l'échelle en uint8."),
        ("RGB → YUV", "COLOR_RGB2YUV", "Proche de YCbCr, avec d'autres coefficients."),
    ]
    res = []
    for nom, constante, precaution in lignes:
        if not hasattr(cv2, constante):
            raise AttributeError(f"cv2.{constante} n'existe pas dans OpenCV {cv2.__version__}")
        res.append({"Conversion": nom, "Fonction OpenCV": f"cv2.{constante}", "Précautions": precaution})
    res.append({"Conversion": "HSV → Lab", "Fonction OpenCV": "cv2.COLOR_HSV2RGB puis cv2.COLOR_RGB2LAB",
                "Précautions": "Pas de conversion directe : on passe par RGB, les arrondis s'ajoutent."})
    for r in res:
        print(f"{r['Conversion']:<13} {r['Fonction OpenCV']:<43} {r['Précautions']}")
    return res


def Lister_autres_espaces():
    """Affiche et retourne des espaces de couleurs absents de cv2.cvtColor."""
    autres = [
        ("CMYK", "Impression en quadrichromie"),
        ("I1I2I3 (Ohta)", "Segmentation et analyse d'images"),
        ("HSI", "Teinte, saturation, intensité = (R+G+B)/3"),
        ("HWB", "Teinte, blancheur, noirceur : sélecteurs de couleurs, CSS"),
        ("LCh", "Forme cylindrique de Lab : clarté, chroma, teinte"),
        ("Oklab / OKLCh", "Alternative récente à Lab, plus régulière pour les bleus (CSS)"),
        ("YIQ", "Ancienne télévision analogique NTSC"),
        ("YCoCg", "Compression vidéo, conversion rapide"),
        ("LMS", "Réponse des trois types de cônes de l'œil"),
        ("Adobe RGB", "Photographie : gamme plus large que sRGB"),
        ("Display P3", "Écrans Apple, cinéma numérique"),
        ("ProPhoto RGB", "Retouche photo à très large gamme"),
    ]
    print("Espaces sans fonction dans cv2.cvtColor :")
    for nom, usage in autres:
        print(f"  - {nom:<15} {usage}")
    return [{"Espace": n, "Usage": u} for n, u in autres]


def affichage_image_diff_espaces(image):
    """Montre l'image dans plusieurs espaces côte à côte.

    Les canaux de chaque espace sont affichés comme s'ils étaient R, G, B : les couleurs sont donc
    artificielles. Pour CMYK, seuls C, M et Y sont affichés.
    """
    image = _en_rgb(image)
    images = [convertir(image, e)[:, :, :3] for e in ESPACES] + [cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)]
    titres = ["Original RGB"] + [e if e != "CMYK" else "CMYK (canaux C, M, Y)" for e in ESPACES[1:]]
    _afficher_grille(images, titres + ["Niveaux de gris"], titre="Une image dans plusieurs espaces de couleurs")

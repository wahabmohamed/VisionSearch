"""II.a.a — Chargement et inspection de base : Pillow et OpenCV."""

import cv2
import numpy as np
from PIL import Image

from seance2.outils import _afficher_grille, _en_rgb

# La base contient une image de 108 Mpx : on relève la limite de sécurité de Pillow
Image.MAX_IMAGE_PIXELS = 200_000_000


def charger_image_pillow(chemin):
    """Charge une image avec Pillow. Canaux dans l'ordre R, G, B (et A s'il existe)."""
    with Image.open(chemin) as img:
        if img.mode == "P":   # image à palette : sans conversion, on lirait des indices et non des couleurs
            img = img.convert("RGBA" if "transparency" in img.info else "RGB")
        return np.array(img)


def charger_image_cv2(chemin):
    """Charge une image avec OpenCV. Canaux dans l'ordre B, G, R (transparence ignorée).

    Équivalent de cv2.imread(chemin), mais accepte les accents dans le chemin sous Windows.
    """
    img = cv2.imdecode(np.fromfile(chemin, dtype=np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError(f"OpenCV ne peut pas lire {chemin}")
    return img


def comparer_pillow_cv2(chemin):
    """Affiche l'image lue par Pillow, par OpenCV (brute), puis par OpenCV après correction BGR -> RGB."""
    pil = charger_image_pillow(chemin)
    bgr = charger_image_cv2(chemin)
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    _afficher_grille([_en_rgb(pil), bgr, rgb],
                     ["Pillow (RGB)", "OpenCV brut (BGR)", "OpenCV + COLOR_BGR2RGB"],
                     colonnes=3, titre="Pillow et OpenCV", cote=4)
    if pil.shape[:2] != bgr.shape[:2]:
        print("Dimensions différentes : OpenCV applique la rotation EXIF, Pillow ne le fait pas.")
        print(f"  Pillow : {pil.shape[:2]}   OpenCV : {bgr.shape[:2]}")
    elif pil.ndim == 3 and pil.shape[2] == 3:
        ecart = lambda x: np.abs(pil.astype(int) - x.astype(int)).mean()
        print(f"Écart moyen Pillow / OpenCV brut (BGR)      : {ecart(bgr):.2f}")
        print(f"Écart moyen Pillow / OpenCV corrigé (RGB)   : {ecart(rgb):.2f}")
    return pil, bgr


def informations_image(image):
    """Affiche et retourne les dimensions, le type de données et les valeurs extrêmes."""
    h, l = image.shape[:2]
    infos = {"hauteur": h, "largeur": l, "canaux": 1 if image.ndim == 2 else image.shape[2],
             "type": str(image.dtype), "min": image.min().item(), "max": image.max().item(),
             "memoire_ko": image.nbytes / 1024}
    print(f"Dimensions : {h} x {l} (hauteur x largeur), {infos['canaux']} canal/canaux")
    print(f"Type       : {infos['type']}")
    print(f"Valeurs    : min = {infos['min']}, max = {infos['max']}")
    print(f"En mémoire : {infos['memoire_ko']:.0f} Ko")
    return infos


def type_image(image):
    """Identifie la nature de l'image : binaire, niveaux de gris, couleur, transparence, multi-canaux."""
    canaux = 1 if image.ndim == 2 else image.shape[2]
    if canaux == 1:
        # {0, 1} selon l'énoncé ; on accepte aussi {0, 255}, codage usuel d'un masque sur 8 bits
        valeurs = set(np.unique(image).tolist())
        nature = "Image binaire" if valeurs <= {0, 1} or valeurs <= {0, 255} else "Image en niveaux de gris"
    elif canaux == 3:
        nature = "Image couleur (RGB ou BGR)"
    elif canaux == 4:
        nature = "Image avec transparence (RGBA)"
    else:
        nature = f"Image multi-canaux ({canaux} canaux)"
    print(f"Nature     : {nature}")
    return nature

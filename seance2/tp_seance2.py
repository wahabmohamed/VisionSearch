"""
Mini-moteur de recherche d'images basé sur le contenu — Séance 2
Représentation numérique, espaces de couleurs, quantification, formats et compression.

Ce fichier regroupe toutes les fonctions de l'énoncé ; le code est rangé par partie :
    chargement.py      a.a  Pillow / OpenCV, propriétés, type d'image
    espaces.py         a.b  fiches des espaces de couleurs, convertir()
    conversions.py     a.c  conversions manuelles et comparaison avec OpenCV
    canaux.py          a.d  visualisation des canaux, images multi-canaux
    quantification.py  a.e  quantification uniforme (gris, canal, RGB, HSV/HSL)
    nuages3d.py        a.f  nuages de points 3D
    tableau_bord.py    a.g  tableau de bord colorimétrique
    formats.py         b    formats, compression, métadonnées EXIF

Convention : toutes les fonctions reçoivent une image RGB (chargée avec Pillow).
Dépendances : numpy, matplotlib, pillow, opencv-python, plotly.
"""

from seance2.canaux import *            # noqa: F401,F403
from seance2.chargement import *        # noqa: F401,F403
from seance2.conversions import *       # noqa: F401,F403
from seance2.espaces import *           # noqa: F401,F403
from seance2.formats import *           # noqa: F401,F403
from seance2.nuages3d import *          # noqa: F401,F403
from seance2.outils import erreur_moyenne, image_difference   # noqa: F401
from seance2.quantification import *    # noqa: F401,F403
from seance2.tableau_bord import *      # noqa: F401,F403

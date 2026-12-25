"""II.a.g — Tableau de bord de visualisation et d'analyse colorimétrique."""

import matplotlib.pyplot as plt
import numpy as np

from seance2.espaces import convertir
from seance2.nuages3d import _points, _tracer_nuage
from seance2.outils import _en_rgb, erreur_moyenne
from seance2.quantification import nombre_couleurs, quantifier_rgb


def tableau_de_bord(image, niveaux_R=6, niveaux_G=6, niveaux_B=6, espaces=("HSV", "Lab", "YCbCr"),
                    espace_3d="RGB", max_points=8000):
    """Une ligne pour l'originale, une ligne pour la version quantifiée :
    l'image, ses représentations dans plusieurs espaces, et son nuage de points."""
    original = _en_rgb(image)
    quantifiee = quantifier_rgb(original, niveaux_R, niveaux_G, niveaux_B, afficher=False)
    colonnes = len(espaces) + 2
    fig = plt.figure(figsize=(3.1 * colonnes + 0.8, 7), layout="constrained")
    grille = fig.add_gridspec(2, colonnes, width_ratios=[1] * (colonnes - 1) + [1.35])
    for ligne, (img, nom) in enumerate([(original, "Originale"), (quantifiee, "Quantifiée")]):
        ax = fig.add_subplot(grille[ligne, 0])
        ax.imshow(img)
        ax.set_title(f"{nom}\n{nombre_couleurs(img)} couleurs", fontsize=10, fontweight="bold")
        ax.axis("off")
        for j, espace in enumerate(espaces, 1):
            ax = fig.add_subplot(grille[ligne, j])
            ax.imshow(convertir(img, espace)[:, :, :3])
            ax.set_title(f"{espace}\n(couleurs artificielles)", fontsize=9)
            ax.axis("off")
        coords, couleurs = _points(img, espace_3d)
        if len(coords) > max_points:
            choix = np.random.default_rng(0).choice(len(coords), max_points, replace=False)
            coords, couleurs = coords[choix], couleurs[choix]
        _tracer_nuage(fig.add_subplot(grille[ligne, -1], projection="3d"), coords, couleurs, espace_3d,
                      f"Nuage {espace_3d}", 2 if ligne == 0 else 10)
    fig.suptitle("Tableau de bord colorimétrique", fontsize=13, fontweight="bold")
    plt.show()
    erreur = erreur_moyenne(original, quantifiee)
    print(f"Quantification {niveaux_R} x {niveaux_G} x {niveaux_B} : {nombre_couleurs(original)} -> "
          f"{nombre_couleurs(quantifiee)} couleurs, erreur moyenne = {erreur:.2f}")
    return quantifiee

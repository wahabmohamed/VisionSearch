"""II.a.f — Visualisation 3D des couleurs. Chaque point est un pixel, dessiné dans sa vraie couleur RGB."""

import matplotlib.pyplot as plt
import numpy as np
import plotly.graph_objects as go

from seance2.espaces import CANAUX, ESPACES_3D, convertir
from seance2.outils import _en_rgb
from seance2.quantification import nombre_couleurs, quantifier_rgb


def _points(image, espace):
    """(coordonnées dans l'espace, couleurs RGB dans [0, 1]) pour chaque pixel."""
    if espace not in ESPACES_3D:
        raise ValueError(f"Visualisation 3D possible pour : {ESPACES_3D}")
    rgb = _en_rgb(image)
    return convertir(rgb, espace).reshape(-1, 3), rgb.reshape(-1, 3) / 255


def _tracer_nuage(ax, coords, couleurs, espace, titre, taille=2):
    ax.scatter(coords[:, 0], coords[:, 1], coords[:, 2], c=couleurs, s=taille, depthshade=False, linewidths=0)
    for fixer_nom, fixer_lim, (nom, _, maximum) in zip(
            (ax.set_xlabel, ax.set_ylabel, ax.set_zlabel), (ax.set_xlim, ax.set_ylim, ax.set_zlim), CANAUX[espace]):
        fixer_nom(f"{nom} (0-{maximum})", fontsize=8)
        fixer_lim(0, maximum)
    ax.tick_params(labelsize=7)
    ax.set_title(titre, fontsize=10)


def _figure_nuage(image, coords, couleurs, espace, titre, taille):
    """Image à gauche, nuage de points à droite."""
    fig = plt.figure(figsize=(11, 5))
    ax = fig.add_subplot(1, 2, 1)
    ax.imshow(_en_rgb(image))
    ax.set_title("Image")
    ax.axis("off")
    _tracer_nuage(fig.add_subplot(1, 2, 2, projection="3d"), coords, couleurs, espace,
                  f"{titre}\n{len(coords)} points", taille)
    plt.show()
    print(f"{titre} : {len(coords)} points affichés")


def nuage_3d_espace(image, espace="HSV"):
    """Nuage complet : tous les pixels (lent pour une grande image)."""
    coords, couleurs = _points(image, espace)
    _figure_nuage(image, coords, couleurs, espace, f"Nuage complet, espace {espace}", 1)


def nuage_3d_espace_aleatoire(image, espace="HSV", taux=0.1):
    """Nuage échantillonné : une fraction `taux` des pixels, tirée au hasard sans remise."""
    if not 0 < taux <= 1:
        raise ValueError("taux doit être dans ]0, 1]")
    coords, couleurs = _points(image, espace)
    n = max(1, int(round(len(coords) * taux)))
    choix = np.random.default_rng(0).choice(len(coords), n, replace=False)   # graine fixe : reproductible
    _figure_nuage(image, coords[choix], couleurs[choix], espace,
                  f"Échantillonnage aléatoire ({taux:.0%}), espace {espace}", 3)


def nuage_3d_espace_uniforme(image, espace="HSV", pas=10):
    """Nuage échantillonné : un pixel tous les `pas` en ligne et en colonne."""
    if pas < 1:
        raise ValueError("pas doit être supérieur ou égal à 1")
    # On échantillonne avant la conversion : on ne convertit que les pixels utiles
    coords, couleurs = _points(_en_rgb(image)[::pas, ::pas], espace)
    _figure_nuage(image, coords, couleurs, espace, f"Échantillonnage uniforme (pas = {pas}), espace {espace}", 6)


def afficher_nuage_3D_interactif(image, espace="RGB", max_points=15000, afficher=True):
    """Nuage interactif Plotly (rotation, zoom, survol). Limité à max_points pour rester fluide."""
    coords, couleurs = _points(image, espace)
    if len(coords) > max_points:
        choix = np.random.default_rng(0).choice(len(coords), max_points, replace=False)
        coords, couleurs = coords[choix], couleurs[choix]
    rgb = np.rint(couleurs * 255).astype(int)
    noms = [n for n, _, _ in CANAUX[espace]]
    fig = go.Figure(go.Scatter3d(
        x=coords[:, 0], y=coords[:, 1], z=coords[:, 2], mode="markers",
        marker=dict(size=2.5, color=[f"rgb({r},{g},{b})" for r, g, b in rgb]),
        hovertemplate=f"{noms[0]} = %{{x}}<br>{noms[1]} = %{{y}}<br>{noms[2]} = %{{z}}<extra></extra>"))
    axe = lambda i: dict(title=noms[i], range=[0, CANAUX[espace][i][2]])
    fig.update_layout(scene=dict(xaxis=axe(0), yaxis=axe(1), zaxis=axe(2), aspectmode="cube"),
                      margin=dict(l=0, r=0, t=40, b=0), height=600,
                      title=f"Nuage 3D, espace {espace} ({len(coords)} points)")
    if afficher:
        fig.show()
    return fig


def nuage_3d_image_quantifiee(image, niveaux_R=6, niveaux_G=6, niveaux_B=6, espace="RGB"):
    """Nuage de l'image originale et nuage de l'image quantifiée, côte à côte."""
    original = _en_rgb(image)
    quantifiee = quantifier_rgb(original, niveaux_R, niveaux_G, niveaux_B, afficher=False)
    fig = plt.figure(figsize=(12, 5.5))
    for i, (img, nom, taille) in enumerate([(original, "Originale", 1), (quantifiee, "Quantifiée", 22)], 1):
        coords, couleurs = _points(img, espace)
        if i == 2:   # les pixels quantifiés se superposent : un point par couleur suffit
            _, uniques = np.unique(img.reshape(-1, 3), axis=0, return_index=True)
            coords, couleurs = coords[uniques], couleurs[uniques]
        _tracer_nuage(fig.add_subplot(1, 2, i, projection="3d"), coords, couleurs, espace,
                      f"{nom} : {nombre_couleurs(img)} couleurs", taille)
    fig.suptitle(f"Quantification {niveaux_R} x {niveaux_G} x {niveaux_B}, espace {espace}", fontweight="bold")
    plt.show()
    print(f"Couleurs distinctes : {nombre_couleurs(original)} -> {nombre_couleurs(quantifiee)}")
    return quantifiee

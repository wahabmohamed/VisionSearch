"""Outils internes partagés par les modules de la Séance 2 (affichage, préparation, erreurs)."""

import matplotlib.pyplot as plt
import numpy as np


def _en_uint8(image):
    """Ramène une image en uint8 : bool ou flottant dans [0, 1] -> x255 ; sinon arrondi et bornage."""
    image = np.asarray(image)
    if image.dtype == np.uint8:
        return image
    if image.dtype == bool:
        return image.astype(np.uint8) * 255
    if np.issubdtype(image.dtype, np.floating) and image.size and image.min() >= 0 and image.max() <= 1:
        image = image * 255.0
    elif image.dtype == np.uint16:
        image = image / 257.0   # 65535 -> 255
    return np.clip(np.rint(image), 0, 255).astype(np.uint8)


def _en_rgb(image):
    """Garantit une image RGB uint8 (H, L, 3). La transparence est posée sur un fond blanc."""
    image = _en_uint8(image)
    if image.ndim == 2:
        return np.dstack([image] * 3)
    if image.shape[2] == 1:
        return np.dstack([image[:, :, 0]] * 3)
    if image.shape[2] == 4:
        alpha = image[:, :, 3:4] / 255.0
        return np.rint(image[:, :, :3] * alpha + 255 * (1 - alpha)).astype(np.uint8)
    if image.shape[2] == 3:
        return image
    raise ValueError(f"Image à {image.shape[2]} canaux : choisir 3 canaux (voir afficher_reconstruction_RGB).")


def image_difference(image1, image2):
    """Valeur absolue de la différence, pixel par pixel (calcul en int16 : uint8 déborderait)."""
    return np.abs(image1.astype(np.int16) - image2.astype(np.int16)).astype(np.uint8)


def erreur_moyenne(image1, image2):
    """Erreur absolue moyenne (MAE) sur toute l'image, tous canaux confondus."""
    return float(image_difference(image1, image2).mean())


def _amplifier(difference, gain=10):
    """Rend visible une différence faible (affichage seulement, les erreurs sont calculées avant)."""
    return np.clip(difference.astype(np.int32) * gain, 0, 255).astype(np.uint8)


def _afficher_grille(images, titres, colonnes=4, titre="", cmaps=None, cote=3.0):
    """Affiche une liste d'images dans une grille. Une image 2D est en gris, sauf si cmaps[i] est fourni."""
    lignes = int(np.ceil(len(images) / colonnes))
    h, l = images[0].shape[:2]
    haut = cote * min(max(h / l, 0.5), 1.6)
    fig, axes = plt.subplots(lignes, colonnes, figsize=(cote * colonnes, (haut + 0.45) * lignes + 0.4),
                             squeeze=False, layout="constrained")
    for ax in axes.flat:
        ax.axis("off")
    for i, (ax, img, t) in enumerate(zip(axes.flat, images, titres)):
        if img is None:
            continue
        if img.ndim == 2:
            ax.imshow(img, cmap=(cmaps[i] if cmaps and cmaps[i] else "gray"), vmin=0, vmax=255)
        else:
            ax.imshow(img)
        ax.set_title(t, fontsize=9)
    if titre:
        fig.suptitle(titre, fontsize=12, fontweight="bold")
    plt.show()

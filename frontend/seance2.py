"""Outils communs aux pages de la Séance 2 : choix de l'image, exécution et affichage des fonctions du TP."""

import hashlib
import io
import os
import tempfile
import threading

import matplotlib.pyplot as plt
import numpy as np
import streamlit as st
from PIL import Image, ImageOps

from frontend import components as ui, data
from seance2 import tp_seance2 as tp2
from seance2.outils import _en_rgb

FIL = ("Séance 2",)
DOSSIER_TEMP = os.path.join(tempfile.gettempdir(), "visionsearch_seance2")
TAILLES = {"224 px": 224, "512 px": 512, "1024 px": 1024}
_verrou = threading.Lock()   # matplotlib et la redirection de print() ne sont pas thread-safe


def _garder(cle, defaut):
    """Valeur conservée d'une page à l'autre (Streamlit oublie l'état des widgets non affichés)."""
    return st.session_state.setdefault("s2", {}).get(cle, defaut)


def _noter(cle, valeur):
    st.session_state.setdefault("s2", {})[cle] = valeur
    return valeur


@st.cache_data(show_spinner=False, max_entries=40)
def _charger_reduite(chemin, cote, mtime):
    with Image.open(chemin) as img:
        img.draft("RGB", (cote, cote))
        img = ImageOps.exif_transpose(img)
        if img.mode in ("P", "LA", "PA"):
            img = img.convert("RGBA")
        elif img.mode not in ("RGB", "RGBA", "L"):
            img = img.convert("RGB")
        img.thumbnail((cote, cote), Image.LANCZOS)
        return _en_rgb(np.array(img))


def _index(options, valeur):
    return options.index(valeur) if valeur in options else 0


def choisir_image():
    """Sélecteur d'image partagé par les pages. Renvoie (image RGB réduite, chemin du fichier)."""
    with st.container(border=True, key="vsfiltres-s2"):
        c0, c1, c2, c3 = st.columns([1.25, 1.5, 1.5, 1.25])
        sources = ["Base d'images", "Mon image"]
        source = _noter("source", c0.selectbox("Source", sources, index=_index(sources, _garder("source", None)),
                                               key="s2w_source"))
        tailles = list(TAILLES)
        taille = _noter("taille", c3.selectbox(
            "Côté maximal", tailles, index=_index(tailles, _garder("taille", "512 px")), key="s2w_taille",
            help="L'image est réduite avant les calculs. Une petite taille rend les nuages 3D plus rapides."))
        if source == "Base d'images":
            _, df = ui.exiger_base()
            df = df[df["lisible"]]
            classes = df.sort_values(["id_classe", "classe"])["classe"].unique().tolist()
            classe = _noter("classe", c1.selectbox("Classe", classes, index=_index(classes, _garder("classe", None)),
                                                   key="s2w_classe"))
            lignes = df[df["classe"] == classe]
            fichiers = lignes["fichier"].tolist()
            fichier = _noter("fichier", c2.selectbox("Image", fichiers,
                                                     index=_index(fichiers, _garder("fichier", None)),
                                                     key=f"s2w_fichier_{classe}"))
            chemin = lignes.loc[lignes["fichier"] == fichier, "chemin"].iloc[0]
        else:
            envoi = c1.file_uploader("Image", type=["jpg", "jpeg", "png", "webp", "bmp", "tif", "tiff", "avif"],
                                     key="s2w_envoi")
            if envoi is not None:
                octets = envoi.getvalue()
                dossier = os.path.join(DOSSIER_TEMP, "envois", hashlib.sha1(octets).hexdigest()[:12])
                os.makedirs(dossier, exist_ok=True)
                cible = os.path.join(dossier, os.path.basename(envoi.name))
                with open(cible, "wb") as f:
                    f.write(octets)
                _noter("envoi", cible)
            chemin = _garder("envoi", None)
            if chemin and os.path.isfile(chemin):
                c2.html(f'<div class="vs-section-desc" style="padding-top:1.9rem">Image active : '
                        f'<b>{ui.e(os.path.basename(chemin))}</b></div>')
            else:
                chemin = None
    if chemin is None:
        ui.etat_vide("Aucune image", "Envoyez une image pour commencer.", "televerser")
        st.stop()
    try:
        image = _charger_reduite(chemin, TAILLES[taille], os.path.getmtime(chemin))
    except Exception as ex:   # fichier corrompu ou format non pris en charge
        ui.etat_vide("Image illisible", ui.e(str(ex)[:200]), "erreur")
        st.stop()
    return image, chemin


@st.cache_data(show_spinner=False, max_entries=150)
def _executer(nom, args, kwargs, version):
    """Exécute une fonction du TP : (résultat, texte affiché, figures PNG)."""
    with _verrou:
        resultat, texte, figures = data.executer(getattr(tp2, nom), *args, **kwargs)
        pngs = []
        for fig in figures:
            tampon = io.BytesIO()
            fig.savefig(tampon, dpi=130, facecolor="white")
            plt.close(fig)
            pngs.append(tampon.getvalue())
    return resultat, texte, pngs


def executer(nom, *args, version=0, **kwargs):
    """Exécute (avec cache) la fonction `nom` de seance2, sans rien afficher."""
    with st.spinner(f"{nom}()…"):
        return _executer(nom, args, kwargs, version)


def montrer(nom, *args, texte=True, version=0, largeur="stretch", **kwargs):
    """Exécute une fonction du TP, affiche ses figures et son texte, puis renvoie son résultat."""
    resultat, sortie, pngs = executer(nom, *args, version=version, **kwargs)
    with ui.carte(f"s2-{nom}"):
        for png in pngs:
            st.image(png, width=largeur)
        if texte and sortie.strip():
            st.code(sortie.strip(), language=None)
        st.caption(f"Fonction du TP : `{nom}()`")
    return resultat


def png_reference(image, chemin):
    """Enregistre l'image de travail en PNG : c'est l'« original sans perte » des tests de compression."""
    empreinte = hashlib.sha1(image.tobytes() + str(image.shape).encode()).hexdigest()[:12]
    dossier = os.path.join(DOSSIER_TEMP, "png", empreinte)
    os.makedirs(dossier, exist_ok=True)
    cible = os.path.join(dossier, os.path.splitext(os.path.basename(chemin))[0] + ".png")
    if not os.path.isfile(cible):
        Image.fromarray(image).save(cible)
    return cible

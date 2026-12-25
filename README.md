# VisionSearch — Mini-moteur de recherche d'images par le contenu

Projet universitaire de **CBIR** (*Content-Based Image Retrieval*, recherche d'images par le contenu).

**Séance 1** : préparer la base d'images avant la recherche. Il faut l'explorer, mesurer son hétérogénéité, puis l'harmoniser (un seul format, une seule taille).

**Séance 2** : comprendre le contenu numérique des images : espaces de couleurs, canaux, quantification, nuages 3D, formats et compression.

Le projet contient deux choses :

- **le code du TP** (`seance1/` et `seance2/`), avec toutes les fonctions demandées par l'énoncé ;
- **VisionSearch**, une application web Streamlit qui présente tout le travail de façon visuelle et interactive.

![Vue d'ensemble](captures/vue_ensemble.png)

---

## Objectif de la Séance 1

```
Base brute  ──►  Exploration  ──►  Statistiques  ──►  Harmonisation  ──►  Validation
(310 images)     (formats,         (tailles,          (JPEG 224×224)      (310/310
                 classes)          dimensions)                            conformes)
```

La base de départ est **hétérogène** :

| Constat | Valeur |
|---|---|
| Images / classes | 310 images, 62 classes de 5 images |
| Formats réels | JPEG 251 · WEBP 33 · PNG 25 · GIF 1 |
| Extensions trompeuses | 27 fichiers (par exemple, un `.png` qui est en réalité un WEBP) |
| Largeurs | de 118 px à 12 000 px |
| Poids | de 3,5 Ko à 33,7 Mo |

Après harmonisation, on a **68 images converties** et **310 / 310 images conformes** (JPEG, 224×224).

---

## Séance 2 : couleur et formats

| Partie | Code | Page de l'application |
|---|---|---|
| Pillow / OpenCV, propriétés, type d'image | `chargement.py` | Représentation |
| Espaces de couleurs et conversions manuelles | `espaces.py`, `conversions.py` | Espaces de couleurs |
| Canaux, images multi-canaux | `canaux.py` | Canaux |
| Quantification uniforme | `quantification.py` | Quantification |
| Nuages de points 3D | `nuages3d.py` | Nuages 3D |
| Tableau de bord | `tableau_bord.py` | Tableau colorimétrique |
| Formats, compression, EXIF | `formats.py` | Formats et compression |

Les conversions manuelles sont comparées à OpenCV : l'erreur moyenne reste inférieure à 1 niveau sur 255.
Les réponses aux questions de l'énoncé sont dans `notebooks/TP_Seance2.ipynb`.

![Tableau colorimétrique](captures/tableau_couleur.png)

<p>
  <img src="captures/nuages_3d.png" width="49%" alt="Nuages 3D">
  <img src="captures/formats.png" width="49%" alt="Formats et compression">
</p>

---

## Fonctionnalités de l'application

| Page | Rôle |
|---|---|
| **Vue d'ensemble** | Indicateurs clés, graphiques, contrôles qualité automatiques |
| **Explorateur d'images** | Recherche, filtres (classe, format, taille…), vue grille ou tableau, fiche détaillée de chaque image |
| **Analyses statistiques** | Cardinalité, formats, poids (règle IQR), dimensions, résolutions, ratios. Chaque onglet peut exécuter la fonction originale du TP |
| **Galerie** | Tirage aléatoire de *k* images |
| **Harmonisation** | Conversion en JPEG puis redimensionnement en 224×224, **sur une copie**, avec une comparaison avant / après |
| **Validation des données** | Vérification du format et de la taille, rapport de conformité |
| Extraction / Recherche | Prévues pour les prochaines séances |

> La base d'origine n'est **jamais modifiée** : tous les traitements se font sur une copie.

<p>
  <img src="captures/explorateur.png" width="49%" alt="Explorateur d'images">
  <img src="captures/statistiques.png" width="49%" alt="Analyses statistiques">
</p>

![Harmonisation](captures/harmonisation.png)

---

## Structure du projet

```text
├── app.py                  Point d'entrée de l'application
├── lancer_app.bat          Lancement en double-clic (Windows)
├── requirements.txt        Dépendances Python
├── .streamlit/config.toml  Thème de l'interface
│
├── seance1/
│   └── tp_seance1.py       Code du TP : 18 fonctions de l'énoncé + 7 fonctions outils
│
├── seance2/                Code de la Séance 2, un fichier par partie de l'énoncé
│   └── tp_seance2.py       Regroupe toutes les fonctions
│
├── frontend/               Interface VisionSearch
│   ├── theme.py            Couleurs, polices, style des graphiques
│   ├── styles.css          Feuille de style
│   ├── data.py             Inventaire de la base, vignettes, cache
│   ├── components.py       Composants visuels (cartes, indicateurs, badges…)
│   ├── graphiques.py       Graphiques Plotly
│   ├── navigation.py       Menu latéral
│   └── pages/              Une page = un fichier
│
├── notebooks/
│   ├── TP_Seance2.ipynb    Notebook de la Séance 2 (exécuté, avec les réponses)
│   └── TP_Seance1.ipynb    Notebook de rendu (exécuté, avec les figures)
│
└── captures/               Captures d'écran pour ce README
```

L'interface **appelle** les fonctions du TP (`seance1/`, `seance2/`) et ne refait aucun calcul de son côté.

---

## Installation et lancement

```bash
pip install -r requirements.txt
python -m streamlit run app.py
```

Puis ouvrir http://localhost:8501. Sous Windows, un double-clic sur `lancer_app.bat` suffit.

### Base d'images

La base d'images **n'est pas incluse** dans ce dépôt, à cause de sa taille. Elle doit être organisée ainsi :

```text
BD_images/
├── Voitures_1/
│   ├── image011.jpg
│   └── ...
├── Table_52/
└── ...            (62 dossiers de classe, 5 images chacun)
```

Pour choisir l'emplacement de la base, deux possibilités :

- modifier `BASE_ORIGINE` dans `frontend/data.py` ;
- ou utiliser l'option **« Autre dossier… »** dans le menu de l'application.

L'harmonisation crée `BD_images_harmonisee/` et `BD_images_resized/` à côté de la base.

---

## Technologies

Python · Streamlit · Plotly · Pillow · OpenCV · NumPy · pandas · Matplotlib

## Suite du projet

- **Séance 3** : extraction de caractéristiques (couleur, texture, forme)
- **Séances suivantes** : calcul de similarité et recherche des *k* images les plus proches

"""Page « Harmonisation » : configuration, vérification, traitement réel et résultats (avant / après).

La base source n'est JAMAIS modifiée : tout le traitement se fait sur une copie.
"""

import os
import shutil
import time

import streamlit as st

from frontend import components as ui, data
from seance1 import tp_seance1 as tp

base, df = ui.exiger_base()

ui.page_header(
    "Harmonisation",
    "Uniformiser la base pour la suite du projet : un format unique et une résolution commune, "
    "sur une copie de travail.",
    fil=("Data processing",))

# --- Garde-fou : la source ne peut pas être un dossier de sortie ----------------------------------
if data.est_dossier_de_sortie(base):
    ui.panneau("La base sélectionnée est un <b>dossier de sortie</b> de l'harmonisation : elle serait "
               "écrasée par le traitement. Sélectionnez la base d'origine comme source.", "err")
    st.button("Utiliser la base d'origine", icon=":material/undo:", type="primary",
              on_click=lambda: st.session_state.update(choix_base=data.BASE_ORIGINE))
    st.stop()

resultat = st.session_state.get("harmonisation")
resultat = resultat if resultat and data.meme_chemin(resultat["source"], base) else None

etapes = [("Configuration", "fait"), ("Vérification", "fait"),
          ("Traitement", "fait" if resultat else "actif"), ("Résultats", "actif" if resultat else "")]
st.html('<div class="vs-etapes-h">' + "".join(
    f'<div class="vs-etape-h {etat}"><span>{"✓" if etat == "fait" else i}</span>{nom}</div>'
    for i, (nom, etat) in enumerate(etapes, 1)) + "</div>")

# --- Étape 1 : configuration ----------------------------------------------------------------------
c_conf, c_verif = st.columns([1.15, 1], gap="medium")
with c_conf, ui.carte("h-config"):
    ui.section("Configuration", eyebrow="Étape 1")
    st.html(f'<dl class="vs-meta">'
            f'<dt>Dataset source</dt><dd>{ui.e(data.nom_base(base))} · {len(df)} images</dd>'
            f'<dt>Copie de travail</dt><dd>{ui.e(data.NOM_COPIE)}/</dd>'
            f'<dt>Destination finale</dt><dd>{ui.e(data.NOM_SORTIE)}/</dd></dl>'
            f'<div style="height:.8rem"></div>')
    c1, c2, c3 = st.columns([1.1, 1, 1])
    format_cible = c1.segmented_control("Format cible", ["jpg", "png"], default="jpg", key="h_format",
                                        format_func=str.upper, width="stretch") or "jpg"
    largeur = c2.number_input("Largeur (px)", 16, 2048, 224, step=16, key="h_larg")
    hauteur = c3.number_input("Hauteur (px)", 16, 2048, 224, step=16, key="h_haut")
    conserver_ratio = st.toggle("Conserver le ratio d'aspect (bandes noires, aucune déformation)", key="h_ratio")
    supp_orig = st.toggle("Retirer de la copie les fichiers remplacés par leur conversion", value=True,
                          key="h_supp", help="Ne concerne que la copie de travail : la base source n'est jamais modifiée.")
taille = (int(largeur), int(hauteur))
fmt_pil = {"jpg": "JPEG", "png": "PNG"}[format_cible]

# --- Étape 2 : vérification -----------------------------------------------------------------------
# Même règle que convertir_images() : conversion si le format Pillow brut diffère de la cible
a_convertir = int((df["format_pil"] != fmt_pil).sum())
a_renommer = int(((df["format_pil"] == fmt_pil) & (df["extension"] != "." + format_cible)).sum())
deja_taille = int(((df["largeur"] == taille[0]) & (df["hauteur"] == taille[1])).sum())
with c_verif, ui.carte("h-verif"):
    ui.section("Vérification", "Opérations prévues avant le lancement.", eyebrow="Étape 2")
    ui.controles([
        ("ok", "Copie de la base", f"{len(df)} images copiées vers {data.NOM_COPIE}/"),
        ("warn" if a_convertir else "ok", f"Conversion en {fmt_pil}",
         f"{a_convertir} image(s) à convertir · {a_renommer} extension(s) à normaliser"),
        ("warn" if deja_taille < len(df) else "ok", f"Redimensionnement {taille[0]}×{taille[1]}",
         f"{len(df) - deja_taille} image(s) à redimensionner · "
         + ("ratio conservé" if conserver_ratio else "ratio non conservé (étirement)")),
        ("ok", "Vérification finale", "Contrôle du format et des dimensions de chaque image"),
    ])
    existants = [n for n, p in ((data.NOM_COPIE, data.DOSSIER_COPIE), (data.NOM_SORTIE, data.DOSSIER_SORTIE))
                 if os.path.isdir(p)]
    ui.panneau("<b>Base originale protégée.</b> Elle est uniquement lue ; aucune image n'y est modifiée ni supprimée."
               + (f"<br>Les dossiers {', '.join(existants)} existants seront remplacés." if existants else ""),
               "ok", "bouclier")


# --- Étape 3 : traitement réel -------------------------------------------------------------------
def _vider_sortie(chemin):
    """Supprime un dossier de sortie, uniquement s'il s'agit bien d'un dossier de sortie connu."""
    if not os.path.isdir(chemin):
        return
    nom = os.path.basename(os.path.normpath(chemin))
    source = os.path.normcase(os.path.abspath(base))
    cible = os.path.normcase(os.path.abspath(chemin))
    if (nom not in (data.NOM_COPIE, data.NOM_SORTIE) or not data.meme_chemin(os.path.dirname(chemin), data.RACINE)
            or cible == source or source.startswith(cible + os.sep)):
        raise RuntimeError(f"Suppression refusée : {chemin}")
    shutil.rmtree(chemin)


def _copier(source, dest, avancer):
    fichiers = [f for _, _, fs in os.walk(source) for f in fs if f != ".DS_Store"]
    total, fait = max(len(fichiers), 1), [0]

    def copie(src, dst):
        shutil.copy2(src, dst)
        fait[0] += 1
        if fait[0] % 5 == 0 or fait[0] == total:
            avancer(fait[0] / total, f"Copie {fait[0]}/{total} fichiers")
    shutil.copytree(source, dest, copy_function=copie, ignore=shutil.ignore_patterns(".DS_Store"))
    return fait[0]


st.html('<div style="height:.4rem"></div>')
with ui.carte("h-traitement"):
    ui.section("Traitement", "Chaque étape appelle la fonction correspondante de tp_seance1.py.", eyebrow="Étape 3")
    lancer = st.button("Lancer l'harmonisation", icon=":material/play_arrow:", type="primary")
    if lancer:
        barre = st.progress(0.0, "Préparation…")
        bornes = {"copie": (0.0, .30), "conversion": (.30, .55), "redim": (.55, .92), "verif": (.92, 1.0)}

        def avancer(etape, frac, texte):
            a, b = bornes[etape]
            barre.progress(min(1.0, a + (b - a) * frac), texte)

        debut = time.time()
        with st.status("Harmonisation en cours…", expanded=True) as statut:
            try:
                st.write("**1. Préparation de la copie**")
                _vider_sortie(data.DOSSIER_COPIE)
                n_copies = _copier(base, data.DOSSIER_COPIE, lambda f, t: avancer("copie", f, t))
                st.caption(f"{n_copies} fichiers copiés vers {data.DOSSIER_COPIE}")

                st.write(f"**2. Conversion des formats** — convertir_images(format='{format_cible}')")
                avancer("conversion", 0, "Conversion des formats…")
                nb_conv, _, _ = data.executer(tp.convertir_images, data.DOSSIER_COPIE, format_cible, supp_orig)
                avancer("conversion", 1, "Conversion terminée")
                st.caption(f"{nb_conv} image(s) convertie(s) en {fmt_pil}")

                st.write(f"**3. Redimensionnement** — redimensionner_images(taille={taille})")
                avancer("redim", 0, "Redimensionnement…")
                _vider_sortie(data.DOSSIER_SORTIE)
                data.executer(tp.redimensionner_images, data.DOSSIER_COPIE, taille, conserver_ratio,
                              data.DOSSIER_SORTIE)
                avancer("redim", 1, "Redimensionnement terminé")
                st.caption(f"Images enregistrées dans {data.DOSSIER_SORTIE}")

                st.write("**4. Vérification finale** — verifier_harmonisation()")
                rapport, texte_rapport, _ = data.executer(tp.verifier_harmonisation, data.DOSSIER_SORTIE,
                                                          format_cible, taille)
                avancer("verif", 1, "Terminé")
                duree = time.time() - debut
                statut.update(label=f"Harmonisation terminée en {duree:.0f} s", state="complete", expanded=False)
                st.session_state.harmonisation = {
                    "source": base, "format": format_cible, "taille": taille, "ratio": conserver_ratio,
                    "nb_converties": nb_conv, "rapport": rapport, "texte": texte_rapport, "duree": duree,
                }
                st.cache_data.clear()   # les bases ont changé sur le disque
                st.rerun()
            except Exception as ex:
                statut.update(label="Échec de l'harmonisation", state="error", expanded=True)
                ui.panneau(f"<b>Erreur :</b> {ui.e(str(ex))}<br>La base source n'a pas été modifiée.", "err")
    elif resultat:
        ui.panneau(f"Dernière exécution : {resultat['nb_converties']} conversion(s), "
                   f"{resultat['taille'][0]}×{resultat['taille'][1]} {resultat['format'].upper()}, "
                   f"en {resultat['duree']:.0f} s. Relancez pour appliquer de nouveaux paramètres.", "info")

# --- Étape 4 : résultats -------------------------------------------------------------------------------
st.html('<div style="height:.6rem"></div>')
ui.section("Résultats", "Rapport de verifier_harmonisation() et comparaison avant / après.", eyebrow="Étape 4")
if resultat:
    r = resultat["rapport"]
    erreurs = r["nb_total"] - r["nb_bien_formatees"]
    taux = r["nb_bien_formatees"] / r["nb_total"] if r["nb_total"] else 0
    ui.rangee_kpi([
        ui.kpi("Images traitées", r["nb_total"], f"{resultat['nb_converties']} converties", "images"),
        ui.kpi("Conformes", r["nb_bien_formatees"], f"{resultat['format'].upper()} · "
               f"{resultat['taille'][0]}×{resultat['taille'][1]}", "valide", "ok"),
        ui.kpi("Erreurs", erreurs, f"{r['nb_format_incorrect']} format · {r['nb_taille_incorrecte']} taille",
               "alerte", "err" if erreurs else "ok"),
        ui.kpi("Taux de réussite", f"{taux * 100:.0f}", "images conformes", "bouclier",
               "ok" if taux == 1 else "warn", unite="%", progression=taux),
    ])
    st.html(f'<div style="height:.6rem"></div><div class="vs-chemin">Destination : '
            f'{ui.e(data.DOSSIER_SORTIE)}</div>')
    if erreurs:
        with st.expander("Images non conformes", icon=":material/error:"):
            st.write(r["liste_format_incorrect"] + r["liste_taille_incorrecte"])
    with st.expander("Rapport texte de verifier_harmonisation()", icon=":material/description:"):
        st.code(resultat["texte"], language=None)
    st.button("Explorer la base harmonisée", icon=":material/photo_library:",
              on_click=lambda: st.session_state.update(choix_base=data.DOSSIER_SORTIE))
elif os.path.isdir(data.DOSSIER_SORTIE):
    th = data.taux_harmonisation()
    if th:
        ui.panneau(f"Une base harmonisée existe déjà sur le disque : <b>{th[1]}/{th[2]}</b> images conformes "
                   f"({th[0] * 100:.0f} %). Lancez le traitement pour la régénérer avec les paramètres ci-dessus.",
                   "info")
else:
    ui.etat_vide("Aucun résultat pour l'instant", "Lancez l'harmonisation pour obtenir le rapport et la "
                 "comparaison avant / après.", "bouclier")

# --- Comparaison avant / après ----------------------------------------------------------------------------
if os.path.isdir(data.DOSSIER_SORTIE):
    apres_df = data.inventaire(data.DOSSIER_SORTIE)
    classes = sorted(df["classe"].unique(), key=lambda c: (df.loc[df["classe"] == c, "id_classe"].iloc[0], c))
    st.html('<div style="height:.8rem"></div>')
    g, d = st.columns([3, 1.2], vertical_alignment="bottom")
    g.html('<h3 class="vs-section-titre">Comparaison avant / après</h3>'
           '<p class="vs-section-desc">Image source à gauche, image harmonisée à droite.</p>')
    classe = d.selectbox("Classe", classes, key="h_classe",
                         index=classes.index("Table_52") if "Table_52" in classes else 0)
    apres_cls = {os.path.splitext(l["fichier"])[0].lower(): l for l in
                 apres_df[apres_df["classe"] == classe].to_dict("records")}

    def ligne_diff(label, avant, apres):
        meme = avant == apres
        av = "" if meme else f'<span class="avant">{ui.e(avant)}</span> → '
        return (f'<div class="vs-diff-ligne"><span class="vs-diff-label">{label}</span>'
                f'<span class="vs-diff-valeurs">{av}{ui.e(apres)}</span></div>')

    for i, av in enumerate(df[df["classe"] == classe].sort_values("fichier").to_dict("records")):
        ap = apres_cls.get(os.path.splitext(av["fichier"])[0].lower())
        with st.container(border=True, key=f"vscomp-{classe}-{i}"):
            c1, c2, c3, c4 = st.columns([1, .16, 1, 1.7], vertical_alignment="center")
            with c1:
                ui.image_ou_vide(av["chemin"], 240)
                st.html(f'<div class="vs-legende-img">Avant · {ui.e(av["fichier"])}</div>')
            c2.html(f'<div class="vs-fleche-comp">{ui.icone("fleche", 20)}</div>')
            with c3:
                if ap:
                    ui.image_ou_vide(ap["chemin"], 240)
                    st.html(f'<div class="vs-legende-img">Après · {ui.e(ap["fichier"])}</div>')
                else:
                    ui.etat_vide("Absente", "Pas d'image harmonisée correspondante.", "erreur")
            with c4:
                if ap:
                    gain = (1 - ap["taille_ko"] / av["taille_ko"]) * 100 if av["taille_ko"] else 0
                    st.html('<div class="vs-diff">'
                            + ligne_diff("Format", str(av["format_reel"]), str(ap["format_reel"]))
                            + ligne_diff("Extension", av["extension"], ap["extension"])
                            + ligne_diff("Dimensions", data.fmt_dims(av["largeur"], av["hauteur"]),
                                         data.fmt_dims(ap["largeur"], ap["hauteur"]))
                            + ligne_diff("Ratio", f"{av['ratio']:.2f}", f"{ap['ratio']:.2f}")
                            + ligne_diff("Poids", data.fmt_taille(av["taille_ko"]), data.fmt_taille(ap["taille_ko"]))
                            + f'<div class="vs-diff-ligne"><span class="vs-diff-label">Gain de poids</span>'
                              f'{ui.badge(f"{gain:+.0f} %".replace("+", "−") if gain > 0 else f"+{-gain:.0f} %", "ok" if gain > 0 else "warn")}</div>'
                            + "</div>")

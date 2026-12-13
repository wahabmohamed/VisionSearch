"""
Graphiques Plotly de VisionSearch, construits à partir de l'inventaire (data.inventaire).
Ils reprennent les analyses de seance1/tp_seance1.py (qui restent disponibles en matplotlib).
"""

import numpy as np
import plotly.graph_objects as go

from frontend.theme import COULEURS_FORMATS, PALETTE, THEME_CLAIR as T


def formats(df, colonne="format_reel"):
    """Anneau de répartition des formats."""
    compte = df[colonne].fillna("ILLISIBLE").value_counts()
    fig = go.Figure(go.Pie(
        labels=compte.index, values=compte.values, hole=.62, sort=False,
        marker=dict(colors=[COULEURS_FORMATS.get(f, "#94A3B8") for f in compte.index],
                    line=dict(color="#FFFFFF", width=2)),
        textinfo="percent", textfont=dict(size=12, color="#FFFFFF"),
        hovertemplate="<b>%{label}</b><br>%{value} images · %{percent}<extra></extra>"))
    fig.add_annotation(text=f"<b>{len(df)}</b><br><span style='font-size:11px;color:{T['texte-2']}'>images</span>",
                       showarrow=False, font=dict(size=20, color=T["texte"]))
    fig.update_layout(legend=dict(orientation="v", y=.5, yanchor="middle", x=1.02))
    return fig


def cardinalite(df, nbi_cls=5):
    """Barres : nombre d'images par classe, en couleur selon la conformité."""
    compte = (df.groupby(["id_classe", "classe"]).size().reset_index(name="n")
              .sort_values(["id_classe", "classe"]))
    couleurs = np.where(compte["n"] == nbi_cls, PALETTE[0],
                        np.where(compte["n"] < nbi_cls, T["erreur"], T["avertissement"]))
    fig = go.Figure(go.Bar(
        x=compte["classe"], y=compte["n"], marker=dict(color=couleurs, cornerradius=3),
        hovertemplate="<b>%{x}</b><br>%{y} images<extra></extra>"))
    fig.add_hline(y=nbi_cls, line=dict(color=T["texte-2"], width=1, dash="dot"),
                  annotation_text=f"attendu : {nbi_cls}", annotation_position="top right",
                  annotation_font=dict(size=11, color=T["texte-2"]))
    fig.update_xaxes(tickangle=-60, tickfont=dict(size=9), showgrid=False)
    fig.update_yaxes(title="Images", rangemode="tozero", dtick=1)
    return fig


def resolutions(df):
    """Nuage largeur vs hauteur, droite y = x, une couleur par format."""
    d = df[df["lisible"]]
    fig = go.Figure()
    for fmt, groupe in d.groupby("format_reel"):
        fig.add_trace(go.Scatter(
            x=groupe["largeur"], y=groupe["hauteur"], mode="markers", name=fmt,
            marker=dict(size=8, color=COULEURS_FORMATS.get(fmt, "#94A3B8"), opacity=.75,
                        line=dict(width=1, color="#FFFFFF")),
            customdata=np.stack([groupe["fichier"], groupe["classe"]], axis=-1),
            hovertemplate="<b>%{customdata[0]}</b><br>%{customdata[1]}<br>%{x} × %{y} px<extra></extra>"))
    m = float(max(d["largeur"].max(), d["hauteur"].max())) if len(d) else 1
    fig.add_trace(go.Scatter(x=[0, m], y=[0, m], mode="lines", name="y = x (carré)",
                             line=dict(color=T["erreur"], width=1.2, dash="dash"), hoverinfo="skip"))
    fig.update_xaxes(title="Largeur (px)", rangemode="tozero")
    fig.update_yaxes(title="Hauteur (px)", rangemode="tozero")
    return fig


def histogramme(valeurs, titre_x, couleur=None, nbins=40, ligne_v=None, texte_ligne=""):
    fig = go.Figure(go.Histogram(
        x=valeurs, nbinsx=nbins, marker=dict(color=couleur or PALETTE[0], line=dict(color="#FFFFFF", width=1)),
        hovertemplate="%{x}<br>%{y} images<extra></extra>"))
    if ligne_v is not None:
        fig.add_vline(x=ligne_v, line=dict(color=T["erreur"], width=1.2, dash="dash"),
                      annotation_text=texte_ligne, annotation_position="top right",
                      annotation_font=dict(size=11, color=T["erreur"]))
    fig.update_xaxes(title=titre_x)
    fig.update_yaxes(title="Images")
    return fig


def boites(series, noms, couleurs=None, titre="", log=False):
    """Boîtes à moustaches horizontales (points extrêmes visibles)."""
    fig = go.Figure()
    for i, (s, nom) in enumerate(zip(series, noms)):
        c = (couleurs or PALETTE)[i % len(couleurs or PALETTE)]
        fig.add_trace(go.Box(x=s, name=nom, orientation="h", boxpoints="outliers",
                             marker=dict(color=c, size=6), line=dict(color=c), fillcolor=c + "22",
                             hovertemplate="%{x}<extra></extra>"))
    fig.update_xaxes(title=titre, type="log" if log else "linear")
    return fig


def tailles(df, log=True):
    return histogramme(df["taille_ko"], "Taille du fichier (Ko)", PALETTE[3], nbins=40) if not log else \
        _hist_log(df["taille_ko"], "Taille du fichier (Ko, échelle log)", PALETTE[3])


def _hist_log(valeurs, titre, couleur):
    """Histogramme sur échelle logarithmique (tailles très étalées)."""
    v = np.asarray(valeurs, dtype=float)
    v = v[v > 0]
    bords = np.logspace(np.log10(v.min()), np.log10(v.max()), 36)
    comptes, _ = np.histogram(v, bords)
    centres = np.sqrt(bords[:-1] * bords[1:])
    largeurs = bords[1:] - bords[:-1]
    fig = go.Figure(go.Bar(
        x=centres, y=comptes, width=largeurs * .92, marker=dict(color=couleur),
        customdata=np.stack([bords[:-1], bords[1:]], axis=-1),
        hovertemplate="%{customdata[0]:.0f} – %{customdata[1]:.0f} Ko<br>%{y} images<extra></extra>"))
    fig.update_xaxes(title=titre, type="log")
    fig.update_yaxes(title="Images")
    return fig


def ratios(df):
    return histogramme(df["ratio"].dropna(), "Ratio largeur / hauteur", PALETTE[1], nbins=40,
                       ligne_v=1, texte_ligne="carré")


def dimensions(df):
    """Histogrammes superposés des largeurs et des hauteurs."""
    fig = go.Figure()
    for col, nom, c in (("largeur", "Largeur", PALETTE[0]), ("hauteur", "Hauteur", PALETTE[5])):
        fig.add_trace(go.Histogram(x=df[col].dropna(), name=nom, nbinsx=50, opacity=.72,
                                   marker=dict(color=c), hovertemplate=nom + " %{x} px<br>%{y} images<extra></extra>"))
    fig.update_layout(barmode="overlay")
    fig.update_xaxes(title="Pixels")
    fig.update_yaxes(title="Images")
    return fig

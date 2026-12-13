"""
Design system VisionSearch : jetons de couleurs, typographie et style des graphiques.

Toutes les couleurs des composants personnalisés passent par des variables CSS
(--vs-*) générées ici : ajouter un mode sombre revient à fournir THEME_SOMBRE.
"""

THEME_CLAIR = {
    "fond": "#F8FAFC",
    "surface": "#FFFFFF",
    "surface-2": "#F1F5F9",
    "primaire": "#4F46E5",
    "secondaire": "#6366F1",
    "primaire-doux": "#EEF2FF",
    "texte": "#0F172A",
    "texte-2": "#64748B",
    "texte-3": "#94A3B8",
    "bordure": "#E2E8F0",
    "succes": "#10B981",
    "succes-doux": "#ECFDF5",
    "avertissement": "#F59E0B",
    "avertissement-doux": "#FFFBEB",
    "erreur": "#EF4444",
    "erreur-doux": "#FEF2F2",
    "info": "#0EA5E9",
    "info-doux": "#F0F9FF",
    "grille": "#EEF2F6",
}

# Prévu pour une prochaine version (non activé).
THEME_SOMBRE = {
    **THEME_CLAIR,
    "fond": "#0B1020", "surface": "#111827", "surface-2": "#1F2937",
    "primaire-doux": "#1E1B4B", "texte": "#E2E8F0", "texte-2": "#94A3B8",
    "bordure": "#1F2937", "grille": "#1F2937",
}

POLICE = "Inter, system-ui, -apple-system, 'Segoe UI', sans-serif"
POLICE_TITRES = "Manrope, Inter, system-ui, sans-serif"
POLICE_CODE = "'JetBrains Mono', Consolas, monospace"

# Palette catégorielle commune à tous les graphiques
PALETTE = ["#4F46E5", "#10B981", "#F59E0B", "#0EA5E9", "#EC4899", "#8B5CF6", "#64748B"]

# Une couleur fixe par format, pour que JPEG/PNG/WEBP soient reconnaissables partout
COULEURS_FORMATS = {
    "JPEG": "#4F46E5", "PNG": "#10B981", "WEBP": "#F59E0B",
    "GIF": "#EC4899", "BMP": "#0EA5E9", "TIFF": "#8B5CF6", "AUTRE": "#94A3B8",
}


def variables_css(theme=THEME_CLAIR):
    """Bloc :root des variables CSS du design system."""
    lignes = [f"--vs-{nom}: {valeur};" for nom, valeur in theme.items()]
    lignes += [
        f"--vs-police: {POLICE};",
        f"--vs-police-titres: {POLICE_TITRES};",
        f"--vs-police-code: {POLICE_CODE};",
    ]
    return ":root{" + "".join(lignes) + "}"


def styler_figure(fig, hauteur=320, legende=True, theme=THEME_CLAIR):
    """Applique le style VisionSearch à une figure Plotly."""
    fig.update_layout(
        height=hauteur,
        margin=dict(l=8, r=8, t=8, b=8),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=POLICE, size=12, color=theme["texte-2"]),
        colorway=PALETTE,
        showlegend=legende,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0,
                    font=dict(size=12, color=theme["texte-2"]), bgcolor="rgba(0,0,0,0)"),
        hoverlabel=dict(bgcolor=theme["surface"], bordercolor=theme["bordure"],
                        font=dict(family=POLICE, size=12, color=theme["texte"])),
        bargap=0.12,
    )
    axes = dict(gridcolor=theme["grille"], zerolinecolor=theme["bordure"],
                linecolor=theme["bordure"], tickfont=dict(size=11, color=theme["texte-2"]),
                title_font=dict(size=12, color=theme["texte-2"]))
    fig.update_xaxes(**axes)
    fig.update_yaxes(**axes)
    return fig


CONFIG_PLOTLY = {"displaylogo": False, "displayModeBar": "hover",
                 "modeBarButtonsToRemove": ["lasso2d", "select2d", "autoScale2d"]}

"""Visualisations réutilisables des analyses EURO STOXX 50."""

import matplotlib.pyplot as plt
import seaborn as sns


def tracer_heatmap_correlations(dataset):
    """Trace la matrice de corrélation des séries mensuelles."""
    fig, ax = plt.subplots(figsize=(11, 8))
    sns.heatmap(dataset.corr(), annot=True, fmt=".2f", cmap="coolwarm", center=0, ax=ax)
    ax.set_title("Corrélations des séries mensuelles")
    fig.tight_layout()
    return fig


def tracer_correlation_glissante(dataset, target, factor, window=60):
    """Trace la corrélation glissante entre la cible et un facteur."""
    correlation = dataset[target].rolling(window).corr(dataset[factor])
    fig, ax = plt.subplots(figsize=(12, 4))
    ax.plot(correlation.index, correlation, color="darkred")
    ax.axhline(0, color="black", linewidth=0.7)
    ax.set_title(f"Corrélation glissante sur {window} mois : {target} / {factor}")
    ax.set_ylabel("Corrélation")
    ax.set_ylim(-1, 1)
    ax.grid(True, alpha=0.25)
    fig.tight_layout()
    return fig


def tracer_correlations_glissantes(correlations):
    """Trace les corrélations glissantes avec la cible pour tous les facteurs."""
    fig, ax = plt.subplots(figsize=(13, 6))
    correlations.plot(ax=ax)
    ax.axhline(0, color="black", linewidth=0.8)
    ax.set_title("Corrélations glissantes sur 60 mois avec l’EURO STOXX 50")
    ax.set_ylabel("Corrélation")
    ax.set_ylim(-1, 1)
    ax.grid(True, alpha=0.25)
    ax.legend(loc="center left", bbox_to_anchor=(1, 0.5))
    fig.tight_layout()
    return fig


def tracer_predictions(y, prediction, titre="Rendements observés et estimés"):
    """Compare une série observée à une série de prédictions."""
    fig, ax = plt.subplots(figsize=(12, 5))
    ax.plot(y.index, y, label="Observé", color="black")
    ax.plot(prediction.index, prediction, label="Estimé", color="navy")
    ax.axhline(0, color="grey", linewidth=0.7)
    ax.set_title(titre)
    ax.set_ylabel("Rendement excédentaire")
    ax.legend()
    ax.grid(True, alpha=0.25)
    fig.tight_layout()
    return fig


def tracer_validation_ridge(validation):
    """Trace l'erreur moyenne en fonction de la pénalisation Ridge."""
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.semilogx(validation["alpha"], validation["rmse_moyenne"], color="darkred")
    ax.set_xlabel("alpha")
    ax.set_ylabel("RMSE moyenne")
    ax.set_title("Validation temporelle de Ridge")
    ax.grid(True, alpha=0.25)
    fig.tight_layout()
    return fig


def tracer_coefficients_glissants(coefficients):
    """Trace les expositions OLS estimées sur fenêtres glissantes."""
    fig, axes = plt.subplots(3, 3, figsize=(16, 11), sharex=True)
    for ax, column in zip(axes.flat, coefficients.columns):
        ax.plot(coefficients.index, coefficients[column], color="navy")
        ax.axhline(0, color="black", linewidth=0.7)
        ax.set_title(column)
        ax.grid(True, alpha=0.25)
    fig.suptitle("Évolution temporelle des expositions OLS standardisées")
    fig.tight_layout()
    return fig


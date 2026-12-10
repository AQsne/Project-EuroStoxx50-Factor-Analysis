"""Analyses statistiques et modèles de rendement factoriel."""

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import TimeSeriesSplit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from statsmodels.stats.diagnostic import acorr_ljungbox, het_white

from .a_donnees import FACTOR_COLUMNS, TARGET_COLUMN


def statistiques_descriptives(dataset):
    """Calcule les statistiques descriptives et la volatilité annualisée."""
    statistiques = dataset.describe().T
    statistiques["skewness"] = dataset.skew()
    statistiques["volatility_annualized"] = dataset.std() * np.sqrt(12)
    return statistiques


def correlations_glissantes(dataset, window=60):
    """Calcule les corrélations glissantes entre la cible et chaque facteur."""
    correlations = pd.DataFrame(index=dataset.index)
    for factor in FACTOR_COLUMNS:
        correlations[factor] = dataset[TARGET_COLUMN].rolling(window).corr(
            dataset[factor]
        )
    return correlations


def preparer_train_test(dataset, train_fraction=0.8):
    """Standardise les facteurs sur l'entraînement et sépare validation finale."""
    n_train = int(len(dataset) * train_fraction)
    train = dataset.iloc[:n_train]
    test = dataset.iloc[n_train:]
    scaler = StandardScaler()
    X_train = pd.DataFrame(
        scaler.fit_transform(train[FACTOR_COLUMNS]),
        index=train.index,
        columns=FACTOR_COLUMNS,
    )
    X_test = pd.DataFrame(
        scaler.transform(test[FACTOR_COLUMNS]),
        index=test.index,
        columns=FACTOR_COLUMNS,
    )
    return {
        "X_train_raw": train[FACTOR_COLUMNS],
        "X_train": X_train,
        "X_test": X_test,
        "y_train": train[TARGET_COLUMN],
        "y_test": test[TARGET_COLUMN],
        "scaler": scaler,
    }


def ajuster_ols(echantillon):
    """Ajuste une régression linéaire OLS sur les données d'entraînement."""
    model = LinearRegression()
    model.fit(echantillon["X_train"], echantillon["y_train"])
    return model


def ajuster_ridge(echantillon, alpha=5):
    """Ajuste une régression Ridge sur les mêmes facteurs standardisés."""
    model = Ridge(alpha=alpha)
    model.fit(echantillon["X_train"], echantillon["y_train"])
    return model


def evaluer_modele(model, X, y):
    """Retourne les indicateurs de performance et les prédictions."""
    predictions = model.predict(X)
    return {
        "predictions": pd.Series(predictions, index=y.index, name="prediction"),
        "rmse": mean_squared_error(y, predictions) ** 0.5,
        "mae": mean_absolute_error(y, predictions),
        "r2": r2_score(y, predictions),
    }


def regression_hac(echantillon, lags=3):
    """Estime l'OLS avec erreurs-types HAC de Newey–West."""
    X = sm.add_constant(echantillon["X_train"])
    return sm.OLS(echantillon["y_train"], X).fit(
        cov_type="HAC", cov_kwds={"maxlags": lags}
    )


def diagnostic_residus(model, echantillon, lags=(3, 6)):
    """Retourne les tests Ljung–Box et White appliqués aux résidus OLS."""
    ols = regression_hac(echantillon)
    residus = ols.resid
    ljung_box = acorr_ljungbox(residus, lags=list(lags), return_df=True)
    white = het_white(
        residus,
        sm.add_constant(echantillon["X_train"]),
    )
    return {
        "residus": residus,
        "ljung_box": ljung_box,
        "white_lm_stat": white[0],
        "white_pvalue": white[1],
        "white_f_stat": white[2],
        "white_f_pvalue": white[3],
    }


def test_wald(echantillon, lags=3):
    """Teste conjointement la nullité des neuf coefficients factoriels."""
    result = regression_hac(echantillon, lags=lags)
    hypotheses = ", ".join(f"{column} = 0" for column in FACTOR_COLUMNS)
    return result.wald_test(hypotheses, use_f=True, scalar=True)


def validation_ridge(echantillon, alphas=None, n_splits=5, test_size=None):
    """Compare les valeurs d'alpha sur plusieurs découpages temporels."""
    alphas = np.logspace(-4, 2, 50) if alphas is None else np.asarray(alphas)
    splitter = TimeSeriesSplit(n_splits=n_splits, test_size=test_size)
    lignes = []
    X = echantillon["X_train_raw"]
    y = echantillon["y_train"]
    for alpha in alphas:
        erreurs = []
        for train_index, validation_index in splitter.split(X):
            model = make_pipeline(StandardScaler(), Ridge(alpha=alpha))
            model.fit(X.iloc[train_index], y.iloc[train_index])
            prediction = model.predict(X.iloc[validation_index])
            erreurs.append(
                mean_squared_error(y.iloc[validation_index], prediction)
            )
        lignes.append({"alpha": alpha, "rmse_moyenne": np.sqrt(np.mean(erreurs))})
    return pd.DataFrame(lignes)


def coefficients_glissants(echantillon, window=60):
    """Estime les expositions OLS sur des fenêtres mensuelles glissantes."""
    if len(echantillon["X_train"]) < window:
        raise ValueError(f"Au moins {window} observations sont nécessaires.")
    coefficients = []
    dates = []
    X = echantillon["X_train"]
    y = echantillon["y_train"]
    for end in range(window, len(X) + 1):
        model = LinearRegression().fit(X.iloc[end - window:end], y.iloc[end - window:end])
        coefficients.append(model.coef_)
        dates.append(X.index[end - 1])
    return pd.DataFrame(coefficients, index=dates, columns=FACTOR_COLUMNS)


def test_chow(echantillon, min_observations=36):
    """Calcule un test de Chow pour chaque coupure admissible."""
    X = echantillon["X_train"].to_numpy()
    y = echantillon["y_train"].to_numpy()
    n, p = X.shape
    k = p + 1
    lignes = []
    for cut in range(min_observations, n - min_observations + 1):
        pooled = LinearRegression().fit(X, y)
        before = LinearRegression().fit(X[:cut], y[:cut])
        after = LinearRegression().fit(X[cut:], y[cut:])
        ssr_pooled = np.sum((y - pooled.predict(X)) ** 2)
        ssr_split = np.sum((y[:cut] - before.predict(X[:cut])) ** 2)
        ssr_split += np.sum((y[cut:] - after.predict(X[cut:])) ** 2)
        denominator_df = n - 2 * k
        f_stat = ((ssr_pooled - ssr_split) / k) / (ssr_split / denominator_df)
        lignes.append(
            {
                "date_coupure": echantillon["X_train"].index[cut - 1],
                "f_stat": f_stat,
                "p_value": stats.f.sf(f_stat, k, denominator_df),
            }
        )
    return pd.DataFrame(lignes)


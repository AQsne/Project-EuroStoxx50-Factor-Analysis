"""Téléchargement, nettoyage et assemblage des données de marché."""

from io import StringIO

import numpy as np
import pandas as pd
import requests
import yfinance as yf
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


TARGET_COLUMN = "eurostoxx_excess"
FACTOR_COLUMNS = [
    "market_excess",
    "size",
    "value",
    "profitability",
    "investment",
    "momentum",
    "eurusd_return",
    "yield_10y_change",
    "yield_2y_change",
]
START_DATE = "2004-01-01"


def _session_ecb():
    """Crée une session BCE avec quelques tentatives en cas d'erreur réseau."""
    session = requests.Session()
    retry = Retry(
        total=4,
        connect=4,
        read=4,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=frozenset(["GET"]),
    )
    session.mount("https://", HTTPAdapter(max_retries=retry))
    return session


def _serie_ecb(code, start_date, column_name, transform=None, session=None):
    """Télécharge une série journalière BCE et la transforme en série mensuelle."""
    session = session or _session_ecb()
    url = (
        f"https://data-api.ecb.europa.eu/service/data/{code}"
        f"?startPeriod={start_date}&format=csvdata"
    )
    response = session.get(url, timeout=(10, 120))
    response.raise_for_status()
    frame = pd.read_csv(StringIO(response.text))
    frame = frame[["TIME_PERIOD", "OBS_VALUE"]].rename(
        columns={"TIME_PERIOD": "date", "OBS_VALUE": column_name}
    )
    frame["date"] = pd.to_datetime(frame["date"], errors="coerce")
    frame[column_name] = pd.to_numeric(frame[column_name], errors="coerce")
    frame = frame.dropna(subset=["date", column_name])
    if transform is not None:
        frame[column_name] = transform(frame[column_name])
    return (
        frame.set_index("date")[[column_name]]
        .resample("ME")
        .last()
        .reset_index()
    )


def _taux_sans_risque_eur(start_date, session):
    """Approxime le rendement monétaire du mois par le taux souverain AAA en euros."""
    taux = _serie_ecb(
        "YC/B.U2.EUR.4F.G_N_A.SV_C_YM.SR_3M",
        start_date,
        "taux_aaa_3m",
        session=session,
    )
    taux_annuel_debut_mois = taux["taux_aaa_3m"].shift(1) / 100
    fraction_annee = taux["date"].dt.days_in_month / 365
    taux["risk_free_eur"] = np.expm1(taux_annuel_debut_mois * fraction_annee)
    return taux[["date", "risk_free_eur"]].dropna()


def _rendement_mensuel_yahoo(ticker, start_date):
    """Télécharge un niveau Yahoo Finance et calcule son rendement mensuel."""
    frame = yf.download(
        ticker,
        start=start_date,
        auto_adjust=False,
        progress=False,
    )
    if frame.empty:
        raise ValueError(f"Aucune donnée téléchargée pour {ticker}.")
    if isinstance(frame.columns, pd.MultiIndex):
        frame.columns = frame.columns.get_level_values(0)
    frame = frame.reset_index().rename(columns={"Date": "date", "Close": "level"})
    frame["date"] = pd.to_datetime(frame["date"], errors="coerce")
    frame["level"] = pd.to_numeric(frame["level"], errors="coerce")
    frame = frame.dropna(subset=["date", "level"])
    frame = frame.set_index("date")[["level"]].resample("ME").last().reset_index()
    frame["return"] = frame["level"].pct_change()
    return frame[["date", "return"]].dropna()


def _facteurs_fama_french():
    """Charge les facteurs européens de Fama–French et le momentum mensuel."""
    url_factors = (
        "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
        "Europe_5_Factors_CSV.zip"
    )
    url_momentum = (
        "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
        "Europe_Mom_Factor_CSV.zip"
    )
    factors = pd.read_csv(url_factors, compression="zip", skiprows=3)
    momentum = pd.read_csv(url_momentum, compression="zip", skiprows=3)
    factors = factors.rename(
        columns={
            "Unnamed: 0": "date",
            "Mkt-RF": "market_excess",
            "SMB": "size",
            "HML": "value",
            "RMW": "profitability",
            "CMA": "investment",
        }
    )
    momentum = momentum.rename(columns={"Unnamed: 0": "date", "WML": "momentum"})
    factor_columns = FACTOR_COLUMNS[:5]
    factors = factors[["date", *factor_columns]]
    momentum = momentum[["date", "momentum"]]
    for frame in (factors, momentum):
        frame["date"] = pd.to_datetime(
            frame["date"].astype(str).str.extract(r"(\d{6})", expand=False),
            format="%Y%m",
            errors="coerce",
        ).dt.to_period("M").dt.to_timestamp("M")
    factors[factor_columns] = factors[factor_columns].apply(
        pd.to_numeric, errors="coerce"
    ) / 100
    momentum["momentum"] = pd.to_numeric(momentum["momentum"], errors="coerce") / 100
    factors = factors.dropna()
    momentum = momentum.dropna()
    return factors.merge(momentum, on="date", how="inner", validate="one_to_one")


def construire_echantillon(start_date=START_DATE):
    """Construit l'échantillon mensuel utilisé par les notebooks."""
    eurostoxx = _rendement_mensuel_yahoo("^STOXX50E", start_date).rename(
        columns={"return": "eurostoxx_return"}
    )
    facteurs = _facteurs_fama_french()
    session = _session_ecb()
    eurusd = _serie_ecb(
        "EXR/D.USD.EUR.SP00.A",
        start_date,
        "eurusd_level",
        session=session,
    )
    eurusd["eurusd_return"] = eurusd["eurusd_level"].pct_change()
    eurusd = eurusd[["date", "eurusd_return"]].dropna()
    yield_10y = _serie_ecb(
        "YC/B.U2.EUR.4F.G_N_A.SV_C_YM.SR_10Y",
        start_date,
        "yield_10y_level",
        transform=lambda values: values / 100,
        session=session,
    )
    yield_10y["yield_10y_change"] = yield_10y["yield_10y_level"].diff()
    yield_10y = yield_10y[["date", "yield_10y_change"]].dropna()
    yield_2y = _serie_ecb(
        "YC/B.U2.EUR.4F.G_N_A.SV_C_YM.SR_2Y",
        start_date,
        "yield_2y_level",
        transform=lambda values: values / 100,
        session=session,
    )
    yield_2y["yield_2y_change"] = yield_2y["yield_2y_level"].diff()
    yield_2y = yield_2y[["date", "yield_2y_change"]].dropna()
    dataset = eurostoxx.merge(facteurs, on="date", how="inner", validate="one_to_one")
    taux_sans_risque = _taux_sans_risque_eur(start_date, session)
    dataset = dataset.merge(taux_sans_risque, on="date", how="inner", validate="one_to_one")
    dataset = dataset.merge(eurusd, on="date", how="inner", validate="one_to_one")
    dataset = dataset.merge(yield_10y, on="date", how="inner", validate="one_to_one")
    dataset = dataset.merge(yield_2y, on="date", how="inner", validate="one_to_one")
    dataset[TARGET_COLUMN] = dataset["eurostoxx_return"] - dataset["risk_free_eur"]
    dataset = dataset[["date", TARGET_COLUMN, *FACTOR_COLUMNS]]
    return dataset.dropna().sort_values("date").set_index("date")


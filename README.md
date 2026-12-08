# Facteurs explicatifs et rendement de l’EURO STOXX 50

Analyse empirique des facteurs associés aux rendements mensuels de l’EURO STOXX 50, à l’aide de régressions OLS et Ridge.

## Question de recherche

Quelle part des variations mensuelles de l’EURO STOXX 50 est associée aux facteurs actions européens, au change EUR/USD et aux variations des taux souverains de la zone euro ?

L’analyse construit un échantillon mensuel à partir des dernières observations disponibles de chaque mois, puis estime le rendement excédentaire de l’indice à partir de neuf variables explicatives : les cinq facteurs européens de Fama–French, le momentum, le rendement EUR/USD et les variations des taux souverains AAA à 2 ans et à 10 ans.

## Principaux résultats

Les résultats ci-dessous sont ceux du notebook complet, sur **235 mois communs**, d’avril 2007 à octobre 2026.

- Le rendement excédentaire mensuel présente une moyenne de **0,17 %**, un écart-type de **5,02 %** et une volatilité annualisée de **17,40 %**.
- Les corrélations les plus marquées concernent les taux à 2 ans et à 10 ans (**+0,71**), le marché et l’EUR/USD (**+0,65**) ainsi que la valeur et la rentabilité (**−0,74**).
- L’OLS atteint un **R² de 93,8 %** sur l’entraînement. Sur la validation, sa RMSE est de **1,38 point** et sa MAE de **1,10 point**, contre 3,65 et 2,88 points pour le modèle naïf.
- Les facteurs les plus importants dans l’OLS sont le marché (**+5,94 points** pour +1 écart-type), l’EUR/USD (**−2,37 points**), la taille (**−0,80 point**) et le momentum (**−0,29 point**).
- Avec `alpha = 5`, Ridge atteint un R² de **93,5 %** sur l’entraînement et une RMSE de **1,39 point** sur la validation finale.
- Les coefficients OLS sont également suivis sur des fenêtres glissantes de 60 mois et par un test de Chow.

Ces résultats décrivent des associations statistiques sur l’échantillon étudié et n’établissent pas de relation causale.

## Structure du dépôt

```text
.
├── fonctions/
│   ├── a_donnees.py
│   ├── b_analyses.py
│   ├── c_graphiques.py
│   └── __init__.py
├── notebooks/
│   ├── 01_donnees_et_ols.ipynb
│   ├── 02_ridge_et_stabilite.ipynb
│   └── euro-stoxx-50-analyse-factorielle.ipynb
├── .gitignore
├── README.md
└── requirements.txt
```

Le notebook `euro-stoxx-50-analyse-factorielle.ipynb` conserve l’analyse complète et ses sorties. Les deux notebooks numérotés proposent le même projet avec un découpage plus reproductible entre collecte, analyses et graphiques, inspiré du projet ETF.

## Modules

- `a_donnees.py` télécharge les séries Yahoo Finance, Fama–French et BCE puis construit l’échantillon mensuel ;
- `b_analyses.py` regroupe les statistiques descriptives, OLS, Ridge, diagnostics, coefficients glissants et test de Chow ;
- `c_graphiques.py` centralise les visualisations utilisées dans les notebooks.

## Exécution

```bash
pip install -r requirements.txt
jupyter notebook notebooks/01_donnees_et_ols.ipynb
jupyter notebook notebooks/02_ridge_et_stabilite.ipynb
```

Une réexécution nécessite un accès internet aux sources de données.

## Sources

- Prix de clôture de `^STOXX50E` : [Yahoo Finance](https://finance.yahoo.com/quote/%5ESTOXX50E/) et [STOXX](https://stoxx.com/index/sx5e/) ;
- facteurs européens de Fama–French et momentum : [Kenneth R. French Data Library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/Data_Library.html) ;
- EUR/USD et courbes souveraines AAA : [ECB Data Portal](https://data.ecb.europa.eu/).

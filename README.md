# Facteurs de risque et rendement de l’EURO STOXX 50

Analyse empirique des facteurs associés aux rendements mensuels de l’EURO STOXX 50, à l’aide de régressions OLS et Ridge.

## Question de recherche

Quelle part des variations mensuelles de l’EURO STOXX 50 est associée aux facteurs actions européens, au change EUR/USD et aux variations des taux souverains de la zone euro ?

L’analyse construit un échantillon mensuel à partir des dernières observations disponibles de chaque mois, puis estime le rendement excédentaire de l’indice à partir de neuf variables explicatives :

- les cinq facteurs européens de Fama–French : marché, taille, valeur, rentabilité et investissement ;
- le facteur momentum ;
- le rendement EUR/USD ;
- les variations des taux souverains AAA à 2 ans et à 10 ans.

## Principaux résultats

Les résultats ci-dessous sont ceux du notebook, sur **235 mois communs**, d’avril 2007 à octobre 2026.

### 1. Statistiques descriptives et corrélations

Le rendement excédentaire mensuel de l’EURO STOXX 50 présente :

- une moyenne de **0,17 %** ;
- un écart-type de **5,02 %** ;
- une volatilité annualisée de **17,40 %**.

Les corrélations les plus marquées concernent les taux à 2 ans et à 10 ans (**+0,71**), le marché et l’EUR/USD (**+0,65**) ainsi que la valeur et la rentabilité (**−0,74**). Ces dépendances motivent la comparaison entre OLS et Ridge.

### 2. Régression OLS

Le découpage réserve les 80 % de mois les plus anciens à l’entraînement et les 20 % les plus récents à la validation.

Sur l’entraînement, l’OLS atteint un **R² de 93,8 %** et un **R² ajusté de 93,5 %**. Sur la validation, il obtient une **RMSE de 1,38 point de pourcentage** et une **MAE de 1,10 point**, contre respectivement 3,65 et 2,88 points pour le modèle naïf.

Les expositions estimées les plus importantes sont :

| Variable | Coefficient OLS | Variation estimée pour +1 écart-type |
| --- | ---: | ---: |
| `market_excess` | +0,0594 | +5,94 points |
| `eurusd_return` | −0,0237 | −2,37 points |
| `size` | −0,0080 | −0,80 point |
| `momentum` | −0,0029 | −0,29 point |

Avec les erreurs-types de Newey–West, ces quatre facteurs sont significatifs individuellement au seuil de 5 %. Le test de Wald rejette également l’hypothèse selon laquelle les neuf coefficients factoriels sont simultanément nuls (**F = 367,74 ; p-value = 5,22 × 10⁻¹¹⁰**).

### 3. Comparaison avec Ridge

Ridge est utilisé pour limiter l’amplitude des coefficients lorsque certains facteurs sont corrélés. La validation temporelle teste 50 valeurs de `alpha` sur cinq périodes, tandis que les 20 % de mois les plus récents restent réservés à la comparaison finale.

Avec `alpha = 5`, Ridge atteint un **R² de 93,5 %** sur l’entraînement. Sur la validation finale, il obtient une **RMSE de 1,39 point** et une **MAE de 1,14 point** : il reste nettement meilleur que le modèle naïf, mais l’OLS conserve un léger avantage.

La pénalisation réduit notamment l’exposition au marché de **+5,94** à **+5,48 points** pour une hausse d’un écart-type, et l’exposition à l’EUR/USD de **−2,37** à **−2,07 points**.

### 4. Stabilité temporelle

Des régressions OLS glissantes sont estimées sur des fenêtres de 60 mois afin de suivre l’évolution des expositions. Le facteur de marché conserve une exposition positive et élevée, tandis que l’association avec l’EUR/USD reste négative mais varie selon les périodes.

## Données et sources

- Prix de clôture de l’indice `^STOXX50E` : [Yahoo Finance](https://finance.yahoo.com/quote/%5ESTOXX50E/) et [STOXX](https://stoxx.com/index/sx5e/) ;
- facteurs européens de Fama–French et momentum : [Kenneth R. French Data Library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/Data_Library.html) ;
- EUR/USD et courbes souveraines AAA à 2 ans et 10 ans : [ECB Data Portal](https://data.ecb.europa.eu/).

Les données sont téléchargées à l’exécution du notebook. Les résultats décrivent des associations statistiques sur l’échantillon étudié et n’établissent pas de relation causale.

## Structure du dépôt

```text
.
├── notebooks/
│   └── euro-stoxx-50-analyse-factorielle.ipynb
├── .gitignore
├── README.md
└── requirements.txt
```

## Exécution

Installer les dépendances puis ouvrir le notebook dans Jupyter :

```bash
pip install -r requirements.txt
jupyter notebook notebooks/euro-stoxx-50-analyse-factorielle.ipynb
```

Le notebook contient déjà les sorties et graphiques de l’analyse. Une réexécution nécessite un accès internet aux sources de données.

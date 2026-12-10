# Facteurs explicatifs et rendement de l’EURO STOXX 50

Analyse empirique des facteurs associés aux rendements mensuels de l’EURO STOXX 50, à l’aide de régressions OLS et Ridge.

## Problématique

Quelle part des variations du rendement mensuel excédentaire de l’EURO STOXX 50 est associée aux facteurs actions européens, au change EUR/USD et aux variations des taux souverains de la zone euro ?

La variable expliquée est le rendement mensuel de l’indice prix en euros, diminué d’un rendement sans risque en euros. Le proxy retenu est le taux spot souverain AAA de la zone euro à trois mois, publié en pourcentage annuel par la BCE. Pour chaque mois, le taux de la dernière observation du mois précédent est converti en rendement sur le nombre de jours calendaires du mois étudié. Si `y` est le taux annuel exprimé en décimal et `d` le nombre de jours du mois, le rendement mensuel vaut `exp(y × d / 365) − 1`. Sur l’échantillon, ce rendement moyen est de **0,0625 % par mois**.

Les neuf variables explicatives sont les cinq facteurs européens de Fama–French, le momentum, le rendement EUR/USD et les variations des taux souverains AAA à 2 et à 10 ans. Les facteurs French sont utilisés dans leur définition publiée en USD, y compris le facteur de marché `Mkt−RF`.

## Données et échantillon

Les séries quotidiennes sont ramenées à leur dernière observation disponible de chaque mois. La jointure conserve **235 mois communs**, d’avril 2007 à octobre 2026. L’entraînement comprend les **188 premiers mois** et la validation finale les **47 derniers mois**, de décembre 2022 à octobre 2026. Les coefficients sont estimés sur l’entraînement. Les facteurs utilisés en validation sont ceux réalisés au cours du mois expliqué.

| Série | Moyenne mensuelle | Écart-type mensuel | Volatilité annualisée |
| --- | ---: | ---: | ---: |
| EURO STOXX 50 excédentaire | 0,23 % | 5,04 % | 17,45 % |
| Marché européen | 0,43 % | 5,40 % | 18,72 % |
| Taille | −0,01 % | 1,84 % | 6,39 % |
| Valeur | 0,10 % | 2,78 % | 9,64 % |
| Rentabilité | 0,27 % | 1,64 % | 5,69 % |
| Investissement | 0,06 % | 1,55 % | 5,37 % |
| Momentum | 0,70 % | 3,78 % | 13,08 % |
| EUR/USD | −0,04 % | 2,63 % | 9,10 % |
| Taux AAA 10 ans, variation | 0,00 % | 0,21 % | 0,72 % |
| Taux AAA 2 ans, variation | 0,00 % | 0,20 % | 0,69 % |

Les corrélations entre facteurs les plus fortes sont **+0,71** entre les taux à 2 et à 10 ans, **+0,65** entre le marché et l’EUR/USD, et **−0,74** entre la valeur et la rentabilité.

## Performance d’OLS et de Ridge

Les facteurs sont standardisés avec les moyennes et écarts-types de l’entraînement. Le modèle naïf utilise la moyenne historique du rendement excédentaire sur l’entraînement. La RMSE et la MAE sont exprimées en points de pourcentage de rendement.

| Modèle | R² entraînement | R² ajusté entraînement | R² validation | RMSE validation | MAE validation |
| --- | ---: | ---: | ---: | ---: | ---: |
| OLS | 93,80 % | 93,49 % | **85,74 %** | **1,36** | **1,08** |
| Ridge (`alpha = 5`) | 93,52 % | 93,19 % | 85,43 % | 1,38 | 1,11 |
| Modèle naïf | — | — | — | 3,67 | 2,91 |

L’OLS réduit la RMSE et la MAE d’environ **63 %** par rapport au modèle naïf. Pour Ridge, la validation temporelle teste 50 valeurs d’`alpha` sur cinq plis de 24 mois, avec une standardisation réestimée dans chaque pli. L’erreur de validation est minimale à **`alpha = 0,0001`**, la valeur la plus faible de la grille, qui donne un modèle proche de l’OLS. Le tableau présente **`alpha = 5`** pour mesurer l’effet d’une pénalisation plus marquée. Sur les 47 mois de validation finale, cette pénalisation réduit l’amplitude des expositions au marché et au change et donne une erreur légèrement supérieure à celle de l’OLS.

## Coefficients et significativité

Chaque coefficient mesure l’association avec le rendement excédentaire pour une hausse d’un écart-type du facteur, les autres facteurs étant maintenus constants. Les p-values OLS utilisent des erreurs-types de Newey–West avec trois retards.

| Facteur | Coefficient OLS | p-value HAC | Coefficient Ridge (`alpha = 5`) |
| --- | ---: | ---: | ---: |
| Marché (`market_excess`) | +0,0594 | **< 0,0001** | +0,0548 |
| Taille (`size`) | −0,0082 | **< 0,0001** | −0,0083 |
| Valeur (`value`) | +0,0022 | 0,3132 | +0,0041 |
| Rentabilité (`profitability`) | −0,0025 | 0,0987 | −0,0017 |
| Investissement (`investment`) | +0,0007 | 0,6302 | −0,0008 |
| Momentum (`momentum`) | −0,0028 | **0,0397** | −0,0036 |
| EUR/USD (`eurusd_return`) | −0,0237 | **< 0,0001** | −0,0207 |
| Taux 10 ans (`yield_10y_change`) | −0,0018 | 0,2125 | −0,0020 |
| Taux 2 ans (`yield_2y_change`) | +0,0026 | 0,0667 | +0,0028 |

Le marché et l’EUR/USD ont les plus grands coefficients standardisés. Une hausse d’un écart-type est associée à **+5,94 points** et **−2,37 points** de rendement excédentaire, respectivement. Avec Ridge, ces valeurs passent à **+5,48** et **−2,07 points**. La taille et le momentum sont également significatifs au seuil de 5 %.

Le test de Wald conjoint avec correction HAC rejette la nullité simultanée des neuf coefficients (**F = 361,2062**, **p = 2,366 × 10⁻¹⁰⁹**).

## Diagnostics des résidus

Les tests portent sur les résidus de l’entraînement. Ljung–Box teste l’autocorrélation jusqu’à l’horizon indiqué et White teste la constance de la variance résiduelle.

| Test | Statistique | p-value |
| --- | ---: | ---: |
| Ljung–Box à 3 mois | 1,8314 | 0,6081 |
| Ljung–Box à 6 mois | 3,2917 | 0,7714 |
| White LM | 47,9852 | 0,7044 |
| White F | 0,8441 | 0,7578 |

Les quatre p-values dépassent le seuil de 5 %. Les résultats sont compatibles avec une variance constante et une absence d’autocorrélation jusqu’à six mois. Les erreurs-types HAC restent utilisées pour l’inférence.

## Expositions dans le temps

Les coefficients OLS sont réestimés sur des fenêtres glissantes de **60 mois** dans l’échantillon d’entraînement, avec la même standardisation. Les dates de fin de fenêtre vont de mars 2012 à novembre 2022.

- **Marché.** Le coefficient reste positif, entre **+0,0459** et **+0,0669**, et termine à **+0,0653**.
- **EUR/USD.** Le coefficient reste négatif, entre **−0,0325** et **−0,0169**, et termine à **−0,0254**.
- **Taille.** Le coefficient reste négatif, entre **−0,0112** et **−0,0061**. Les six autres coefficients changent de signe selon la fenêtre.

La stabilité du signe décrit les coefficients estimés sur ces fenêtres qui se chevauchent. Leur amplitude varie dans le temps.

## Sources et notebooks

- Indice prix en euros `^STOXX50E`. [Yahoo Finance](https://finance.yahoo.com/quote/%5ESTOXX50E/) · [STOXX](https://stoxx.com/index/sx5e/)
- Facteurs européens et momentum. [Kenneth R. French Data Library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html)
- Taux sans risque en euros. [BCE, taux spot souverain AAA à 3 mois](https://data.ecb.europa.eu/data/datasets/YC/YC.B.U2.EUR.4F.G_N_A.SV_C_YM.SR_3M)
- Change et variations des taux. [BCE, EUR/USD](https://data.ecb.europa.eu/data/datasets/EXR/EXR.D.USD.EUR.SP00.A) · [2 ans](https://data.ecb.europa.eu/data/datasets/YC/YC.B.U2.EUR.4F.G_N_A.SV_C_YM.SR_2Y) · [10 ans](https://data.ecb.europa.eu/data/datasets/YC/YC.B.U2.EUR.4F.G_N_A.SV_C_YM.SR_10Y)
- Reproduire les résultats. [Données et OLS](notebooks/01_donnees_et_ols.ipynb) · [Ridge et stabilité](notebooks/02_ridge_et_stabilite.ipynb)

## Interprétation

Les coefficients mesurent des associations conditionnelles. Le taux AAA à trois mois sert de proxy pour le rendement sans risque mensuel en euros. L’exposition EUR/USD s’interprète conditionnellement à des facteurs actions publiés en USD.

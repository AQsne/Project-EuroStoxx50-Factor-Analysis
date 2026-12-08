# Facteurs explicatifs et rendement de l’EURO STOXX 50

Analyse empirique des facteurs associés aux rendements mensuels de l’EURO STOXX 50, à l’aide de régressions OLS et Ridge.

## Question de recherche

Quelle part des variations mensuelles de l’EURO STOXX 50 est associée aux facteurs actions européens, au change EUR/USD et aux variations des taux souverains de la zone euro ?

La variable expliquée est le rendement mensuel excédentaire de l’indice :

`eurostoxx_excess = rendement de l’EURO STOXX 50 − taux sans risque`.

Les neuf variables explicatives sont les cinq facteurs européens de Fama–French, le momentum, le rendement EUR/USD et les variations des taux souverains AAA à 2 ans et à 10 ans.

## Données et échantillon

Les observations quotidiennes sont ramenées à la dernière observation disponible de chaque mois. La jointure interne des séries conserve **235 mois communs**, d’avril 2007 à octobre 2026. Le découpage temporel utilise **188 mois d’entraînement** et **47 mois de validation finale**.

| Série | Moyenne | Écart-type | Volatilité annualisée |
| --- | ---: | ---: | ---: |
| EURO STOXX 50 excédentaire | 0,17 % | 5,02 % | 17,40 % |
| Marché européen | 0,43 % | 5,40 % | 18,72 % |
| Taille | −0,01 % | 1,84 % | 6,39 % |
| Valeur | 0,10 % | 2,78 % | 9,64 % |
| Rentabilité | 0,27 % | 1,64 % | 5,69 % |
| Investissement | 0,06 % | 1,55 % | 5,37 % |
| Momentum | 0,70 % | 3,78 % | 13,08 % |
| EUR/USD | −0,04 % | 2,63 % | 9,10 % |
| Taux AAA 10 ans, variation | 0,00 % | 0,21 % | 0,72 % |
| Taux AAA 2 ans, variation | 0,00 % | 0,20 % | 0,69 % |

Les corrélations les plus fortes sont :

- taux à 2 ans / taux à 10 ans : **+0,71** ;
- marché / EUR/USD : **+0,65** ;
- valeur / rentabilité : **−0,74**.

Sur les fenêtres glissantes, la corrélation avec le facteur de marché reste élevée et positive. Les autres corrélations varient davantage et changent parfois de signe.

## Régression OLS

Les facteurs sont standardisés avec les moyennes et écarts-types de l’entraînement. L’OLS atteint un **R² de 93,84 %** et un **R² ajusté de 93,52 %** sur l’entraînement.

Sur la validation finale :

| Modèle | RMSE | MAE |
| --- | ---: | ---: |
| OLS | 1,38 point | 1,10 point |
| Modèle naïf | 3,65 points | 2,88 points |

Les deux erreurs de l’OLS diminuent d’environ 62 % par rapport au modèle naïf.

### Coefficients et significativité

Les erreurs-types sont corrigées avec Newey–West (HAC, trois retards). Les coefficients mesurent l’association avec le rendement excédentaire pour une hausse d’un écart-type du facteur, les autres facteurs étant maintenus constants.

| Variable | Coefficient OLS | p-value HAC | Résultat à 5 % |
| --- | ---: | ---: | --- |
| `market_excess` | +0,0594 | < 0,0001 | Significatif |
| `size` | −0,0080 | < 0,0001 | Significatif |
| `value` | +0,0022 | 0,3056 | Non significatif |
| `profitability` | −0,0023 | 0,1307 | Non significatif |
| `investment` | +0,0009 | 0,5150 | Non significatif |
| `momentum` | −0,0029 | 0,0324 | Significatif |
| `eurusd_return` | −0,0237 | < 0,0001 | Significatif |
| `yield_10y_change` | −0,0016 | 0,2488 | Non significatif |
| `yield_2y_change` | +0,0022 | 0,1116 | Non significatif |

Le marché est le facteur dominant : +1 écart-type est associé à **+5,94 points** de rendement estimé. Pour l’EUR/USD, l’association est de **−2,37 points**. Le momentum est le facteur le plus proche du seuil de 5 % parmi les coefficients significatifs (`p = 0,0324`).

## Diagnostics des résidus

Les diagnostics sont réalisés sur les résidus de l’échantillon d’entraînement.

### Autocorrélation : test de Ljung–Box

| Horizon | Statistique | p-value | Conclusion |
| --- | ---: | ---: | --- |
| 3 mois | 1,7448 | 0,6270 | Pas de rejet de l’absence d’autocorrélation |
| 6 mois | 3,5890 | 0,7321 | Pas de rejet de l’absence d’autocorrélation |

### Hétéroscédasticité : test de White

| Version du test | Statistique | p-value | Conclusion |
| --- | ---: | ---: | --- |
| White LM | 47,3804 | 0,7258 | Pas de rejet de l’homoscédasticité |
| White F | 0,8299 | 0,7798 | Pas de rejet de l’homoscédasticité |

Les p-values sont donc supérieures à 5 %. Les résidus ne présentent pas, dans les tests retenus, d’autocorrélation détectable jusqu’à six mois ni d’hétéroscédasticité détectable. La correction HAC reste utilisée pour obtenir une inférence prudente.

## Test de Wald conjoint

Le test de Wald, avec correction HAC, évalue :

`H0 : les neuf coefficients factoriels sont simultanément nuls`.

- Statistique F : **367,7437** ;
- p-value : **5,222 × 10⁻¹¹⁰** ;
- conclusion : rejet de H0 au seuil de 5 %.

Les neuf facteurs sont donc significatifs collectivement, même si certains ne le sont pas individuellement.

## Comparaison avec Ridge

Ridge pénalise l’amplitude des neuf coefficients standardisés. La validation temporelle teste **50 valeurs de `alpha`**, sur **cinq périodes**, avec des fenêtres de validation de **24 mois**. Les 20 % de mois les plus récents restent réservés à la comparaison finale.

La RMSE moyenne de validation est minimale pour **`alpha = 0,0001`**, la plus petite valeur testée. Cette valeur donne un modèle presque équivalent à l’OLS. Pour étudier l’effet d’une pénalisation plus marquée, le notebook retient ensuite manuellement **`alpha = 5`**.

### Résultats Ridge avec `alpha = 5`

| Modèle | R² entraînement | R² ajusté entraînement | RMSE validation | MAE validation |
| --- | ---: | ---: | ---: | ---: |
| Ridge | 93,55 % | 93,22 % | 1,39 point | 1,14 point |
| OLS | 93,84 % | 93,52 % | 1,38 point | 1,10 point |
| Modèle naïf | — | — | 3,65 points | 2,88 points |

Ridge reste nettement meilleur que le modèle naïf, mais l’OLS conserve un léger avantage sur cette validation.

| Variable | Coefficient OLS | Coefficient Ridge (`alpha = 5`) |
| --- | ---: | ---: |
| `market_excess` | +0,0594 | +0,0548 |
| `size` | −0,0080 | −0,0082 |
| `value` | +0,0022 | +0,0042 |
| `profitability` | −0,0023 | −0,0015 |
| `investment` | +0,0009 | −0,0005 |
| `momentum` | −0,0029 | −0,0036 |
| `eurusd_return` | −0,0237 | −0,0207 |
| `yield_10y_change` | −0,0016 | −0,0018 |
| `yield_2y_change` | +0,0022 | +0,0024 |

La pénalisation réduit notamment l’exposition au marché de **+5,94 à +5,48 points** et l’exposition à l’EUR/USD de **−2,37 à −2,07 points** pour une hausse d’un écart-type. Elle peut aussi redistribuer les poids entre facteurs corrélés : le coefficient de valeur augmente et celui de l’investissement change de signe tout en restant proche de zéro.

## Expositions dans le temps

Les coefficients OLS sont réestimés sur des fenêtres glissantes de **60 mois**, avec la même standardisation que sur l’entraînement.

- L’exposition au marché reste positive et augmente approximativement de **+0,050 en 2012** à **+0,066 en fin de période**.
- L’exposition à l’EUR/USD reste négative : elle passe approximativement de **−0,019** au début à **−0,033 vers 2018–2019**, puis remonte vers **−0,025**.
- Les autres expositions sont plus faibles et plus volatiles, avec des changements de signe.

## Sources et limites

- Prix de clôture de `^STOXX50E` : [Yahoo Finance](https://finance.yahoo.com/quote/%5ESTOXX50E/) et [STOXX](https://stoxx.com/index/sx5e/) ;
- Facteurs européens de Fama–French et Momentum : [Kenneth R. French Data Library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/Data_Library.html) ;
- EUR/USD et courbes souveraines AAA : [ECB Data Portal](https://data.ecb.europa.eu/).



## Interprétation des résultats

Le **R² OLS de 93,84 %** est très élevé sur l’échantillon d’entraînement : les neuf facteurs expliquent une grande partie de la dispersion mensuelle de l’EURO STOXX 50 dans cette période. Il ne faut toutefois pas le lire comme une preuve de qualité prédictive. Les facteurs sont observés sur les mêmes mois que la cible et le R² est calculé sur les 188 mois utilisés pour estimer le modèle.

La validation finale est donc plus informative : l’OLS obtient une RMSE de **1,38 point** et une MAE de **1,10 point**, contre 3,65 et 2,88 points pour le modèle naïf. Le modèle apporte ainsi un gain important sur cette période de validation, mais il ne s’agit pas d’un backtest de trading strictement hors échantillon.

## Corrélations glissantes

La corrélation glissante est calculée sur des fenêtres de **60 mois** entre le rendement excédentaire et chacun des neuf facteurs. Le notebook `01_donnees_et_ols.ipynb` affiche désormais un tableau donnant, pour chaque facteur, le minimum, le maximum et la dernière corrélation glissante, en plus du graphique complet.

La lecture des sorties du notebook est la suivante :

- la corrélation avec `market_excess` reste positive et élevée sur les fenêtres observées ;
- les corrélations avec les autres facteurs sont plus instables et peuvent changer de signe ;
- une corrélation glissante décrit une association bivariée locale ; elle ne mesure pas l’exposition partielle du modèle OLS et ne permet pas d’inférer une causalité.

## Pourquoi choisir `alpha = 5` ?

La validation temporelle teste 50 valeurs logarithmiques entre **0,0001 et 1 000**, sur cinq plis chronologiques de 24 mois. La RMSE moyenne est minimale pour **`alpha = 0,0001`**, la plus petite valeur testée : le réglage statistiquement préféré est donc presque équivalent à l’OLS.

Le notebook retient ensuite manuellement **`alpha = 5`** comme expérience de régularisation visible, et non comme optimum automatique. Ce choix permet de mesurer l’effet d’une pénalisation plus forte sur les coefficients corrélés, tout en conservant une performance proche de l’OLS sur la validation : RMSE de 1,39 contre 1,38 point.

## Limites économétriques et données

- **Prévision contemporaine.** Les facteurs explicatifs sont observés sur les mêmes mois que le rendement de l’indice. Le modèle est donc surtout un modèle d’attribution/exposition conditionnelle, pas un modèle de prévision disponible en début de mois.
- **R² d’entraînement.** Le R² élevé est calculé sur l’échantillon d’estimation et peut surestimer la performance hors échantillon ; les erreurs de validation doivent être privilégiées.
- **Échantillon limité.** 235 observations mensuelles représentent une période longue mais un nombre de points encore limité pour neuf facteurs, des tests individuels et des tests de stabilité.
- **Tests multiples.** Neuf coefficients sont testés séparément. La significativité de `momentum` à `p = 0,0324` doit être interprétée avec prudence si aucune correction des tests multiples n’est appliquée.
- **Diagnostics.** Les p-values de Ljung–Box et de White ne rejettent pas les hypothèses nulles, mais ces tests ont une puissance limitée sur un échantillon mensuel de cette taille. L’absence de rejet ne prouve pas l’absence d’autocorrélation ou d’hétéroscédasticité.
- **Correction HAC.** Newey–West est utilisé avec trois retards ; ce choix couvre une courte dépendance mensuelle mais ne garantit pas la robustesse à toutes les formes de dépendance temporelle.
- **Fenêtres glissantes.** Deux fenêtres de 60 mois successives partagent 59 observations. Les coefficients successifs sont donc fortement dépendants et ne constituent pas une série de 176 estimations indépendantes.
- **Choix de Ridge.** `alpha = 5` est un choix pédagogique et économique pour visualiser la contraction des coefficients ; ce n’est pas le minimum de la validation temporelle.
- **Sources et conventions.** Yahoo Finance, Kenneth French et la BCE n’utilisent pas nécessairement les mêmes conventions de calendrier, de valorisation ou de révision. Les résultats peuvent varier après une nouvelle extraction.
- **Causalité.** Les coefficients et corrélations décrivent des associations conditionnelles. Ils ne démontrent pas qu’un facteur cause les rendements de l’EURO STOXX 50.

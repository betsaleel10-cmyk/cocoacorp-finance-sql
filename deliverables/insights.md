# Document Insights — Finance Analytics Barry Callebaut Africa

Synthèse des réponses aux 15 questions business (mail manager, voir `SQL - Analyse Finance
Barry Callebaut Africa.docx`), obtenues via les requêtes SQL de `sql/queries/`. Résultats
détaillés exportés en CSV dans `deliverables/results/`. Données 100 % fictives.

## 1. Vue d'ensemble — dernière année fiscale clôturée (FY2025)

- Chiffre d'affaires total : **3 383,4 M$**
- EBIT total : **328,71 M$**
- 44 mois d'actuals sont clôturés au total, dont **12/12 pour FY2025**. FY2026 a 8 mois
  clôturés (jusqu'à août) et **4 mois restent en forecast** (sept-déc 2026).

## 2. Rentabilité par site

- **Marge EBIT moyenne** : San Pedro (CIV-SPY) en tête avec 11,21 %, suivi de Tema (10,70 %),
  Lagos (10,39 %) et Douala (10,34 %). Abidjan (CIV-ABJ) ferme la marche à 9,44 % malgré le
  plus gros volume — son empreinte de coûts fixes (Factory Costs) est proportionnellement
  plus lourde.
- **ROIC moyen** : même classement — San Pedro (28,19 %), Tema (26,74 %), Douala (25,86 %),
  Lagos (25,59 %), Abidjan (24,00 %). San Pedro est structurellement le site le plus rentable
  du portefeuille africain.
- **Top 3 trimestres EBIT** : Abidjan FY2026-Q2 (31,00 M$), Tema FY2025-Q4 (29,78 M$),
  Abidjan FY2024-Q4 (28,81 M$).

## 3. Impact de la crise du cours du cacao

- Le **coût moyen de la fève** a plus que doublé entre 2023 et son pic en 2024 (~3 300 $/t →
  ~7 600-7 800 $/t selon le site), avant de refluer progressivement en 2025 (~6 600-6 800 $/t)
  puis en 2026 (~5 450-5 540 $/t, 8 premiers mois). La trajectoire est quasi identique sur les
  5 sites, confirmant un choc de marché (pas un effet spécifique à un site).
- Malgré ce choc, la marge EBIT et le ROIC ne se sont dégradés que modérément (ex. Abidjan :
  marge EBIT 10,26 % en 2023 → 8,70 % en 2025), ce qui confirme la discipline de coûts
  évoquée dans le narratif business.

## 4. Utilisation de la capacité de broyage

- Les 3 sites broyeurs opéraient **quasi à pleine capacité en 2023** (98,9 % à 99,3 %), avant
  de reculer nettement en 2024 (~89-90 %) sous l'effet probable du coût d'approvisionnement,
  puis de se redresser partiellement en 2025 (~92-93 %).
- Le taux 2026 affiché (~65-68 %) est **à interpréter avec prudence** : seuls 8 mois
  d'actuals sont disponibles pour 2026, comparés à une capacité annuelle pleine — le taux
  réel en rythme annualisé est probablement proche des niveaux 2025.

## 5. Budget vs Réalisé

- **Toutes les catégories de coûts, sur tous les sites, sont en dépassement budgétaire** —
  aucune ligne n'est sous le budget. Le dépassement va de +1,4 % (Lagos SG&A) à +4,5 %
  (Abidjan Factory Costs).
- Les plus gros dépassements en valeur et en % concernent **Abidjan – Factory Costs**
  (+3,43 M$, +4,5 %) et **Abidjan – Supply Chain Costs** (+0,91 M$, +3,8 %) : c'est le site
  qui mérite le suivi budgétaire le plus rapproché.
- La répartition des coûts réalisés (`12_repartition_couts_categorie_site`) confirme que
  **Factory Costs domine la structure de coûts des 3 sites broyeurs** (52 à 79 M$), tandis que
  **Supply Chain Costs est le premier poste des 2 sites non-broyeurs** (Douala, Lagos), qui
  n'ont logiquement aucune ligne Factory Costs.

## 6. Durabilité

- Le **taux de certification durable** progresse de façon quasi uniforme sur tous les sites :
  ~62 % (2023) → ~71 % (2024) → ~80 % (2025) → ~87-88 % (2026, 8 mois). La trajectoire est
  cohérente avec l'objectif d'amélioration continue mentionné dans le narratif.

## 7. CAPEX

- **Abidjan concentre le plus de CAPEX approuvé** : 4 projets pour 14,89 M$, devant Tema
  (9,01 M$), San Pedro (7,59 M$), Lagos (2,94 M$) et Douala (1,00 M$, 2 projets seulement).
- Sur 45,28 M$ demandés au total : **78,2 % ont été approuvés** (35,42 M$), **11,9 % restent
  en attente**, et **0 % ont été rejetés** — aucun projet du jeu de données n'a le statut
  "Rejected". Les ~9,9 % restants correspondent à des montants approuvés en-dessous du
  montant demandé sur des projets déjà validés (approbation partielle), pas à des rejets.

## 8. Qualité des données

- Contrôle explicite (question 13) : **aucune anomalie détectée** — tous les mois de la
  fenêtre de forecast (sept-déc 2026) ont bien un `Forecast_USD` renseigné pour chaque
  site/catégorie de coût attendue. Le dataset est fiable sur ce point.

## 9. Segmentation de performance

- La segmentation en terciles (Faible/Moyen/Élevé, 75 trimestres site x trimestre) montre que
  **Abidjan et Tema concentrent la quasi-totalité des trimestres "Élevé"**, tandis que
  **Douala et Lagos concentrent la quasi-totalité des trimestres "Faible"** — cohérent avec
  leur profil "Sourcing Hub"/"Export Entity" sans broyage, donc une base d'EBIT structurellement
  plus faible en valeur absolue (pas nécessairement en marge).

---

## Recommandations pour la direction Finance Afrique

1. **Resserrer le contrôle budgétaire sur Abidjan**, seul site en dépassement systématique
   > 4 % sur deux catégories (Factory, Supply Chain) — investiguer les causes (fret ? mix
   volume ?) avant la clôture FY2026.
2. **Documenter/analyser le repli d'utilisation de la capacité de broyage en 2024**
   (-10 pts vs 2023) pour vérifier si c'est un choix délibéré (réaction au coût de la fève) ou
   une contrainte opérationnelle — pertinent pour arbitrer les futurs CAPEX d'expansion.
3. **Capitaliser sur le modèle San Pedro** (meilleure marge EBIT et ROIC du portefeuille) pour
   identifier des bonnes pratiques transférables aux autres sites broyeurs.
4. **Accélérer les 11,9 % de CAPEX en attente** (~5,4 M$), notamment sur les sites les moins
   dotés (Douala), pour soutenir la trajectoire de durabilité et de compétitivité coûts.
5. **Poursuivre la trajectoire de certification durable** — la progression est linéaire et
   homogène sur tous les sites ; aucun site n'est en retard notable, donc pas d'action
   corrective urgente sur cet axe.

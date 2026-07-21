# Analyse des métriques et choix de dashboards

## Panels réalisés
1. Top 9 valeurs WEAPON (bar chart) — fréquence des systèmes d'armes cités.
2. Top valeurs MIL_UNIT (bar chart) — fréquence des unités combattantes citées.
3. Heatmap WEAPON × mois — densité temporelle des mentions par arme.
4. Volume annuel empilé par type d'arme (2022–2026).
5. Word cloud MIL_ORG — organisations militaires les plus citées.

## Pourquoi ces choix
- Les bar charts "Top N" répondent directement à la question du cours
  ("quelles armes / unités apparaissent le plus").
- La heatmap et le graphique annuel permettent de répondre à
  "comment cela évolue dans le temps".
- Le word cloud MIL_ORG donne une lecture rapide du biais de source.

## Limite identifiée
Certaines entités apparaissent en double du fait de variations de casse et de
nombre (ex. `army` / `Army`, `brigade` / `brigades`, `battlegroup` /
`Battlegroup`, `Russian armed forces` / `Russian Armed Forces`). Cela dilue
les comptages réels dans les agrégations `terms`. Piste de correction :
normalisation (lowercase + lemmatisation légère) au niveau du lexique ou en
post-traitement avant indexation Elasticsearch.

# Note de renseignement (brouillon)

**Source** : TASS, média d'État russe — biais éditorial fort à prendre en
compte ; les données reflètent ce que la source affirme, non une vérité
vérifiée indépendamment.

**Constat principal** : sur la période couverte, les mentions se concentrent
fortement autour du "Defense Ministry" et des "Russian Armed Forces", ce qui
est cohérent avec l'origine russe de la source — l'appareil militaire russe
est la référence institutionnelle par défaut du corpus. Les entités
ukrainiennes et occidentales (NATO, Ukrainian armed forces) apparaissent mais
en moindre proportion, probablement traitées comme "camp adverse" dans la
narration.

**Sur les armements**, les drones dominent nettement le corpus, ce qui reflète
la place prise par cette arme dans la couverture médiatique du conflit sur la
période, devant les chars et l'artillerie classique.

**Sur la temporalité**, le volume de mentions d'armements présente un pic
autour de 2023 puis décroît progressivement — à interpréter avec prudence :
cela peut traduire une évolution réelle de l'intensité du conflit, ou un
changement de ligne éditoriale / de volume de publication de TASS sur la
période récente. Ne pas conclure à une désescalade réelle sans recoupement
avec d'autres sources.

*(à compléter avec vos propres observations et chiffres exacts issus de vos dashboards)*

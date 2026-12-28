# Pipeline des taxis de New York

J'ai construit ce projet pour m'entraîner au métier de data engineer, avec les courses
des taxis jaunes de New York de 2025 (un fichier Parquet par mois).

## Le problème

Il y a beaucoup de données (environ 48 millions de courses) et elles ne sont pas toutes
correctes : des montants négatifs, des arrivées avant le départ, des distances de plusieurs
centaines de miles. Si on calcule directement dessus, les chiffres sont faux.

Le but est d'obtenir pour chaque jour : le nombre de courses, le chiffre d'affaires,
la distance moyenne et les pourboires.

## Comment ça marche

```
bronze  ->  silver  ->  qualité  ->  gold  ->  PostgreSQL  ->  dbt
```

- **bronze** : je télécharge les fichiers et je les garde sans les modifier, dans un stockage
  compatible S3 (SeaweedFS).
- **silver** : je nettoie avec Polars. Les mauvaises lignes ne sont pas supprimées, elles vont
  en quarantaine avec la raison du rejet.
- **qualité** : je contrôle les données propres avec Great Expectations.
- **gold** : un résumé par jour.
- **PostgreSQL** : la table finale. Si je relance, les lignes sont mises à jour, pas doublées.
- **dbt** : une vue avec les totaux par mois, et des tests dessus.

Airflow lance les étapes dans l'ordre. J'ai aussi fait une version avec Prefect pour comparer.

## Les règles de nettoyage

Je rejette une course si :

1. elle arrive avant de partir ;
2. elle n'est pas dans le mois du fichier ;
3. le prix est négatif ;
4. la distance et le prix sont à zéro ou moins ;
5. elle fait plus de 100 miles.

Ce sont mes choix. Dans une entreprise, je les ferais valider par le métier.

## Les résultats

- 45 861 786 courses propres
- 2 860 816 courses en quarantaine (environ 5,9 %)
- 365 jours dans la table finale

J'ai aussi refait le résumé par jour avec quatre outils, pour comparer. Les résultats sont
identiques. Temps médian sur mon PC (3 essais) : PySpark 6,1 s, Polars 6,5 s, Dask 8,1 s,
Pandas 13 s. Ce n'est valable que pour ma machine et ce calcul.

## Les difficultés que j'ai eues

- La CI était rouge parce qu'il manquait pandas dans `requirements.txt`. Sur mon PC tout
  marchait, car il était déjà installé.
- Dans Docker, Airflow ne trouvait pas le stockage : `localhost` désigne le conteneur
  lui-même. Il fallait `host.docker.internal`.
- En juin, des doublons bloquaient le contrôle qualité. J'en ai fait un avertissement.

## Ce qu'on pourrait améliorer

- Comprendre pourquoi le taux de rejet de décembre (1,1 %) est si différent des autres mois.
- Mettre le projet sur un vrai cloud : pour l'instant tout tourne sur mon PC.
- Déployer automatiquement (il y a une CI, mais pas de CD).

## Pour le lancer

Il faut Python 3.12, Docker, un conteneur SeaweedFS (port 8333) et un PostgreSQL (port 5433).
Copier `.env.example` en `.env` et mettre ses propres valeurs.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python src\pipeline.py
python src\gold.py
python src\gold_postgres.py
pytest -q
```

Airflow (créer `airflow\.env` avec `host.docker.internal` à la place de `localhost`) :

```powershell
cd airflow
docker compose up -d
```

L'interface est sur http://localhost:8081.

Prefect :

```powershell
$env:PYTHONPATH = "src"
python orchestration\flow_prefect.py
```

dbt (dans un environnement à part) :

```powershell
python -m venv .venv-dbt
.\.venv-dbt\Scripts\Activate.ps1
pip install dbt-core==1.12.8 dbt-postgres==1.11.0
$env:DBT_USER = "..."
$env:DBT_PASSWORD = "..."
$env:DBT_DBNAME = "nyc_taxi"
cd dbt_taxi
dbt run --profiles-dir .
dbt test --profiles-dir .
```

# Lueur de Nana — Projet NoSQL

Catalogue de produits e-commerce (bougies artisanales) sur MongoDB Atlas.
Projet realise dans le cadre du cours NoSQL — Bachelor 3 Cybersecurite.

## Contenu

- `seed_database.py` : definition du catalogue (12 produits, 30 clients, ~200 avis) et remplissage de la base
- `demo_requetes.py` : execution des 15 requetes repondant aux besoins utilisateurs
- `app_streamlit.py` : application web (catalogue filtrable, avis, tableau de bord)
- `api_flask.py` : API REST exposant les donnees en JSON

## Installation

```
conda create -n projet_nosql python=3.11 -y
conda activate projet_nosql
pip install pymongo streamlit pandas flask
```

## Configuration

Copier `config_exemple.py` sous le nom `config.py` et y renseigner la chaine
de connexion MongoDB Atlas. Ce fichier est exclu du depot (`.gitignore`) :
les identifiants ne sont jamais versionnes.

## Utilisation

```
python seed_database.py        # remplit la base
python demo_requetes.py        # demontre les 15 requetes
streamlit run app_streamlit.py # application web (localhost:8501)
python api_flask.py            # API REST (localhost:5001)
```

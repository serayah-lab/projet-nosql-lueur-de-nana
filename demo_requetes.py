# Execution des 15 requetes du projet (une par besoin utilisateur).
# Usage : python demo_requetes.py

from pymongo import MongoClient, ASCENDING, DESCENDING

# La chaîne de connexion est lue depuis config.py (non versionné, cf. .gitignore)
from config import MONGO_URI

DB_NAME = "lueur_de_nana"


# Petites fonctions d'affichage
def titre(numero, role, besoin):
    print("\n" + "=" * 70)
    print(f"BESOIN {numero} ({role}) : {besoin}")
    print("=" * 70)


def afficher(documents):
    """Affiche une liste de documents de façon lisible."""
    documents = list(documents)
    if not documents:
        print("  (aucun résultat)")
        return
    for doc in documents:
        doc.pop("_id", None)
        ligne = " | ".join(
            f"{cle}: {round(valeur, 2) if isinstance(valeur, float) else valeur}"
            for cle, valeur in doc.items()
        )
        print("  -", ligne)


def executer_les_requetes(db):
    # ==================================================================
    # PARTIE A — BESOINS DES CLIENTS DE LA BOUTIQUE
    # ==================================================================

    # ------------------------------------------------------------------
    titre(1, "client", "Quelles bougies parfumées sont disponibles à l'achat ?")
    # filtre catégorie + stock, projection sur les champs utiles
    resultat = db.products.find(
        {"category_id": "cat_bougies_parfumees", "stock": {"$gt": 0}},
        {"name": 1, "price": 1, "stock": 1},
    )
    afficher(resultat)

    # ------------------------------------------------------------------
    titre(2, "client", "Quelles bougies puis-je acheter avec un budget de 20 € ?")
    # prix <= 20, tri croissant
    resultat = db.products.find(
        {"price": {"$lte": 20}},
        {"name": 1, "price": 1},
    ).sort("price", ASCENDING)
    afficher(resultat)

    # ------------------------------------------------------------------
    titre(3, "client", "Je cherche une bougie aux notes boisées.")
    # requête sur un champ imbriqué (notation pointée)
    resultat = db.products.find(
        {"attributes.famille_olfactive": "boisée"},
        {"name": 1, "price": 1, "attributes.parfum": 1},
    )
    afficher(resultat)

    # ------------------------------------------------------------------
    titre(4, "client", "Quelles sont les nouveautés du catalogue ?")
    # 5 produits les plus récents
    resultat = db.products.find(
        {}, {"name": 1, "created_at": 1}
    ).sort("created_at", DESCENDING).limit(5)
    afficher(resultat)

    # ------------------------------------------------------------------
    titre(5, "client", "Quelles sont les 5 bougies les mieux notées ?")
    # top 5 des notes moyennes (produits sans avis exclus)
    resultat = db.products.find(
        {"rating_summary.count": {"$gt": 0}},
        {"name": 1, "rating_summary": 1},
    ).sort("rating_summary.average", DESCENDING).limit(5)
    afficher(resultat)

    # ------------------------------------------------------------------
    titre(6, "client", "Je cherche un produit autour de la « vanille ».")
    # recherche insensible à la casse sur nom et description
    resultat = db.products.find(
        {"$or": [
            {"name": {"$regex": "vanille", "$options": "i"}},
            {"description": {"$regex": "vanille", "$options": "i"}},
        ]},
        {"name": 1, "description": 1},
    )
    afficher(resultat)

    # ------------------------------------------------------------------
    titre(7, "client", "Je veux une bougie qui dure au moins 60 heures.")
    # durée >= 60h (champ présent uniquement sur les bougies parfumées)
    resultat = db.products.find(
        {"attributes.duree_combustion_h": {"$gte": 60}},
        {"name": 1, "price": 1, "attributes.duree_combustion_h": 1},
    )
    afficher(resultat)

    # ------------------------------------------------------------------
    titre(8, "client", "Que pensent les clients de la bougie Feu de Bois ?")
    # 5 avis les plus utiles + nom de l'auteur ($lookup sur users)
    resultat = db.reviews.aggregate([
        {"$match": {"product_id": "prod_0001"}},
        {"$sort": {"helpful_votes": DESCENDING}},
        {"$limit": 5},
        {"$lookup": {
            "from": "users",
            "localField": "user_id",
            "foreignField": "_id",
            "as": "auteur",
        }},
        {"$unwind": "$auteur"},
        {"$project": {"auteur": "$auteur.name", "rating": 1,
                      "title": 1, "helpful_votes": 1}},
    ])
    afficher(resultat)

    # ------------------------------------------------------------------
    titre(9, "client", "Quelles bougies offrir pour Noël ?")
    # recherche dans le tableau tags
    resultat = db.products.find(
        {"tags": {"$in": ["noël", "cadeau"]}},
        {"name": 1, "price": 1, "tags": 1},
    )
    afficher(resultat)

    # ------------------------------------------------------------------
    titre(10, "client", "Quelles bougies sont en cire 100 % végétale ?")
    # cires végétales : soja ou colza
    resultat = db.products.find(
        {"attributes.type_cire": {"$in": ["soja", "colza"]}},
        {"name": 1, "attributes.type_cire": 1},
    )
    afficher(resultat)

    # ==================================================================
    # PARTIE B — BESOINS DE LA GÉRANTE DE LA BOUTIQUE
    # ==================================================================

    # ------------------------------------------------------------------
    titre(11, "gérante", "Quels produits dois-je réapprovisionner en priorité ?")
    # stock faible ou nul, du plus urgent au moins urgent
    resultat = db.products.find(
        {"stock": {"$lt": 25}},
        {"name": 1, "stock": 1},
    ).sort("stock", ASCENDING)
    afficher(resultat)

    # ------------------------------------------------------------------
    titre(12, "gérante", "Quelle est la note moyenne et le prix moyen par catégorie ?")
    # $group par catégorie (moyennes de prix et de notes)
    resultat = db.products.aggregate([
        {"$group": {
            "_id": "$category_name",
            "prix_moyen": {"$avg": "$price"},
            "note_moyenne": {"$avg": "$rating_summary.average"},
            "nombre_produits": {"$sum": 1},
        }},
        {"$project": {
            "categorie": "$_id", "_id": 0,
            "prix_moyen": 1, "note_moyenne": 1, "nombre_produits": 1,
        }},
    ])
    afficher(resultat)

    # ------------------------------------------------------------------
    titre(13, "gérante", "Qui sont mes 5 clients les plus actifs (en nombre d'avis) ?")
    # nombre d'avis par client + $lookup pour le nom
    resultat = db.reviews.aggregate([
        {"$group": {"_id": "$user_id", "nombre_avis": {"$sum": 1}}},
        {"$sort": {"nombre_avis": DESCENDING}},
        {"$limit": 5},
        {"$lookup": {
            "from": "users",
            "localField": "_id",
            "foreignField": "_id",
            "as": "client",
        }},
        {"$unwind": "$client"},
        {"$project": {"_id": 0, "client": "$client.name",
                      "ville": "$client.city", "nombre_avis": 1}},
    ])
    afficher(resultat)

    # ------------------------------------------------------------------
    titre(14, "gérante", "Quels produits sont les plus ajoutés en favoris ?")
    # $unwind sur favorites puis comptage par produit
    resultat = db.users.aggregate([
        {"$unwind": "$favorites"},
        {"$group": {"_id": "$favorites", "nombre_favoris": {"$sum": 1}}},
        {"$sort": {"nombre_favoris": DESCENDING}},
        {"$limit": 5},
        {"$lookup": {
            "from": "products",
            "localField": "_id",
            "foreignField": "_id",
            "as": "produit",
        }},
        {"$unwind": "$produit"},
        {"$project": {"_id": 0, "produit": "$produit.name",
                      "nombre_favoris": 1}},
    ])
    afficher(resultat)

    # ------------------------------------------------------------------
    titre(15, "gérante", "Comment se répartissent les notes laissées par les clients ?")
    # répartition des notes de 1 à 5
    resultat = db.reviews.aggregate([
        {"$group": {"_id": "$rating", "nombre_avis": {"$sum": 1}}},
        {"$sort": {"_id": ASCENDING}},
        {"$project": {"etoiles": "$_id", "_id": 0, "nombre_avis": 1}},
    ])
    afficher(resultat)


def main():
    client = MongoClient(MONGO_URI)
    client.admin.command("ping")
    db = client[DB_NAME]
    print(f"Connecte a la base {DB_NAME}.")
    executer_les_requetes(db)
    print("\nFin de la demonstration : 15 besoins, 15 requetes.")


if __name__ == "__main__":
    main()

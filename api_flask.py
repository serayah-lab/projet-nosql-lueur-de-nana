# API REST de la boutique (donnees en JSON).
# Usage : python api_flask.py puis http://localhost:5001/products
# Endpoints : /products (filtres max_price, famille, en_stock), /products/<id>,
# /products/<id>/reviews, /search?q=..., /stats/categories, /stats/ratings

from flask import Flask, jsonify, request
from pymongo import MongoClient, ASCENDING, DESCENDING

# La chaîne de connexion est lue depuis config.py (non versionné, cf. .gitignore)
from config import MONGO_URI

DB_NAME = "lueur_de_nana"

app = Flask(__name__)
app.json.ensure_ascii = False  # pour afficher correctement les accents

client = MongoClient(MONGO_URI)
db = client[DB_NAME]


@app.get("/")
def accueil():
    """Page d'accueil : liste les endpoints disponibles."""
    return jsonify({
        "message": "API Lueur de Nana - liste des endpoints ci-dessous",
        "endpoints": [
            "/products", "/products?max_price=20&famille=boisée&en_stock=1",
            "/products/prod_0001", "/products/prod_0001/reviews",
            "/search?q=vanille", "/stats/categories", "/stats/ratings",
        ],
    })


@app.get("/products")
def liste_produits():
    """Le catalogue, avec filtres optionnels passés dans l'URL."""
    filtre = {}
    if "max_price" in request.args:
        filtre["price"] = {"$lte": float(request.args["max_price"])}
    if "famille" in request.args:
        filtre["attributes.famille_olfactive"] = request.args["famille"]
    if request.args.get("en_stock") == "1":
        filtre["stock"] = {"$gt": 0}

    produits = list(db.products.find(filtre).sort("price", ASCENDING))
    return jsonify({"count": len(produits), "results": produits})


@app.get("/products/<product_id>")
def un_produit(product_id):
    """La fiche complète d'un produit."""
    produit = db.products.find_one({"_id": product_id})
    if produit is None:
        return jsonify({"erreur": "Produit introuvable"}), 404
    return jsonify(produit)


@app.get("/products/<product_id>/reviews")
def avis_produit(product_id):
    """Les avis d'un produit, avec le nom de leur auteur ($lookup)."""
    avis = list(db.reviews.aggregate([
        {"$match": {"product_id": product_id}},
        {"$sort": {"helpful_votes": DESCENDING}},
        {"$lookup": {"from": "users", "localField": "user_id",
                     "foreignField": "_id", "as": "auteur"}},
        {"$unwind": "$auteur"},
        {"$project": {"_id": 0, "auteur": "$auteur.name", "rating": 1,
                      "title": 1, "comment": 1, "helpful_votes": 1}},
    ]))
    return jsonify({"product_id": product_id, "count": len(avis),
                    "results": avis})


@app.get("/search")
def recherche():
    """Recherche par mot-clé dans le nom, la description et les tags."""
    mot_cle = request.args.get("q", "")
    if not mot_cle:
        return jsonify({"erreur": "Ajoute ?q=mot_cle à l'URL"}), 400
    produits = list(db.products.find({"$or": [
        {"name": {"$regex": mot_cle, "$options": "i"}},
        {"description": {"$regex": mot_cle, "$options": "i"}},
        {"tags": {"$regex": mot_cle, "$options": "i"}},
    ]}))
    return jsonify({"query": mot_cle, "count": len(produits),
                    "results": produits})


@app.get("/stats/categories")
def stats_categories():
    """Note moyenne, prix moyen et nombre de produits par catégorie."""
    stats = list(db.products.aggregate([
        {"$group": {"_id": "$category_name",
                    "prix_moyen": {"$avg": "$price"},
                    "note_moyenne": {"$avg": "$rating_summary.average"},
                    "nombre_produits": {"$sum": 1}}},
        {"$project": {"categorie": "$_id", "_id": 0, "prix_moyen": 1,
                      "note_moyenne": 1, "nombre_produits": 1}},
    ]))
    return jsonify(stats)


@app.get("/stats/ratings")
def stats_notes():
    """Répartition des notes de 1 à 5 étoiles."""
    notes = list(db.reviews.aggregate([
        {"$group": {"_id": "$rating", "nombre_avis": {"$sum": 1}}},
        {"$sort": {"_id": ASCENDING}},
        {"$project": {"etoiles": "$_id", "_id": 0, "nombre_avis": 1}},
    ]))
    return jsonify(notes)


if __name__ == "__main__":
    app.run(debug=True, port=5001)

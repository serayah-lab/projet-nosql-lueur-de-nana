# Remplissage de la base Lueur de Nana : categories, produits, clients, avis.
# Usage : python seed_database.py (la connexion est lue dans config.py)

import random
from datetime import datetime, timedelta

# La chaîne de connexion est lue depuis config.py (non versionné, cf. .gitignore)
from config import MONGO_URI

DB_NAME = "lueur_de_nana"

random.seed(42)  # pour obtenir toujours les mêmes données (reproductible)

# les catégories
CATEGORIES = [
    {"_id": "cat_bougies", "name": "Bougies", "slug": "bougies",
     "description": "Toutes nos bougies artisanales", "parent": None},
    {"_id": "cat_bougies_parfumees", "name": "Bougies parfumées",
     "slug": "bougies-parfumees",
     "description": "Bougies parfumées coulées à la main", "parent": "cat_bougies"},
    {"_id": "cat_bougies_decoratives", "name": "Bougies décoratives",
     "slug": "bougies-decoratives",
     "description": "Bougies sculptées non parfumées", "parent": "cat_bougies"},
]

# le catalogue : 12 bougies définies à la main
PRODUITS = [
    # --- 9 bougies parfumées (parfums, tailles et cires variés) ---
    {"_id": "prod_0001", "name": "Bougie Feu de Bois",
     "price": 24.90, "stock": 85,
     "category_id": "cat_bougies_parfumees", "category_name": "Bougies parfumées",
     "description": "Bougie artisanale à la cire de soja, notes boisées et ambrées.",
     "tags": ["hiver", "cocooning", "boisé"],
     "attributes": {"parfum": "Feu de Bois", "famille_olfactive": "boisée",
                    "type_cire": "soja", "poids_g": 220,
                    "duree_combustion_h": 45, "nombre_meches": 1,
                    "contenant": "verre ambré"}},
    {"_id": "prod_0002", "name": "Bougie Feu de Bois — Grand format",
     "price": 39.90, "stock": 20,
     "category_id": "cat_bougies_parfumees", "category_name": "Bougies parfumées",
     "description": "Notre best-seller en grand format trois mèches, cire de soja.",
     "tags": ["hiver", "cadeau", "boisé"],
     "attributes": {"parfum": "Feu de Bois", "famille_olfactive": "boisée",
                    "type_cire": "soja", "poids_g": 500,
                    "duree_combustion_h": 90, "nombre_meches": 3,
                    "contenant": "pot en céramique"}},
    {"_id": "prod_0003", "name": "Bougie Vanille Bourbon",
     "price": 19.90, "stock": 60,
     "category_id": "cat_bougies_parfumees", "category_name": "Bougies parfumées",
     "description": "Douce et enveloppante, la vanille de Madagascar dans un écrin de colza.",
     "tags": ["gourmand", "cocooning", "chambre"],
     "attributes": {"parfum": "Vanille Bourbon", "famille_olfactive": "gourmande",
                    "type_cire": "colza", "poids_g": 180,
                    "duree_combustion_h": 38, "nombre_meches": 1,
                    "contenant": "verre transparent"}},
    {"_id": "prod_0004", "name": "Bougie Fleur d'Oranger",
     "price": 22.50, "stock": 45,
     "category_id": "cat_bougies_parfumees", "category_name": "Bougies parfumées",
     "description": "Un bouquet de néroli lumineux, coulé à la main dans notre atelier.",
     "tags": ["printemps", "floral", "salon"],
     "attributes": {"parfum": "Fleur d'Oranger", "famille_olfactive": "florale",
                    "type_cire": "soja", "poids_g": 220,
                    "duree_combustion_h": 48, "nombre_meches": 1,
                    "contenant": "verre ambré"}},
    {"_id": "prod_0005", "name": "Bougie Lavande de Provence",
     "price": 18.90, "stock": 0,
     "category_id": "cat_bougies_parfumees", "category_name": "Bougies parfumées",
     "description": "La garrigue provençale, apaisante et authentique. Cire d'abeille.",
     "tags": ["été", "détente", "provence"],
     "attributes": {"parfum": "Lavande de Provence", "famille_olfactive": "aromatique",
                    "type_cire": "abeille", "poids_g": 180,
                    "duree_combustion_h": 40, "nombre_meches": 1,
                    "contenant": "pot en béton"}},
    {"_id": "prod_0006", "name": "Bougie Cannelle Orange",
     "price": 23.90, "stock": 30,
     "category_id": "cat_bougies_parfumees", "category_name": "Bougies parfumées",
     "description": "L'esprit de Noël : cannelle chaude et zestes d'orange confite.",
     "tags": ["noël", "hiver", "épicé"],
     "attributes": {"parfum": "Cannelle Orange", "famille_olfactive": "épicée",
                    "type_cire": "soja", "poids_g": 220,
                    "duree_combustion_h": 46, "nombre_meches": 1,
                    "contenant": "verre ambré"}},
    {"_id": "prod_0007", "name": "Bougie Monoï des Îles",
     "price": 26.90, "stock": 55,
     "category_id": "cat_bougies_parfumees", "category_name": "Bougies parfumées",
     "description": "Fleur de tiaré et coco : les vacances en flacon, format généreux.",
     "tags": ["été", "exotique", "salle de bain"],
     "attributes": {"parfum": "Monoï des Îles", "famille_olfactive": "florale",
                    "type_cire": "colza", "poids_g": 300,
                    "duree_combustion_h": 60, "nombre_meches": 2,
                    "contenant": "verre transparent"}},
    {"_id": "prod_0008", "name": "Bougie Verveine Fraîche",
     "price": 17.50, "stock": 70,
     "category_id": "cat_bougies_parfumees", "category_name": "Bougies parfumées",
     "description": "Fraîcheur citronnée de la verveine, idéale pour la cuisine.",
     "tags": ["été", "frais", "cuisine"],
     "attributes": {"parfum": "Verveine Fraîche", "famille_olfactive": "fraîche",
                    "type_cire": "soja", "poids_g": 180,
                    "duree_combustion_h": 36, "nombre_meches": 1,
                    "contenant": "verre transparent"}},
    {"_id": "prod_0009", "name": "Bougie Ambre Noir",
     "price": 34.90, "stock": 15,
     "category_id": "cat_bougies_parfumees", "category_name": "Bougies parfumées",
     "description": "Orientale et mystérieuse : ambre, oud et patchouli. Trois mèches.",
     "tags": ["hiver", "oriental", "soirée"],
     "attributes": {"parfum": "Ambre Noir", "famille_olfactive": "orientale",
                    "type_cire": "soja", "poids_g": 400,
                    "duree_combustion_h": 75, "nombre_meches": 3,
                    "contenant": "pot en céramique"}},
    # --- 3 bougies décoratives sculptées (non parfumées : attributs différents !) ---
    {"_id": "prod_0010", "name": "Bougie Torsadée Terracotta — lot de 2",
     "price": 14.50, "stock": 40,
     "category_id": "cat_bougies_decoratives", "category_name": "Bougies décoratives",
     "description": "Paire de bougies torsadées coulées à la main, non parfumées.",
     "tags": ["décoration", "table", "minimaliste"],
     "attributes": {"forme": "torsadée", "couleur": "terracotta",
                    "hauteur_cm": 25, "diametre_cm": 2.2,
                    "quantite_par_lot": 2, "type_cire": "colza"}},
    {"_id": "prod_0011", "name": "Bougie Pilier Blanc Crème",
     "price": 12.90, "stock": 0,
     "category_id": "cat_bougies_decoratives", "category_name": "Bougies décoratives",
     "description": "Pilier intemporel au fini velouté, non parfumé.",
     "tags": ["décoration", "classique", "salon"],
     "attributes": {"forme": "pilier", "couleur": "blanc crème",
                    "hauteur_cm": 15, "diametre_cm": 7,
                    "quantite_par_lot": 1, "type_cire": "soja"}},
    {"_id": "prod_0012", "name": "Bougie Boule Vert Sauge",
     "price": 11.90, "stock": 25,
     "category_id": "cat_bougies_decoratives", "category_name": "Bougies décoratives",
     "description": "Sphère sculptée aux facettes douces, coloris vert sauge.",
     "tags": ["décoration", "moderne", "cadeau"],
     "attributes": {"forme": "boule", "couleur": "vert sauge",
                    "hauteur_cm": 8, "diametre_cm": 8,
                    "quantite_par_lot": 1, "type_cire": "colza"}},
]

# matière première pour clients et avis
PRENOMS = ["Camille", "Léa", "Manon", "Chloé", "Emma", "Sarah", "Julie", "Laura",
           "Lucas", "Hugo", "Nathan", "Théo", "Enzo", "Louis", "Inès", "Jade",
           "Louise", "Zoé", "Nina", "Yasmine", "Sofia", "Clara", "Maxime",
           "Antoine", "Romain", "Karim", "Mehdi", "Paul", "Alice", "Eva"]
NOMS = ["Perrin", "Dubois", "Moreau", "Laurent", "Garcia", "Martinez", "Roux",
        "Fournier", "Girard", "Bonnet", "Dupont", "Lambert", "Fontaine",
        "Rousseau", "Vincent", "Muller", "Lefevre", "Faure", "Mercier", "Blanc"]
VILLES = ["Paris", "Lyon", "Marseille", "Toulouse", "Nantes", "Bordeaux",
          "Lille", "Strasbourg", "Rennes", "Montpellier", "Sartrouville",
          "Versailles", "Nice", "Grenoble", "Tours"]

COMMENTAIRES_POSITIFS = [
    "Le parfum embaume toute la pièce sans être entêtant. Je recommande !",
    "Superbe qualité artisanale, on voit que c'est fait avec soin.",
    "Très belle bougie, la combustion est propre et régulière.",
    "J'ai offert ce produit et il a fait sensation. Merci !",
    "Fidèle à la description, livraison rapide, parfait.",
    "Mon achat préféré de l'année, je rachèterai sans hésiter.",
    "L'odeur est divine et tient très longtemps.",
    "Magnifique sur ma table de salon, tout le monde me demande où je l'ai achetée.",
]
COMMENTAIRES_MOYENS = [
    "Jolie bougie mais le parfum est un peu léger à mon goût.",
    "Correct sans plus, je m'attendais à une odeur plus intense.",
    "Bien mais un peu cher pour la taille.",
    "La cire se consume un peu vite, dommage.",
]
COMMENTAIRES_NEGATIFS = [
    "Déçue, le parfum ne ressemble pas à la description.",
    "Arrivée légèrement abîmée, l'emballage pourrait être renforcé.",
    "La mèche s'éteint toute seule, frustrant.",
]
TITRES_POSITIFS = ["Une merveille", "Très satisfaite", "Coup de cœur",
                   "Parfait pour offrir", "Je recommande", "Belle découverte",
                   "Qualité au rendez-vous", "Excellent achat"]
TITRES_MOYENS = ["Correct", "Mitigé", "Bof", "Peut mieux faire"]
TITRES_NEGATIFS = ["Déception", "À éviter", "Pas convaincue"]


def date_aleatoire(debut, fin):
    """Renvoie une date aléatoire entre deux dates."""
    delta = fin - debut
    return debut + timedelta(days=random.randint(0, max(delta.days, 1)),
                             hours=random.randint(0, 23),
                             minutes=random.randint(0, 59))


def preparer_produits():
    """Complète chaque produit avec sa marque, ses images et sa date de création."""
    debut, fin = datetime(2024, 6, 1), datetime(2026, 4, 1)
    for p in PRODUITS:
        p["brand"] = "Lueur de Nana"
        p["images"] = [p["_id"] + ".jpg"]
        p["created_at"] = date_aleatoire(debut, fin)
    return PRODUITS


def generer_utilisateurs():
    utilisateurs = []
    ids_produits = [p["_id"] for p in PRODUITS]
    for i in range(1, 31):
        prenom, nom = random.choice(PRENOMS), random.choice(NOMS)
        utilisateurs.append({
            "_id": f"user_{i:04d}",
            "name": f"{prenom} {nom}",
            "email": f"{prenom.lower()}.{nom.lower()}{i}@example.com",
            "city": random.choice(VILLES),
            "created_at": date_aleatoire(datetime(2024, 1, 1), datetime(2026, 6, 1)),
            "favorites": random.sample(ids_produits, random.randint(0, 5)),
        })
    return utilisateurs


def generer_avis(produits, utilisateurs):
    """Chaque bougie reçoit entre 6 et 28 avis (sauf une, sans avis, pour la démo)."""
    avis = []
    num = 1
    fin = datetime(2026, 6, 25)
    for produit in produits:
        if produit["_id"] == "prod_0012":   # la petite nouvelle : aucun avis encore
            continue
        nb_avis = random.randint(6, 28)
        for _ in range(nb_avis):
            auteur = random.choice(utilisateurs)
            note = random.choices([1, 2, 3, 4, 5], weights=[3, 5, 12, 35, 45])[0]
            if note >= 4:
                commentaire = random.choice(COMMENTAIRES_POSITIFS)
                titre = random.choice(TITRES_POSITIFS)
            elif note == 3:
                commentaire = random.choice(COMMENTAIRES_MOYENS)
                titre = random.choice(TITRES_MOYENS)
            else:
                commentaire = random.choice(COMMENTAIRES_NEGATIFS)
                titre = random.choice(TITRES_NEGATIFS)
            avis.append({
                "_id": f"rev_{num:05d}",
                "product_id": produit["_id"],
                "user_id": auteur["_id"],
                "rating": note,
                "title": titre,
                "comment": commentaire,
                "date": date_aleatoire(produit["created_at"], fin),
                "helpful_votes": random.randint(0, 30),
            })
            num += 1
    return avis


def calculer_rating_summary(produits, avis):
    """Ajoute à chaque produit un résumé (moyenne, nombre) cohérent avec ses avis."""
    for produit in produits:
        notes = [a["rating"] for a in avis if a["product_id"] == produit["_id"]]
        if notes:
            produit["rating_summary"] = {"average": round(sum(notes) / len(notes), 2),
                                         "count": len(notes)}
        else:
            produit["rating_summary"] = {"average": None, "count": 0}


# insertion dans mongodb atlas
def main():
    print("Génération des données...")
    produits = preparer_produits()
    utilisateurs = generer_utilisateurs()
    avis = generer_avis(produits, utilisateurs)
    calculer_rating_summary(produits, avis)
    print(f"  {len(CATEGORIES)} catégories, {len(produits)} produits, "
          f"{len(utilisateurs)} utilisateurs, {len(avis)} avis")


    print("\nConnexion à MongoDB Atlas...")
    from pymongo import MongoClient, TEXT, ASCENDING
    client = MongoClient(MONGO_URI)
    client.admin.command("ping")  # vérifie que la connexion fonctionne
    db = client[DB_NAME]
    print("Connexion etablie.")

    print("\nRemplissage des collections...")
    for nom, docs in [("categories", CATEGORIES), ("products", produits),
                      ("users", utilisateurs), ("reviews", avis)]:
        db[nom].drop()  # on repart de zéro à chaque exécution
        db[nom].insert_many(docs)
        print(f"  {nom} : {db[nom].count_documents({})} documents insérés")

    print("\nCréation des index...")
    db.products.create_index([("name", TEXT), ("description", TEXT)])
    db.products.create_index([("category_id", ASCENDING)])
    db.products.create_index([("price", ASCENDING)])
    db.reviews.create_index([("product_id", ASCENDING)])
    db.reviews.create_index([("user_id", ASCENDING)])
    print("Index crees.")

    print(f"Termine. La base {DB_NAME} est prete sur Atlas.")


if __name__ == "__main__":
    main()

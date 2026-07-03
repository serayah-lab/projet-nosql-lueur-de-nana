# Application web de la boutique.
# Usage : streamlit run app_streamlit.py

import streamlit as st
import pandas as pd
from pymongo import MongoClient, ASCENDING, DESCENDING

# La chaîne de connexion est lue depuis config.py (non versionné, cf. .gitignore)
from config import MONGO_URI

DB_NAME = "lueur_de_nana"


# Connexion (mise en cache : une seule connexion pour toute la session)
@st.cache_resource
def get_database():
    client = MongoClient(MONGO_URI)
    return client[DB_NAME]


db = get_database()

# Mise en page générale
st.set_page_config(page_title="Lueur de Nana", layout="wide")
st.title("Lueur de Nana — Bougies artisanales")
st.caption("Projet NoSQL : catalogue de produits sur MongoDB Atlas")

page = st.sidebar.radio(
    "Navigation",
    ["Catalogue", "Avis clients", "Tableau de bord gérante"],
)

# PAGE 1 — LE CATALOGUE (besoins clients 1, 2, 3, 6, 9, 10)
if page == "Catalogue":
    st.header("Le catalogue")

    # --- Les filtres (colonne de gauche) ---
    st.sidebar.subheader("Filtres")

    categories = ["Toutes"] + [c["name"] for c in db.categories.find({"parent": {"$ne": None}})]
    choix_categorie = st.sidebar.selectbox("Catégorie", categories)

    prix_max = st.sidebar.slider("Prix maximum (€)", 5, 50, 50)

    familles = ["Toutes"] + sorted(
        db.products.distinct("attributes.famille_olfactive")
    )
    choix_famille = st.sidebar.selectbox("Famille olfactive", familles)

    en_stock = st.sidebar.checkbox("Uniquement les produits en stock")
    mot_cle = st.sidebar.text_input("Recherche par mot-clé")

    # --- Construction dynamique de la requête MongoDB ---
    filtre = {"price": {"$lte": prix_max}}
    if choix_categorie != "Toutes":
        filtre["category_name"] = choix_categorie
    if choix_famille != "Toutes":
        filtre["attributes.famille_olfactive"] = choix_famille
    if en_stock:
        filtre["stock"] = {"$gt": 0}
    if mot_cle:
        filtre["$or"] = [
            {"name": {"$regex": mot_cle, "$options": "i"}},
            {"description": {"$regex": mot_cle, "$options": "i"}},
            {"tags": {"$regex": mot_cle, "$options": "i"}},
        ]

    with st.expander("Voir la requête MongoDB exécutée"):
        st.code(f"db.products.find({filtre})", language="python")

    produits = list(db.products.find(filtre).sort("price", ASCENDING))
    st.write(f"**{len(produits)} produit(s) trouvé(s)**")

    # --- Affichage des produits en fiches ---
    for produit in produits:
        with st.container(border=True):
            gauche, droite = st.columns([3, 1])
            with gauche:
                st.subheader(produit["name"])
                st.write(produit["description"])
                st.write(" ".join(f"`{t}`" for t in produit.get("tags", [])))
                # attributes varie selon la famille de produit
                with st.expander("Caractéristiques"):
                    st.json(produit.get("attributes", {}))
            with droite:
                st.metric("Prix", f"{produit['price']:.2f} €")
                note = produit.get("rating_summary", {})
                if note.get("count"):
                    st.write(f"{note['average']}/5 ({note['count']} avis)")
                else:
                    st.write("_Pas encore d'avis_")
                if produit["stock"] > 0:
                    st.success(f"En stock ({produit['stock']})")
                else:
                    st.error("Rupture de stock")

# PAGE 2 — LES AVIS D'UN PRODUIT (besoin client 8, avec $lookup)
elif page == "Avis clients":
    st.header("Les avis clients")

    produits = list(db.products.find({}, {"name": 1}))
    noms = {p["name"]: p["_id"] for p in produits}
    choix = st.selectbox("Choisis un produit", sorted(noms))

    # Pipeline d'agrégation : avis du produit + nom de l'auteur ($lookup)
    pipeline = [
        {"$match": {"product_id": noms[choix]}},
        {"$sort": {"helpful_votes": DESCENDING}},
        {"$lookup": {
            "from": "users",
            "localField": "user_id",
            "foreignField": "_id",
            "as": "auteur",
        }},
        {"$unwind": "$auteur"},
        {"$project": {"_id": 0, "auteur": "$auteur.name", "ville": "$auteur.city",
                      "rating": 1, "title": 1, "comment": 1,
                      "helpful_votes": 1, "date": 1}},
    ]
    with st.expander("Voir le pipeline d'agrégation exécuté"):
        st.code(f"db.reviews.aggregate({pipeline})", language="python")

    avis = list(db.reviews.aggregate(pipeline))
    if not avis:
        st.info("Ce produit n'a pas encore reçu d'avis.")
    for a in avis:
        with st.container(border=True):
            st.write(f"{a['rating']}/5 — **{a['title']}**")
            st.write(a["comment"])
            st.caption(f"{a['auteur']} ({a['ville']}) · "
                       f"{a['date'].strftime('%d/%m/%Y')} · "
                       f"{a['helpful_votes']} personnes ont trouvé cet avis utile")

# PAGE 3 — TABLEAU DE BORD GÉRANTE (besoins 11, 12, 13, 14, 15)
else:
    st.header("Tableau de bord de la gérante")

    # --- Indicateurs clés ---
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Produits au catalogue", db.products.count_documents({}))
    col2.metric("Clients inscrits", db.users.count_documents({}))
    col3.metric("Avis publiés", db.reviews.count_documents({}))
    col4.metric("Ruptures de stock",
                db.products.count_documents({"stock": 0}))

    # --- Besoin 11 : réapprovisionnement ---
    st.subheader("Produits à réapprovisionner (stock < 25)")
    urgents = list(db.products.find({"stock": {"$lt": 25}},
                                    {"_id": 0, "name": 1, "stock": 1})
                   .sort("stock", ASCENDING))
    st.dataframe(pd.DataFrame(urgents), use_container_width=True)

    # --- Besoin 12 : statistiques par catégorie ---
    st.subheader("Statistiques par catégorie")
    stats = list(db.products.aggregate([
        {"$group": {"_id": "$category_name",
                    "prix_moyen": {"$avg": "$price"},
                    "note_moyenne": {"$avg": "$rating_summary.average"},
                    "nombre_produits": {"$sum": 1}}},
    ]))
    df_stats = pd.DataFrame(stats).rename(columns={"_id": "catégorie"}).round(2)
    st.dataframe(df_stats, use_container_width=True)

    # --- Besoin 15 : répartition des notes ---
    st.subheader("Répartition des notes clients")
    notes = list(db.reviews.aggregate([
        {"$group": {"_id": "$rating", "nombre": {"$sum": 1}}},
        {"$sort": {"_id": ASCENDING}},
    ]))
    df_notes = pd.DataFrame(notes).rename(columns={"_id": "étoiles"})
    st.bar_chart(df_notes.set_index("étoiles"))

    # --- Besoins 13 et 14 : tops ---
    gauche, droite = st.columns(2)
    with gauche:
        st.subheader("Clients les plus actifs")
        top_clients = list(db.reviews.aggregate([
            {"$group": {"_id": "$user_id", "nombre_avis": {"$sum": 1}}},
            {"$sort": {"nombre_avis": DESCENDING}},
            {"$limit": 5},
            {"$lookup": {"from": "users", "localField": "_id",
                         "foreignField": "_id", "as": "client"}},
            {"$unwind": "$client"},
            {"$project": {"_id": 0, "client": "$client.name",
                          "nombre_avis": 1}},
        ]))
        st.dataframe(pd.DataFrame(top_clients), use_container_width=True)
    with droite:
        st.subheader("Produits les plus mis en favoris")
        top_favoris = list(db.users.aggregate([
            {"$unwind": "$favorites"},
            {"$group": {"_id": "$favorites", "favoris": {"$sum": 1}}},
            {"$sort": {"favoris": DESCENDING}},
            {"$limit": 5},
            {"$lookup": {"from": "products", "localField": "_id",
                         "foreignField": "_id", "as": "produit"}},
            {"$unwind": "$produit"},
            {"$project": {"_id": 0, "produit": "$produit.name", "favoris": 1}},
        ]))
        st.dataframe(pd.DataFrame(top_favoris), use_container_width=True)

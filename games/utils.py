from sentence_transformers import SentenceTransformer
from pgvector.django import L2Distance
from .models import Game

class GameRecommender:
    def __init__(self):
        # Chargement du modèle (cela peut prendre un peu de temps au premier lancement)
        self.model = SentenceTransformer('all-MiniLM-L6-v2')

    def generate_embedding(self, text):
        """Génère un embedding pour un texte donné."""
        return self.model.encode(text)

    def index_game(self, game):
        """Génère et sauvegarde l'embedding pour un jeu."""
        # On combine le nom et les genres pour une meilleure représentation sémantique
        text_to_embed = f"{game.name} {game.genres or ''}"
        embedding = self.generate_embedding(text_to_embed)
        game.embedding = embedding.tolist()
        game.save()

    def search(self, query, limit=10):
        """Recherche les jeux les plus similaires à la requête."""
        query_embedding = self.generate_embedding(query)
        
        # Recherche vectorielle utilisant la distance L2 (Euclidienne)
        # Plus la distance est petite, plus le jeu est similaire
        return Game.objects.order_by(
            L2Distance('embedding', query_embedding)
        )[:limit]

from sentence_transformers import SentenceTransformer
from pgvector.django import L2Distance
from .models import Game

class GameRecommender:
    def __init__(self):
        self.model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2', device='cpu')

    def generate_embedding(self, text):
        """Génère un embedding pour un texte donné."""
        return self.model.encode(text, normalize_embeddings=True)

    def index_game(self, game):
        """Génère et sauvegarde l'embedding pour un jeu."""
        text_to_embed = f"{game.name} {game.genres or ''} {game.short_description or ''}"
        embedding = self.generate_embedding(text_to_embed)
        game.embedding = embedding.tolist()
        game.save()

    def search(self, query, limit=10, threshold=1.20):
        """Recherche les jeux les plus similaires à la requête."""
        query_embedding = self.generate_embedding(query)
        
        results = Game.objects.order_by(
            L2Distance('embedding', query_embedding)
        )[:limit]
        
        filtered_results = []
        import numpy as np
        
        for game in results:
            if game.embedding is None:
                continue
            dist = np.linalg.norm(query_embedding - np.array(game.embedding))
            if dist < threshold:
                filtered_results.append(game)
                
        return filtered_results

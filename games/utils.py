from sentence_transformers import SentenceTransformer
from pgvector.django import L2Distance
from .models import Game

class GameRecommender:
    def __init__(self):
        # Chargement du modèle (cela peut prendre un peu de temps au premier lancement)
        # On utilise un modèle multilingue pour mieux gérer les requêtes en français
        self.model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2', device='cpu')

    def generate_embedding(self, text):
        """Génère un embedding pour un texte donné."""
        return self.model.encode(text, normalize_embeddings=True)

    def index_game(self, game):
        """Génère et sauvegarde l'embedding pour un jeu."""
        # On combine le nom, les genres et la description pour une meilleure représentation sémantique
        text_to_embed = f"{game.name} {game.genres or ''} {game.short_description or ''}"
        embedding = self.generate_embedding(text_to_embed)
        game.embedding = embedding.tolist()
        game.save()

    def search(self, query, limit=10, threshold=1.20):
        """Recherche les jeux les plus similaires à la requête."""
        query_embedding = self.generate_embedding(query)
        
        # Recherche vectorielle utilisant la distance L2 (Euclidienne)
        # Plus la distance est petite, plus le jeu est similaire
        # Recherche vectorielle
        results = Game.objects.order_by(
            L2Distance('embedding', query_embedding)
        )[:limit]
        
        # Filtrage par seuil de cohérence (distance < threshold)
        # Pour des vecteurs normalisés, distance 0 = identique, 2 = opposé.
        # Un seuil de 1.25 semble être un bon compromis.
        filtered_results = []
        import numpy as np
        
        # Note: On ne peut pas filtrer directement par distance dans la requête Django facilement
        # sans annotation complexe. On fait le filtrage en Python pour l'instant (sur les top N).
        for game in results:
            # On recalcule la distance pour filtrer (ou on pourrait utiliser une raw query)
            # Ici on fait simple car on a peu de résultats
            # On recalcule la distance pour filtrer (ou on pourrait utiliser une raw query)
            # Ici on fait simple car on a peu de résultats
            dist = np.linalg.norm(query_embedding - np.array(game.embedding))
            if dist < threshold:
                filtered_results.append(game)
                
        return filtered_results

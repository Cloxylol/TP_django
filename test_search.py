import os
import django
import sys
import numpy as np

# Setup Django environment
sys.path.append('c:\\Users\\Flori\\Desktop\\ipssi\\TP_django')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'gamesub_backend.settings')
django.setup()

from games.utils import GameRecommender

def test_search():
    recommender = GameRecommender()
    queries = [
        "Jeu de police",
        "Monde ouvert RPG",
        "Jeu de tir coopératif",
        "Puzzle relaxant"
    ]
    thresholds = [1.2, 1.3, 1.4]
    
    for q in queries:
        for th in thresholds:
            print(f"\n--- Results for '{q}' (Threshold: {th}) ---")
            results = recommender.search(q, limit=50, threshold=th)
            print(f"Count: {len(results)}")
            
            query_embedding = recommender.generate_embedding(q)
            for game in results:
                if game.embedding is None:
                    continue
                game_embedding = np.array(game.embedding)
                dist = np.linalg.norm(query_embedding - game_embedding)
                print(f"- [{dist:.4f}] {game.name}")

if __name__ == "__main__":
    test_search()

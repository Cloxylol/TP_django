import os
import django
import sys
import numpy as np

# Setup Django environment
sys.path.append('c:\\Users\\Flori\\Desktop\\ipssi\\TP_django')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'gamesub_backend.settings')
django.setup()

from games.utils import GameRecommender

def check_norm():
    recommender = GameRecommender()
    text = "Ceci est un test d'embedding."
    embedding = recommender.generate_embedding(text)
    norm = np.linalg.norm(embedding)
    print(f"Embedding shape: {embedding.shape}")
    print(f"Embedding norm: {norm}")
    
    if abs(norm - 1.0) > 0.01:
        print("WARNING: Embedding is NOT normalized.")
    else:
        print("Embedding is normalized.")

if __name__ == "__main__":
    check_norm()

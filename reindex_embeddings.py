import os
import django
import sys

# Setup Django environment
sys.path.append('c:\\Users\\Flori\\Desktop\\ipssi\\TP_django')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'gamesub_backend.settings')
django.setup()

from games.models import Game
from games.utils import GameRecommender

def reindex_all():
    games = Game.objects.all()
    count = games.count()
    print(f"Found {count} games to re-index.")
    
    recommender = GameRecommender()
    
    for i, game in enumerate(games, 1):
        print(f"[{i}/{count}] Re-indexing {game.name}...")
        recommender.index_game(game)

    print(f"\nRe-indexing complete.")

if __name__ == "__main__":
    reindex_all()

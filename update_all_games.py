import os
import django
import sys
import time

# Setup Django environment
sys.path.append('c:\\Users\\Flori\\Desktop\\ipssi\\TP_django')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'gamesub_backend.settings')
django.setup()

from games.models import Game
from games.steam_services import get_game_details
from games.utils import GameRecommender

def update_all():
    games = Game.objects.all()
    count = games.count()
    print(f"Found {count} games to update.")
    
    recommender = GameRecommender()
    updated_count = 0
    
    for i, game in enumerate(games, 1):
        if not game.steam_id:
            print(f"[{i}/{count}] Skipping {game.name} (No Steam ID)")
            continue
            
        print(f"[{i}/{count}] Updating {game.name} ({game.steam_id})...")
        try:
            details = get_game_details(game.steam_id)
            
            if details:
                game.short_description = details.get('short_description', '')
                game.genres = details.get('genres', '')
                game.rating = details.get('rating', 0)
                game.save()
                
                # Re-index embedding
                recommender.index_game(game)
                print(f"  -> Updated and re-indexed.")
                updated_count += 1
            else:
                print(f"  -> Failed to fetch details (None returned).")
        except Exception as e:
            print(f"  -> Error: {e}")
            
        # Sleep to avoid rate limiting
        time.sleep(0.5)

    print(f"\nUpdate complete. {updated_count}/{count} games updated.")

if __name__ == "__main__":
    update_all()

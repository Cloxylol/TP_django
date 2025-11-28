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

def update_tags():
    games = Game.objects.all()
    recommender = GameRecommender()
    print(f"Found {games.count()} games to update.")
    
    for game in games:
        if not game.steam_id:
            print(f"Skipping {game.name} (No Steam ID)")
            continue
            
        print(f"Updating {game.name} ({game.steam_id})...")
        try:
            details = get_game_details(game.steam_id)
            if details:
                # Update genres with filtered list
                game.genres = details.get('genres', '')
                # Update description if needed (though mostly for tags)
                game.short_description = details.get('short_description', '')
                game.save()
                
                # Re-generate embedding with new clean tags
                recommender.index_game(game)
                print(f"  -> Updated & Indexed. Genres: {game.genres[:50]}...")
            else:
                print("  -> Failed to fetch details from Steam.")
                
            # Be nice to Steam API
            time.sleep(0.5)
            
        except Exception as e:
            print(f"  -> Error: {e}")

    print("\nUpdate complete!")

if __name__ == "__main__":
    update_tags()

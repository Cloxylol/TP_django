import os
import django
import sys

# Setup Django environment
sys.path.append('c:\\Users\\Flori\\Desktop\\ipssi\\TP_django')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'gamesub_backend.settings')
django.setup()

from games.models import Game

def extract_tags():
    games = Game.objects.all()
    all_tags = set()
    
    for game in games:
        if game.genres:
            # Split by comma and strip whitespace
            tags = [t.strip() for t in game.genres.split(',')]
            all_tags.update(tags)
            
    sorted_tags = sorted(list(all_tags))
    
    print("--- All Unique Tags in DB ---")
    for tag in sorted_tags:
        print(f"'{tag}',")
    print(f"\nTotal unique tags: {len(sorted_tags)}")

if __name__ == "__main__":
    extract_tags()

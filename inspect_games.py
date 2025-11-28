import os
import django
import sys

# Setup Django environment
sys.path.append('c:\\Users\\Flori\\Desktop\\ipssi\\TP_django')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'gamesub_backend.settings')
django.setup()

from games.models import Game

def inspect_games():
    print(f"{'Name':<30} | {'Genres'}")
    print("-" * 100)
    
    games = Game.objects.all()[:20]
    for game in games:
        print(f"{game.name[:30]:<30} | {game.genres}")

if __name__ == "__main__":
    inspect_games()

from django.core.management.base import BaseCommand
from games.models import Game
from games.utils import GameRecommender

class Command(BaseCommand):
    help = 'Génère les embeddings pour tous les jeux'

    def handle(self, *args, **kwargs):
        self.stdout.write('Initialisation du modèle...')
        recommender = GameRecommender()
        
        games = Game.objects.all()
        total = games.count()
        
        self.stdout.write(f'Début de l\'indexation de {total} jeux...')
        
        for i, game in enumerate(games, 1):
            recommender.index_game(game)
            if i % 100 == 0:
                self.stdout.write(f'Traité {i}/{total}')
                
        self.stdout.write(self.style.SUCCESS('Indexation terminée !'))

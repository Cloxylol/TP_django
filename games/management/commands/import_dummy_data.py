from django.core.management.base import BaseCommand
from games.models import Game
from games.models import Game
from games.steam_services import search_steam_store, get_game_details
from games.utils import GameRecommender
import time
import requests

class Command(BaseCommand):
    help = 'Importe un jeu de données initial (Jeux populaires)'

    def get_best_image_url(self, steam_id):
        """
        Tente de récupérer l'image verticale HD (600x900).
        Sinon, retourne l'image header standard.
        """
        hd_url = f"https://cdn.cloudflare.steamstatic.com/steam/apps/{steam_id}/library_600x900.jpg"
        standard_url = f"https://cdn.cloudflare.steamstatic.com/steam/apps/{steam_id}/header.jpg"
        
        try:
            # On vérifie juste les headers pour ne pas télécharger l'image
            response = requests.head(hd_url, timeout=2, allow_redirects=True)
            if response.status_code == 200:
                return hd_url
        except Exception:
            pass
            
        return standard_url

    def handle(self, *args, **kwargs):
        game_titles = [
            "Elden Ring",
            "Cyberpunk 2077",
            "Hades",
            "The Witcher 3: Wild Hunt",
            "Baldur's Gate 3",
            "Stardew Valley",
            "Red Dead Redemption 2",
            "God of War",
            "Hollow Knight",
            "Minecraft",
            "Grand Theft Auto V",
            "Terraria",
            "Among Us",
            "Valheim",
            "Factorio"
        ]

        self.stdout.write('Initialisation du modèle de recommandation...')
        recommender = GameRecommender()
        imported_count = 0

        for title in game_titles:
            self.stdout.write(f'Recherche de "{title}"...')
            
            # Recherche sur Steam
            results = search_steam_store(title)
            
            if not results:
                self.stdout.write(self.style.WARNING(f'Aucun résultat pour "{title}"'))
                continue

            # On prend le premier résultat
            best_match = results[0]
            steam_id = best_match.get('id')
            name = best_match.get('name')
            
            if not steam_id:
                continue

            # Récupération de la meilleure image
            image_url = self.get_best_image_url(steam_id)

            # Récupération des détails supplémentaires (Description, Note)
            details = get_game_details(steam_id)
            short_description = ""
            rating = 0
            
            if details:
                short_description = details.get('short_description', '')
                rating = details.get('rating', 0)

            # Création ou mise à jour
            game, created = Game.objects.get_or_create(
                steam_id=steam_id,
                defaults={
                    'name': name,
                    'image_url': image_url,
                    'rating': rating, 
                    'genres': 'Action, RPG',
                    'short_description': short_description
                }
            )
            
            # Si le jeu existait déjà, on met à jour les infos manquantes
            if not created:
                game.rating = rating
                game.short_description = short_description
                game.image_url = image_url # Force la mise à jour de l'image
                game.save()

            if created:
                self.stdout.write(self.style.SUCCESS(f'Créé: {name}'))
            else:
                self.stdout.write(f'Existe déjà: {name}')

            # Indexation
            recommender.index_game(game)
            imported_count += 1
            
            # Pause pour être gentil avec l'API
            time.sleep(0.5)

        self.stdout.write(self.style.SUCCESS(f'Terminé ! {imported_count} jeux importés/mis à jour.'))

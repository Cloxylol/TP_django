from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .steam_services import resolve_steam_id, get_user_games
from .serializers import GameSerializer
from django.db.models import Q
from .models import Game


class ImportSteamView(APIView):
    def post(self, request):
        user_input = request.data.get('steam_input')
        
        if not user_input:
            return Response({"error": "Pseudo ou ID requis"}, status=400)

        # 1. Trouver l'ID
        steam_id = resolve_steam_id(user_input)
        if not steam_id:
            return Response({"error": "Utilisateur introuvable"}, status=404)

        # 2. Récupérer les jeux
        games = get_user_games(steam_id)
        if games is None:
            return Response({
                "error": "Profil privé",
                "detail": "Impossible de lire la bibliothèque. Passez votre profil en public."
            }, status=403)

        # 3. Succès
        return Response({
            "steam_id": steam_id,
            "game_count": len(games),
            "top_games": games[:5]  # On montre les 5 premiers pour tester
        })
        
        
class GameSearchView(APIView):
    """
    Endpoint de recherche avec filtres classiques (Non-IA).
    URL: /api/games/search/?q=elden&genre=rpg&rating_min=80
    """
    def get(self, request):
        # 1. Récupération des paramètres d'URL
        query = request.GET.get('q', '')           # Recherche textuelle (nom)
        genre = request.GET.get('genre', '')       # Filtre par genre
        rating_min = request.GET.get('rating_min') # Note minimale (ex: 80)
        
        # 2. On part de tous les jeux
        games = Game.objects.all()

        # 3. Application des filtres dynamiques
        if query:
            # Recherche insensible à la casse dans le nom
            games = games.filter(name__icontains=query)
        
        if genre:
            # Recherche insensible à la casse dans les genres
            # (Assure-toi que ton modèle a un champ 'genres' ou 'tags')
            games = games.filter(genres__icontains=genre)

        if rating_min:
            # Filtre les jeux avec une note supérieure ou égale
            # (Adapte 'rating' selon le nom de ton champ: 'metacritic', 'score', etc.)
            games = games.filter(rating__gte=rating_min)

        # 4. Tri et Pagination (Optionnel mais recommandé)
        # On garde les 20 meilleurs résultats pour ne pas surcharger
        games = games.order_by('-rating')[:50]

        # 5. Sérialisation
        serializer = GameSerializer(games, many=True)
        
        return Response({
            "count": len(serializer.data),
            "filters_applied": {
                "q": query,
                "genre": genre,
                "rating_min": rating_min
            },
            "results": serializer.data
        })
        
        
# games/views.py
from .steam_services import search_steam_store # Importe la nouvelle fonction

class SteamDirectSearchView(APIView):
    """
    Relais direct vers Steam : Frontend -> Django -> Steam -> Frontend
    """
    def get(self, request):
        query = request.GET.get('q')
        
        if not query:
            return Response({"error": "Paramètre 'q' manquant"}, status=400)
            
        # Appel direct à Steam
        results = search_steam_store(query)
        
        return Response({
            "source": "Steam Store API (Direct)",
            "count": len(results),
            "results": results
        })
        
        
from .steam_services import search_steam_advanced # Importez la nouvelle fonction

class SteamAdvancedSearchView(APIView):
    """
    Endpoint puissant pour l'IA.
    Exemple: /api/search-advanced/?q=Relaxing&max_price=15&sales_only=true
    """
    def get(self, request):
        # 1. Le "Super Mot-Clé" (Généré par l'IA ou tapé par l'user)
        query = request.GET.get('q')
        
        # 2. Les critères techniques
        max_price = request.GET.get('max_price')  # ex: 20
        sales_only = request.GET.get('sales_only') # ex: true
        
        if not query:
            return Response({"error": "L'IA doit fournir un terme de recherche ('q')"}, status=400)

        # Conversion du booléen (car tout est string dans l'URL)
        is_sales_only = sales_only is not None and sales_only.lower() == 'true'

        # Appel au service
        results = search_steam_advanced(
            term=query, 
            max_price_eur=max_price, 
            only_specials=is_sales_only
        )
        
        return Response({
            "ai_query": query,
            "filters": {
                "max_price": f"{max_price}€" if max_price else "Aucun",
                "sales_only": is_sales_only
            },
            "count": len(results),
            "results": results
        })
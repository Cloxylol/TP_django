from django.db import models
from django.conf import settings
from pgvector.django import VectorField

class Game(models.Model):
    # Les informations de base du jeu
    name = models.CharField(max_length=255)
    steam_id = models.IntegerField(unique=True, null=True, blank=True)
    
    # Pour la recherche et les filtres
    genres = models.CharField(max_length=255, blank=True, null=True)
    rating = models.FloatField(default=0.0) # Note sur 5 ou 100
    
    # Optionnel : Image pour l'affichage
    image_url = models.URLField(blank=True, null=True)
    short_description = models.TextField(blank=True, null=True)

    # Embedding pour la recherche vectorielle (384 dimensions pour allMiniLM-L6-v2)
    embedding = VectorField(dimensions=384, null=True, blank=True)

    def __str__(self):
        return self.name

class UserGame(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    game = models.ForeignKey(Game, on_delete=models.CASCADE)
    playtime_minutes = models.IntegerField(default=0)
    imported_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'game')
from rest_framework import serializers
from .models import Game

class GameSerializer(serializers.ModelSerializer):
    tags = serializers.SerializerMethodField()
    image = serializers.CharField(source='image_url')
    image_hero = serializers.SerializerMethodField()
    image_poster = serializers.SerializerMethodField()

    class Meta:
        model = Game
        fields = ['id', 'name', 'rating', 'image', 'tags', 'genres', 'steam_id', 'short_description', 'image_hero', 'image_poster']

    def get_tags(self, obj):
        if obj.genres:
            return [g.strip() for g in obj.genres.split(',')]
        return []

    def get_image_hero(self, obj):
        if obj.steam_id:
            return f"https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/{obj.steam_id}/library_hero.jpg"
        return None

    def get_image_poster(self, obj):
        if obj.steam_id:
            return f"https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/{obj.steam_id}/library_600x900.jpg"
        return None
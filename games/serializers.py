from rest_framework import serializers
from .models import Game

class GameSerializer(serializers.ModelSerializer):
    tags = serializers.SerializerMethodField()
    image = serializers.CharField(source='image_url')

    class Meta:
        model = Game
        fields = ['id', 'name', 'rating', 'image', 'tags', 'genres', 'steam_id']

    def get_tags(self, obj):
        if obj.genres:
            return [g.strip() for g in obj.genres.split(',')]
        return []
from django.urls import path
from .views import ImportSteamView, GameSearchView, SteamDirectSearchView, SteamAdvancedSearchView, SemanticSearchView

urlpatterns = [
    path('import-steam/', ImportSteamView.as_view(), name='import_steam'),
    path('search/', GameSearchView.as_view(), name='game_search'), 
    path('search-direct/', SteamDirectSearchView.as_view(), name='steam_direct_search'),
    path('search-advanced/', SteamAdvancedSearchView.as_view(), name='steam_advanced'),
    path('search-semantic/', SemanticSearchView.as_view(), name='semantic_search'),
]
import requests
from django.conf import settings

API_KEY = "822016A9B77F84603A5DE7FCC0F356FF" 

def resolve_steam_id(user_input):
    """Convertit un pseudo ou une URL en ID Steam 64-bits"""
    clean_input = user_input.strip('/').split('/')[-1]

    if clean_input.isdigit() and len(clean_input) == 17:
        return clean_input

    # Appel pour résoudre le pseudo
    url = "http://api.steampowered.com/ISteamUser/ResolveVanityURL/v0001/"
    params = {'key': API_KEY, 'vanityurl': clean_input}
    
    try:
        response = requests.get(url, params=params)
        data = response.json()
        if data.get('response', {}).get('success') == 1:
            return data['response']['steamid']
    except Exception as e:
        print(f"Erreur API: {e}")
    return None

def get_user_games(steam_id):
    """Récupère les jeux. Retourne une erreur si profil privé."""
    url = "http://api.steampowered.com/IPlayerService/GetOwnedGames/v0001/"
    params = {
        'key': API_KEY,
        'steamid': steam_id,
        'format': 'json',
        'include_appinfo': True,
        'include_played_free_games': True
    }
    
    response = requests.get(url, params=params)
    data = response.json()
    
    # Si 'games' n'existe pas, c'est souvent que le profil est privé
    if 'games' not in data.get('response', {}):
        return None
        
    return data['response']['games']

def search_steam_store(query):
    """
    Cherche des jeux directement sur le magasin Steam.
    Pas de clé API nécessaire pour cet endpoint spécifique.
    """
    url = "https://store.steampowered.com/api/storesearch/"
    params = {
        'term': query,  # Le mot clé
        'l': 'french',  # Langue des résultats
        'cc': 'FR'      # Code pays (pour la devise €)
    }
    
    try:
        response = requests.get(url, params=params)
        data = response.json()
        # L'API renvoie une liste dans 'items'
        return data.get('items', [])
    except Exception as e:
        print(f"Erreur Store Steam: {e}")
        return []
    
    
def search_steam_advanced(term, max_price_eur=None, only_specials=False):
    """
    Recherche Steam avancée avec filtrage post-requête.
    - term : Le mot clé généré par l'IA (ex: "Cyberpunk Open World")
    - max_price_eur : Prix max en euros (ex: 20)
    - only_specials : Uniquement les jeux en promo (True/False)
    """
    url = "https://store.steampowered.com/api/storesearch/"
    params = {
        'term': term,
        'l': 'french',
        'cc': 'FR' # Important pour avoir les prix en Euros
    }
    
    try:
        response = requests.get(url, params=params)
        data = response.json()
        items = data.get('items', [])
        
        filtered_results = []
        
        for item in items:
            # Récupération du prix (Steam renvoie parfois null pour les jeux gratuits ou non sortis)
            price_info = item.get('price')
            
            # Gestion des jeux Gratuits ou sans prix
            current_price = 0
            if price_info:
                current_price = price_info.get('final', 0) / 100 # Steam donne le prix en centimes (1999 = 19.99€)
            
            # --- CRITÈRE 1 : FILTRE PRIX ---
            if max_price_eur is not None:
                # Si le jeu coûte plus cher que la limite, on le saute
                if current_price > float(max_price_eur):
                    continue

            # --- CRITÈRE 2 : FILTRE PROMOS ---
            if only_specials:
                # Si pas de price_info ou pas de réduction, on saute
                if not price_info or price_info.get('initial') == price_info.get('final'):
                    continue

            # Si le jeu passe tous les filtres, on l'ajoute
            filtered_results.append({
                "id": item['id'],
                "name": item['name'],
                "price_eur": current_price,
                "is_sale": price_info.get('initial') != price_info.get('final') if price_info else False,
                "image": item.get('tiny_image'),
                "steam_url": f"https://store.steampowered.com/app/{item['id']}/"
            })
            
        return filtered_results

    except Exception as e:
        print(f"Erreur Advanced Search: {e}")
        return []

def get_game_details(steam_id):
    """
    Récupère les détails d'un jeu (description, note, etc.) via l'API Steam Store.
    """
    url = "https://store.steampowered.com/api/appdetails"
    params = {
        'appids': steam_id,
        'l': 'french' # Pour avoir la description en français
    }
    
    try:
        response = requests.get(url, params=params)
        data = response.json()
        
        # Structure: {"appid": {"success": true, "data": {...}}}
        if str(steam_id) in data and data[str(steam_id)]['success']:
            game_data = data[str(steam_id)]['data']
            
            # Extraction de la note Metacritic (si dispo)
            metacritic_score = 0
            if 'metacritic' in game_data:
                metacritic_score = game_data['metacritic'].get('score', 0)
                
            # On préfère 'about_the_game' qui est plus complet, sinon 'short_description'
            raw_description = game_data.get('about_the_game', '') or game_data.get('short_description', '')
            
            # Nettoyage du HTML
            from django.utils.html import strip_tags
            clean_description = strip_tags(raw_description)

            # Extraction des genres
            genres_data = game_data.get('genres') or []
            genres_list = [g['description'] for g in genres_data]
            
            # Extraction des catégories (ex: Multijoueur, Co-op)
            categories_data = game_data.get('categories') or []
            categories_list = [c['description'] for c in categories_data]
            
            # Liste des tags techniques à ignorer pour ne garder que le contenu pertinent
            IGNORED_TAGS = {
                "Steam Cloud", "Succès Steam", "Cartes à échanger Steam", "Workshop Steam",
                "Compat. contrôleurs complète", "Compat. contrôleurs partielle",
                "Remote Play sur téléphone", "Remote Play sur tablette", "Remote Play sur télévision",
                "Partage familial", "Statistiques", "Classements Steam", "Sous-titres disponibles",
                "Achats en jeu", "Antitriche Valve activée", "Éditeur de niveau inclus",
                "Captions available", "Commentary available", "HDR available",
                "Prise en charge des contrôleurs suivis", "VR prise en charge",
                "JcJ en écran partagé", "Coop locale et écran partagé", "Écran partagé", # On garde juste "Coop" et "Multijoueur"
                "Multijoueur multiplateforme", "Caméra et confort de vue", "Contrôle du volume différencié",
                "Difficulté ajustable", "Sauvegarde à tout moment", "Son stéréo", "Options de sous-titres",
                "Son multicanal", "Taille de texte ajustable", "Alternatives de couleurs",
                "Option clavier uniquement", "Menus de jeu narrés", "Jouable sans saisie en temps imparti",
                # Nouveaux filtres demandés
                "Massivement multijoueur", "Accès anticipé", "Indépendant", "Remote Play Together",
                "Timeline Steam", "Inclut le SDK Source", "Commentaires disponibles", "JcJ en LAN", "Coop en LAN"
            }

            # Filtrage des genres et catégories
            final_tags = []
            for tag in genres_list + categories_list:
                if tag not in IGNORED_TAGS and tag not in final_tags:
                    final_tags.append(tag)

            full_genres = ", ".join(final_tags)
            
            # Truncate to 255 chars to avoid DataError in DB
            if len(full_genres) > 255:
                full_genres = full_genres[:255]

            return {
                "short_description": clean_description,
                "rating": metacritic_score,
                "genres": full_genres
            }
            
    except Exception as e:
        print(f"Erreur Get Details pour {steam_id}: {e}")
        
    return None
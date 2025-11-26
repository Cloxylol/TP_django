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


# games/steam_services.py (ajoute ceci à la fin)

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
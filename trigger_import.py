import requests

def trigger_import():
    url = "http://127.0.0.1:8000/api/import-steam/"
    # Utilisation d'un ID Steam public connu pour le test (ou celui de l'utilisateur s'il l'a donné, ici on met un exemple)
    # ID de l'utilisateur fourni
    payload = {"steam_input": "76561198119303507"} 
    
    print(f"Envoi de la requête d'import vers {url}...")
    try:
        response = requests.post(url, json=payload)
        if response.status_code == 200:
            print("Import réussi !")
            import json
            with open('imported_games.json', 'w') as f:
                json.dump(response.json(), f, indent=4)
            print("Réponse sauvegardée dans imported_games.json")
        else:
            print(f"Erreur lors de l'import: {response.status_code}")
            print(response.text)
    except Exception as e:
        print(f"Impossible de contacter le serveur: {e}")

if __name__ == "__main__":
    trigger_import()

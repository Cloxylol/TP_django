import requests
import json

def verify_api():
    url = "http://127.0.0.1:8000/api/search-semantic/"
    params = {'q': 'Jeu de police'}
    
    print(f"Calling {url} with params {params}...")
    try:
        response = requests.get(url, params=params)
        if response.status_code == 200:
            data = response.json()
            print(f"Count: {data.get('count')}")
            results = data.get('results', [])
            for game in results:
                print(f"- {game.get('name')}")
        else:
            print(f"Error: {response.status_code}")
            print(response.text)
    except Exception as e:
        print(f"Request failed: {e}")

if __name__ == "__main__":
    verify_api()

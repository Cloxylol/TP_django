import os
import django
import sys

# Setup Django environment
sys.path.append('c:\\Users\\Flori\\Desktop\\ipssi\\TP_django')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'gamesub_backend.settings')
django.setup()

from games.steam_services import get_game_details

def test_details():
    appid = 730 # CS2
    print(f"Testing get_game_details for AppID {appid}...")
    import requests
    url = "https://store.steampowered.com/api/appdetails"
    params = {'appids': appid, 'l': 'french'}
    print(f"Requesting {url} with params {params}...")
    resp = requests.get(url, params=params)
    print(f"Status: {resp.status_code}")
    print(f"Raw Response: {resp.text}")

if __name__ == "__main__":
    test_details()

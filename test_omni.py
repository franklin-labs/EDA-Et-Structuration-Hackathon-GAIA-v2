
import requests
import json

url = "http://localhost:8000/chat"
payload = {
    "message": "Je veux lancer une exploitation laitière de 50 ha en région Centre-Val de Loire avec une transition agroécologique, quelles sont les aides PAC disponibles en 2024, les pratiques techniques recommandées, l'empreinte carbone estimée et les actualités récentes sur le marché du lait ?",
    "context": {
        "is_first_message": True,
        "region": "Centre-Val de Loire",
        "sau": 50,
        "filiere": "Bovins lait"
    }
}

try:
    response = requests.post(url, json=payload)
    print(f"Status: {response.status_code}")
    data = response.json()
    print("\n--- REASONING STEPS ---")
    for step in data.get('reasoning_steps', []):
        print(f"- {step}")
    
    print("\n--- SUGGESTED TITLE ---")
    print(data.get('suggested_title'))
    
    print("\n--- RESPONSE ---")
    print(data.get('response')[:500] + "...") # Print first 500 chars
except Exception as e:
    print(f"Error: {e}")

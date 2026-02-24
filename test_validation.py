import requests
import json
import time

url = "http://localhost:8000/chat"

def test_validation_loop():
    # Test message that requires multiple experts and high precision
    payload = {
        "message": "Quelles sont les aides PAC spécifiques pour un jeune agriculteur en maraîchage bio dans le Cher (18) en 2024 ?",
        "context": {
            "is_first_message": True,
            "region": "Centre-Val de Loire",
            "sau": 5,
            "filiere": "Maraîchage"
        }
    }
    
    print(f"Envoi de la question : {payload['message']}")
    
    try:
        start_time = time.time()
        response = requests.post(url, json=payload)
        end_time = time.time()
        
        print(f"Status: {response.status_code}")
        print(f"Temps de réponse: {end_time - start_time:.2f}s")
        
        data = response.json()
        
        print("\n--- ÉTAPES DE RÉFLEXION (INCLUANT AUDIT) ---")
        for step in data.get('reasoning_steps', []):
            print(f"- {step}")
        
        print("\n--- RÉPONSE SYNTHÉTISÉE ---")
        print(data.get('response')[:1000] + "...")
        
        # Vérification si l'audit a été effectué
        audit_found = any("Audit" in step for step in data.get('reasoning_steps', []))
        if audit_found:
            print("\n✅ Succès : L'étape d'audit a été détectée dans les étapes de réflexion.")
        else:
            print("\n❌ Échec : L'étape d'audit n'est pas présente.")
            
    except Exception as e:
        print(f"Erreur : {e}")

if __name__ == "__main__":
    # Ensure server is running before running test
    test_validation_loop()

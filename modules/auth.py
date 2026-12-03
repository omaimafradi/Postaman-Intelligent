# modules/auth.py
import requests

def get_token(api_url, username, password):
    url = f"{api_url}/auth/login"  # adapte selon ton endpoint exact
    payload = {
        "username": username,
        "password": password
    }
    headers = {"Content-Type": "application/json"}
    response = requests.post(url, json=payload, headers=headers)
    response.raise_for_status()
    data = response.json()
    return data.get("access_token")  # ou "token" selon la clé dans la réponse 
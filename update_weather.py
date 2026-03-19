import requests
import os
from datetime import datetime

# ============================================
# CONFIGURATION
# ============================================
# Récupération de la clé API (Variable d'environnement)
API_KEY = os.environ.get("OPENWEATHER_API_KEY")

# Liste des villes
CITIES = ["Paris", "London", "New York", "Tokyo", "Sydney"]

# URL de base OpenWeatherMap
BASE_URL = "https://api.openweathermap.org/data/2.5/weather"

# ============================================
# FONCTION : Emoji selon la condition météo
# ============================================
def get_weather_emoji(condition):
    """Retourne un emoji selon la condition météo (clé 'main' de l'API)."""
    emojis = {
        "Clear": "☀️",
        "Clouds": "☁️",
        "Rain": "🌧️",
        "Drizzle": "🌦️",
        "Thunderstorm": "⛈️",
        "Snow": "❄️",
        "Mist": "🌫️",
        "Fog": "🌫️",
        "Haze": "🌫️",
    }
    # "🌡️" est utilisé par défaut si la condition n'est pas dans la liste
    return emojis.get(condition, "🌡️")

# ============================================
# FONCTION : Récupérer la météo d'une ville
# ============================================
def get_weather(city):
    """Appelle l'API et retourne un dictionnaire de données nettoyées."""
    params = {
        "q": city,
        "appid": API_KEY,
        "units": "metric",
        "lang": "fr"
    }
    try:
        response = requests.get(BASE_URL, params=params)
        response.raise_for_status()
        data = response.json()
        
        return {
            "city": city,
            "temp": round(data["main"]["temp"], 1),
            "feels_like": round(data["main"]["feels_like"], 1),
            "humidity": data["main"]["humidity"],
            "description": data["weather"][0]["description"],
            "wind": round(data["wind"]["speed"] * 3.6, 1), # Conversion m/s en km/h
            "icon": get_weather_emoji(data["weather"][0]["main"])
        }
    except Exception as e:
        print(f"⚠️ Erreur pour {city}: {e}")
        return None

# ============================================
# FONCTION : Générer le contenu du README
# ============================================
def generate_readme(weather_data):
    """Crée le contenu Markdown du README."""
    # Utilisation de l'heure actuelle
    now = datetime.now().strftime("%d/%m/%Y à %H:%M")
    
    readme = f"# 🌦️ Dashboard Météo - CI/CD\n\n"
    readme += "> 🤖 Ce README est mis à jour automatiquement par GitHub Actions.\n\n"
    readme += f"## Météo actuelle - {now}\n\n"
    readme += "| Ville | Météo | Temp | Ressenti | Humidité | Vent |\n"
    readme += "|-------|-------|------|----------|----------|------|\n"
    
    for w in weather_data:
        if w: # On vérifie que les données existent pour cette ville
            readme += (
                f"| {w['icon']} **{w['city']}** "
                f"| {w['description'].capitalize()} "
                f"| {w['temp']}°C "
                f"| {w['feels_like']}°C "
                f"| {w['humidity']}% "
                f"| {w['wind']} km/h |\n"
            )
    return readme

# ============================================
# POINT D'ENTRÉE DU SCRIPT
# ============================================
if __name__ == "__main__":
    if not API_KEY:
        print("❌ ERREUR : La variable OPENWEATHER_API_KEY est vide.")
        exit(1)

    print("🛰️ Récupération des données météo...")
    results = []
    for city in CITIES:
        data = get_weather(city)
        if data:
            results.append(data)
            print(f" ✅ {city}: {data['temp']}°C")

    print("📝 Génération du README.md...")
    content = generate_readme(results)
    
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(content)
        
    print("🚀 Terminé avec succès !")
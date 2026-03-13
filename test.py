from google import genai

# Dein API Key
API_KEY = "AIzaSyDBM10zHls9wN2gwYM3n7jXEPk8fu_aBOU" 

client = genai.Client(api_key=API_KEY)

print("Verfügbare Modelle:")
try:
    # Wir iterieren einfach über die Liste und drucken nur den Namen (display_name oder name)
    for model in client.models.list():
        print(f"- {model.name}")
except Exception as e:
    print(f"Fehler: {e}")
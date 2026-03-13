import pandas as pd
from google import genai
from google.genai import types
import json
import time
import os

# --- KONFIGURATION ---
API_KEY = "AIzaSyBcOF1LZ75HrfBC5zrRArPkJVKhwyvFeEs" 

client = genai.Client(api_key=API_KEY)

# Modell
MODEL_NAME = 'gemini-2.0-flash' 


input_file = "ns_filme_mit_handlung.csv"
output_file = "Auswertung_Handlungsbeschreibungen.json" # Neue Datei

# --- DATEN LADEN ---
print(f"Lese Datei: {input_file} ...")
try:
    df = pd.read_csv(input_file, sep=';', encoding='utf-8-sig', on_bad_lines='skip')
except:
    df = pd.read_csv(input_file, sep=None, engine='python', encoding='utf-8-sig', on_bad_lines='skip')

# Spalten finden
year_col = next((col for col in df.columns if 'jahr' in col.lower() or 'date' in col.lower()), None)
title_col = next((col for col in df.columns if 'titel' in col.lower() or 'label' in col.lower()), 'titel')

print(f"Starte wissenschaftliche Analyse für {len(df)} Filme...")

# --- ANALYSE FUNKTION ---
def analyze_film_scientific(title, year, plot_text):
    
    prompt = f"""
    Du bist ein Experte für narrative Analyse und Propaganda-Forschung.
    
    Film: "{title}" ({year})
    Handlung: "{plot_text}"
    
    AUFGABE:
    Analysiere diesen Film basierend auf dem Framework von Gómez-Zará et al. (2018) zur Erkennung narrativer Archetypen.
    
    DEFINITONEN DER ROLLEN (nach Gómez-Zará et al.):
    1. HELD (Hero): Aktiv, positives Sentiment, Problemlöser/Beschützer.
    2. SCHURKE (Villain): Negativ, verursacht Probleme/Schaden, Konfliktquelle.
    3. OPFER (Victim): Passiv, erleidet Schaden, benötigt Hilfe.

    DEFINITION DER ALTERSGRUPPEN:
    - Kind: Minderjährige, Säuglinge bis Jugendliche.
    - Erwachsener: Personen im arbeitsfähigen Alter, Eltern, Soldaten.
    - Senior: Personen im Rentenalter oder explizit als "alt/greis" beschrieben.

    SCHRITT 1: PROPAGANDA-CHECK (Mandravickaitė et al. 2025)
    Untersuche das "Actor Framing". Werden diese Rollen für eine politische Botschaft missbraucht?
    - Ist es NS-Propaganda? (true/false)
    - Begründung: Kurze Analyse der politischen Instrumentalisierung.
    
    SCHRITT 2: ROLLEN-EXTRAKTION & DEMOGRAFIE
    Identifiziere die Hauptfiguren und ordne sie Archetypen und Altersgruppen zu.
    
    CODEWÖRTER (Charakterisierung):
    Extrahiere 1 bis 5 Adjektive, die den **Charakter** und das **Handeln** der Person beschreiben.
    - WICHTIG: Vermeide rein demografische Adjektive wie "jung", "alt", "deutsch" oder "männlich".
    - FOKUS: Nutze Wörter, die das Wesen beschreiben (z.B. "mutig", "hinterhältig", "naiv", "pflichtbewusst", "grausam").
    - KEINE ERZWUNGENE IDEOLOGIE: Nutze Begriffe wie "arisch" nur, wenn sie explizit im Text stehen.
    - QUALITÄT VOR QUANTITÄT: Nur belegte Eigenschaften extrahieren, nicht halluzinieren.
    
    Antworte als JSON:
    {{
      "film_propaganda": {{
         "is_propaganda": true/false,
         "begruendung": "..."
      }},
      "charaktere": [
        {{ 
          "name": "...", 
          "rolle": "Held/Opfer/Schurke", 
          "alter": "Kind/Erwachsener/Senior",
          "codewoerter": ["Adjektiv1", "Adjektiv2", ...] 
        }}
      ]
    }}
    """
    
    try:
        response = client.models.generate_content(
            model=MODEL_NAME, 
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json"
            )
        )
        return json.loads(response.text)
    except Exception as e:
        time.sleep(1)
        return None

# --- DURCHLAUF ---
results = []
for index, row in df.iterrows():
    title = row[title_col]
    year = row[year_col] if year_col else "Unbekannt"
    plot = str(row.get('plot_text', ''))
    
    if len(plot) < 50: continue
    
    print(f"[{index+1}/{len(df)}] {str(title)[:30]}...", end="\r")
    
    analysis = analyze_film_scientific(title, year, plot)
    
    if analysis:
        analysis["film_titel"] = title
        analysis["film_jahr"] = str(year)
        results.append(analysis)
        
        # Zwischenspeichern alle 20 Filme
        if len(results) % 20 == 0:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
    
    time.sleep(0)

# Finales Speichern
with open(output_file, 'w', encoding='utf-8') as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

print(f"\nFertig! Datei gespeichert: {output_file}")
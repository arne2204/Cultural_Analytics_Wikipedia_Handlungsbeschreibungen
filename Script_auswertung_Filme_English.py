import pandas as pd
from google import genai
from google.genai import types
import json
import time

# --- KONFIGURATION ---
API_KEY = "AIzaSyBcOF1LZ75HrfBC5zrRArPkJVKhwyvFeEs" 

client = genai.Client(api_key=API_KEY)

# Modell
MODEL_NAME = 'gemini-2.0-flash' 

input_file = "ns_filme_mit_handlung_english.csv"  # Deine englische CSV
output_file = "Auswertung_Handlungsbeschreibungen_English_Native.json" 

# --- DATEN LADEN ---
print(f"Lese Datei: {input_file} ...")
try:
    df = pd.read_csv(input_file, sep=';', encoding='utf-8-sig', on_bad_lines='skip')
except:
    df = pd.read_csv(input_file, sep=None, engine='python', encoding='utf-8-sig', on_bad_lines='skip')

# Spalten finden
# In deiner englischen CSV heißt die Datumsspalte 'date' und der Text 'plot_text_en'
year_col = 'date'
title_col = 'filmLabel'
plot_col = 'plot_text_en'

print(f"Starte englische Analyse für {len(df)} Filme...")

# --- ANALYSE FUNKTION ---
def analyze_film_english_native(title, year, plot_text):
    
    # UPDATED PROMPT WITH AGE CLASSIFICATION (ENGLISH VERSION)
    prompt = f"""
    You are an expert in narrative analysis and propaganda research.
    
    Movie: "{title}" ({year})
    Plot: "{plot_text}"
    
    TASK:
    Analyze this film based on the framework by Gómez-Zará et al. (2018) for identifying narrative archetypes.
    
    ROLE DEFINITIONS (according to Gómez-Zará et al.):
    1. HERO: Active, positive sentiment, problem-solver/protector.
    2. VILLAIN: Negative, causes problems/harm, source of conflict.
    3. VICTIM: Passive, suffers harm, requires help/rescue.

    DEFINITION OF AGE GROUPS:
    - Child: Minors, infants to adolescents.
    - Adult: People of working age, parents, soldiers.
    - Senior: People of retirement age or explicitly described as "old", "elderly", or "aged".

    STEP 1: PROPAGANDA CHECK (Mandravickaitė et al. 2025)
    Examine the "Actor Framing." Are these roles misused to send a political message?
    - Is it NS-Propaganda? (true/false)
    - Reasoning: Short analysis of the political framing and instrumentalization.
    
    STEP 2: ROLE EXTRACTION & DEMOGRAPHICS
    Identify the main characters and strictly assign them to the archetypes and age groups mentioned above.
    
    CODE WORDS (Characterization):
    Extract 1 to 5 descriptive adjectives for each character directly from the text that describe their **character** and **actions**.
    - IMPORTANT: Avoid purely demographic adjectives like "young", "old", "German", or "male".
    - FOCUS: Use words that describe their nature or behavior (e.g., "brave", "devious", "naive", "dutiful", "cruel").
    - NO FORCED IDEOLOGY: Only use terms like "Aryan" if they are explicitly stated in the text.
    - QUALITY OVER QUANTITY: Only extract qualities explicitly supported by the text. Do not hallucinate.
    
    Respond strictly as JSON:
    {{
      "film_propaganda": {{
          "is_propaganda": true/false,
          "reasoning": "..."
      }},
      "characters": [
        {{ 
          "name": "...", 
          "role": "Hero/Victim/Villain", 
          "age": "Child/Adult/Senior",
          "code_words": ["Adjective1", "Adjective2", ...] 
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
    plot = str(row.get(plot_col, ''))
    
    # Kurze Plots überspringen
    if len(plot) < 50: continue
    
    print(f"[{index+1}/{len(df)}] {str(title)[:30]}...", end="\r")
    
    analysis = analyze_film_english_native(title, year, plot)
    
    if analysis:
        analysis["film_titel"] = title
        analysis["film_jahr"] = str(year)
        results.append(analysis)
        
        # Zwischenspeichern
        if len(results) % 20 == 0:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
    
    time.sleep(0.1)

# Finales Speichern
with open(output_file, 'w', encoding='utf-8') as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

print(f"\nFertig! Datei gespeichert: {output_file}")
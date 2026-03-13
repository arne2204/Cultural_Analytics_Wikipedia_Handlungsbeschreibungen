import json
import pandas as pd
from collections import Counter
import re
import os

# --- KONFIGURATION ---
input_file = "Auswertung_Handlungsbeschreibungen_English_Native.json"  # Englische Datei
output_json_stats = "Wörter_English_3Phasen.json"
output_excel = "statistik_auswertung_english.xlsx"

# AB WIE VIELEN NENNUNGEN SOLL EIN WORT IN DIE JSON?
THRESHOLD_STATS = 3       

# --- 1. VORBEREITUNG ---
print(f"--- ANALYSE DER DATEI: {input_file} ---")
try:
    with open(input_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
except FileNotFoundError:
    print("Fehler: Datei nicht gefunden.")
    exit()

print(f"{len(data)} Filme geladen. Starte statistische Auswertung...")

# --- 2. DATENSTRUKTUR AUFBAUEN ---
# Wir bleiben intern bei den DEUTSCHEN Bezeichnungen für die Kategorien, 
# damit du die englische und deutsche JSON später gut vergleichen kannst.
stats = {
    "Propaganda": {
        "Gesamt": {"Held": Counter(), "Opfer": Counter(), "Schurke": Counter()},
        "Vor_1939": {"Held": Counter(), "Opfer": Counter(), "Schurke": Counter()},
        "1939_bis_1942": {"Held": Counter(), "Opfer": Counter(), "Schurke": Counter()},
        "Ab_1943": {"Held": Counter(), "Opfer": Counter(), "Schurke": Counter()}
    },
    "Unterhaltung": {
        "Gesamt": {"Held": Counter(), "Opfer": Counter(), "Schurke": Counter()},
        "Vor_1939": {"Held": Counter(), "Opfer": Counter(), "Schurke": Counter()},
        "1939_bis_1942": {"Held": Counter(), "Opfer": Counter(), "Schurke": Counter()},
        "Ab_1943": {"Held": Counter(), "Opfer": Counter(), "Schurke": Counter()}
    }
}

film_counts = {"Propaganda": 0, "Unterhaltung": 0}
film_counts_zeit = {"Vor_1939": 0, "1939_bis_1942": 0, "Ab_1943": 0}

# --- HILFSFUNKTIONEN ---
def get_year(val):
    if val is None:
        return None
    s = str(val)
    match = re.search(r'(19\d{2}|20\d{2})', s)
    if match:
        return int(match.group(0))
    return None

def translate_role(role_en):
    """Übersetzt die englischen Rollen aus dem JSON ins Deutsche für die Statistik"""
    if not role_en: return None
    r = str(role_en).lower()
    if "hero" in r: return "Held"
    if "victim" in r: return "Opfer"
    if "villain" in r: return "Schurke"
    return None

# --- 3. DURCHLAUF ---
rows_for_excel = [] 

for film in data:
    titel = film.get("film_titel", "Unbekannt")
    raw_jahr = film.get("film_jahr")
    jahr = get_year(raw_jahr)
    
    # Propaganda-Check 
    prop_data = film.get("film_propaganda", {})
    if isinstance(prop_data, dict):
        is_prop = prop_data.get("is_propaganda", False)
        # Im englischen Prompt heißt es "reasoning" statt "begruendung"
        begruendung_film = prop_data.get("reasoning", "")
    else:
        is_prop = film.get("is_propaganda", False)
        begruendung_film = ""

    typ_key = "Propaganda" if is_prop else "Unterhaltung"
    film_counts[typ_key] += 1
    
    # Zeit-Einteilung (3 Phasen)
    time_key = None
    if jahr:
        if jahr < 1939:
            time_key = "Vor_1939"
        elif 1939 <= jahr <= 1942:
            time_key = "1939_bis_1942"
        else:
            time_key = "Ab_1943"
            
        film_counts_zeit[time_key] += 1

    # Charaktere durchgehen
    # ACHTUNG: Der Key heißt in der englischen JSON "characters" (nicht "charaktere")
    for char in film.get("characters", []):
        name = char.get("name")
        
        # ACHTUNG: Die Keys heißen "role" und "code_words"
        role_en = char.get("role")
        words = char.get("code_words", [])
        
        # Rolle übersetzen (Hero -> Held)
        rolle_de = translate_role(role_en)

        # Excel-Daten sammeln
        rows_for_excel.append({
            "Film": titel,
            "Jahr": jahr,
            "Typ": typ_key,
            "Zeitraum": time_key if time_key else "Unbekannt",
            "Propaganda_Reasoning": begruendung_film,
            "Name": name,
            "Role_EN": role_en,
            "Role_DE": rolle_de,
            "Code_Words": ", ".join(words) if isinstance(words, list) else str(words)
        })

        # Statistik sammeln (nur wenn die Rolle gemappt werden konnte)
        if rolle_de in ["Held", "Opfer", "Schurke"]:
            if isinstance(words, list):
                for w in words:
                    clean = w.strip().capitalize()
                    if not clean: continue
                    
                    # 1. In GESAMT speichern
                    stats[typ_key]["Gesamt"][rolle_de].update([clean])
                    
                    # 2. In ZEITRAUM speichern
                    if time_key:
                        stats[typ_key][time_key][rolle_de].update([clean])

# --- 4. TERMINAL AUSGABE ---
print("\n" + "="*40)
print("📊 ZUSAMMENFASSUNG")
print("="*40)
total = sum(film_counts.values())
if total > 0:
    print(f"Filme Gesamt: {total}")
    print(f" -> Propaganda:   {film_counts['Propaganda']} ({(film_counts['Propaganda']/total*100):.1f}%)")
    print(f" -> Unterhaltung: {film_counts['Unterhaltung']} ({(film_counts['Unterhaltung']/total*100):.1f}%)")
    print("-" * 20)
    print(f"Zeitliche Einordnung (Erkannte Jahre: {sum(film_counts_zeit.values())}):")
    print(f" -> Friedensjahre (Vor 1939): {film_counts_zeit['Vor_1939']}")
    print(f" -> Kriegsbeginn (1939-1942): {film_counts_zeit['1939_bis_1942']}")
    print(f" -> Totaler Krieg (Ab 1943):  {film_counts_zeit['Ab_1943']}")
else:
    print("Keine Filme verarbeitet.")

# --- 5. SPEICHERN ---

# A) JSON Statistik
print(f"\nSpeichere detaillierte Wortstatistik (Filter: min. {THRESHOLD_STATS} Nennungen)...")
final_stats_json = {}

for typ in stats: 
    final_stats_json[typ] = {}
    for zeit in stats[typ]: 
        final_stats_json[typ][zeit] = {}
        for rolle in stats[typ][zeit]: 
            counter_obj = stats[typ][zeit][rolle]
            filtered_sorted = {
                w: cnt 
                for w, cnt in counter_obj.most_common() 
                if cnt >= THRESHOLD_STATS
            }
            final_stats_json[typ][zeit][rolle] = filtered_sorted

with open(output_json_stats, 'w', encoding='utf-8') as f:
    json.dump(final_stats_json, f, ensure_ascii=False, indent=2)


print(f"✅ Fertig! Dateien gespeichert:")
print(f"   -> {output_json_stats}")

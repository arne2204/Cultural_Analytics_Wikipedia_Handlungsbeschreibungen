import json
import re

# --- KONFIGURATION ---
input_file = "Auswertung_Handlungsbeschreibungen.json"

# --- ZÄHLER INITIALISIEREN ---
stats = {
    "Propaganda": {"Gesamt": 0, "Vor_1940": 0, "Ab_1940": 0},
    "Unterhaltung": {"Gesamt": 0, "Vor_1940": 0, "Ab_1940": 0}
}

# --- HILFSFUNKTION ---
def get_year(val):
    match = re.search(r'(19\d{2}|20\d{2})', str(val))
    return int(match.group(0)) if match else None

# --- DATEN LADEN ---
try:
    with open(input_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
except FileNotFoundError:
    print(f"Fehler: Datei '{input_file}' nicht gefunden.")
    exit()

# --- ANALYSE ---
for film in data:
    # 1. Jahr auslesen
    jahr = get_year(film.get("film_jahr"))
    if not jahr: 
        continue # Filme ohne erkennbares Jahr überspringen

    # 2. Propaganda-Status ermitteln
    prop_info = film.get("film_propaganda", {})
    is_prop = prop_info.get("is_propaganda")
    
    # Fallback, falls die Struktur flach ist
    if is_prop is None:
        is_prop = film.get("is_propaganda", False)

    # 3. Zuweisung
    typ = "Propaganda" if is_prop is True else "Unterhaltung"
    zeit = "Vor_1940" if jahr < 1940 else "Ab_1940"

    # 4. Zähler aktualisieren
    stats[typ]["Gesamt"] += 1
    stats[typ][zeit] += 1

# --- AUSGABE ---
total_filme = stats["Propaganda"]["Gesamt"] + stats["Unterhaltung"]["Gesamt"]

print("="*50)
print(" VERTEILUNG DER FILME (GENRE & ZEITRAUM)")
print("="*50)
print(f"Ausgewertete Filme gesamt: {total_filme}\n")

for typ in ["Propaganda", "Unterhaltung"]:
    print(f"--- {typ.upper()} ---")
    print(f"  Gesamt:   {stats[typ]['Gesamt']} Filme")
    print(f"  Vor 1940: {stats[typ]['Vor_1940']} Filme")
    print(f"  Ab 1940:  {stats[typ]['Ab_1940']} Filme\n")
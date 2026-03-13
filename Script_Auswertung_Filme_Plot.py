import pandas as pd
import json
import re
import itertools
from collections import defaultdict
import statistics  # NEU: Für die Median-Berechnung

# --- KONFIGURATION ---
csv_file = "ns_filme_mit_handlung.csv"          
json_file = "Auswertung_Handlungsbeschreibungen.json" # DEINE NEUE LLM-DATEI
output_file = "AnalysePlot.json"

# --- 1. DATEN LADEN ---
print("Lade Daten...")

# CSV laden
try:
    df = pd.read_csv(csv_file, sep=';', encoding='utf-8-sig', on_bad_lines='skip')
except:
    df = pd.read_csv(csv_file, sep=None, engine='python', encoding='utf-8-sig', on_bad_lines='skip')

# Spalten bereinigen
df.columns = df.columns.str.strip()
possible_names = ['titel', 'Titel', 'filmLabel', 'Label', 'film_titel']
title_col = next((col for col in possible_names if col in df.columns), None)

if not title_col:
    print("FEHLER: Keine Titel-Spalte in CSV gefunden.")
    exit()

print(f"Verwende Spalte '{title_col}' als Filmtitel.")
text_lookup = dict(zip(df[title_col].astype(str).str.strip(), df['plot_text']))

with open(json_file, 'r', encoding='utf-8') as f:
    json_data = json.load(f)

print(f"{len(json_data)} analysierte Filme geladen.")

# --- 2. HILFSFUNKTIONEN ---
def get_year(val):
    if val is None: return None
    match = re.search(r'(19\d{2}|20\d{2})', str(val))
    return int(match.group(0)) if match else None

def find_name_positions(text, name):
    if not text or not name or name == "Unbekannt": return []
    # Suche Case-Insensitive
    positions = [m.start() for m in re.finditer(re.escape(name), text, re.IGNORECASE)]
    
    # Fallback auf Nachnamen, wenn der volle Name nicht gefunden wird
    if not positions and " " in name:
        lastname = name.split(" ")[-1]
        if len(lastname) > 3: 
            positions = [m.start() for m in re.finditer(re.escape(lastname), text, re.IGNORECASE)]
    return positions

# --- 3. DATEN-CONTAINER VORBEREITEN (2 PHASEN) ---
phasen = ["Vor_1940", "Ab_1940"]
typen = ["Propaganda", "Unterhaltung"]

timeline = {typ: {phase: defaultdict(list) for phase in phasen} for typ in typen}
interactions = {typ: {phase: defaultdict(int) for phase in phasen} for typ in typen}
interaction_totals = {typ: {phase: 0 for phase in phasen} for typ in typen}

PROXIMITY_WINDOW = 300 # Zeichen-Abstand für eine "Interaktion"

# --- 4. ANALYSE DURCHLAUF ---
for entry in json_data:
    titel = entry.get("film_titel", "").strip()
    
    # Text holen (Versuche exakt, dann fuzzy)
    plot_text = text_lookup.get(titel)
    if not plot_text:
         for csv_titel, text in text_lookup.items():
            if titel in csv_titel or csv_titel in titel: # Einfacher Fuzzy Match
                plot_text = text
                break
    
    if not plot_text or not isinstance(plot_text, str) or len(plot_text) < 50:
        continue

    text_len = len(plot_text)

    # A) PROPAGANDA CHECK (Aus neuer JSON Struktur)
    prop_data = entry.get("film_propaganda", {})
    if isinstance(prop_data, dict):
        is_prop = prop_data.get("is_propaganda", False)
    else:
        is_prop = entry.get("is_propaganda", False) # Fallback
    
    typ = "Propaganda" if is_prop is True else "Unterhaltung"

    # B) JAHR CHECK & 2-PHASEN EINTEILUNG
    jahr = get_year(entry.get("film_jahr"))
    if not jahr: continue
    
    if jahr < 1940: 
        time_key = "Vor_1940"
    else: 
        time_key = "Ab_1940"

    # C) CHARAKTERE & POSITIONEN
    valid_chars = []
    for char in entry.get("charaktere", []):
        rolle_raw = char.get("rolle", "")
        if not rolle_raw: continue
        
        # Säubern und prüfen, ob es eine der 3 Ziel-Rollen ist
        rolle_clean = str(rolle_raw).strip().capitalize()
        if rolle_clean not in ["Held", "Opfer", "Schurke"]:
            continue
            
        name = char.get("name")
        
        if name:
            positions = find_name_positions(plot_text, name)
            if positions:
                # Zeitstrahl (Erstes Auftreten 0.00 - 1.00)
                first_pos = positions[0] / text_len
                timeline[typ][time_key][rolle_clean].append(first_pos)
                
                valid_chars.append({"rolle": rolle_clean, "positions": positions})

    # D) INTERAKTIONEN (Wer wird nah beieinander im Text erwähnt?)
    if len(valid_chars) > 1:
        for char_a, char_b in itertools.combinations(valid_chars, 2):
            roles = sorted([char_a["rolle"], char_b["rolle"]])
            combo_key = f"{roles[0]} vs {roles[1]}"
            
            has_interaction = False
            for pos_a in char_a["positions"]:
                for pos_b in char_b["positions"]:
                    if abs(pos_a - pos_b) <= PROXIMITY_WINDOW:
                        has_interaction = True
                        break
                if has_interaction: break
            
            if has_interaction:
                interactions[typ][time_key][combo_key] += 1
                interaction_totals[typ][time_key] += 1

# --- 5. AUSWERTUNG ANZEIGEN ---
print("\n" + "="*70)
print("1. ZEITSTRAHL: WANN TAUCHEN ROLLEN AUF? (Median-Position)")
print("   (0.00 = Anfang des Textes, 1.00 = Ende des Textes)")
print("="*70)

for typ in typen:
    print(f"\n### {typ.upper()} ###")
    for zeit in phasen:
        print(f"  > {zeit}:")
        found_data = False
        for rolle in ["Held", "Opfer", "Schurke"]:
            vals = timeline[typ][zeit].get(rolle, [])
            if vals:
                # NEU: Median statt Durchschnitt
                med = statistics.median(vals)
                print(f"    {rolle:<10}: Median {med:.2f} (n={len(vals)})")
                found_data = True
        if not found_data: print("    (Keine Daten)")

print("\n" + "="*70)
print("2. INTERAKTIONEN: WER WIRD ZUSAMMEN GENANNT?")
print("="*70)

for typ in typen:
    print(f"\n### {typ.upper()} ###")
    for zeit in phasen:
        total = interaction_totals[typ][zeit]
        print(f"  > {zeit} (Total Interaktionen: {total})")
        
        if total == 0:
            print("    (Keine Interaktionen gefunden)")
            continue
            
        # Interaktionen sortieren
        sorted_inter = sorted(interactions[typ][zeit].items(), key=lambda x: x[1], reverse=True)
        for combo, count in sorted_inter: 
            pct = count / total * 100
            print(f"    {combo:<20}: {count:>3}x ({pct:.1f}%)")

# --- 6. EXPORT ---
# Helper für JSON Export (defaultdict zu dict konvertieren)
def default_to_regular(d):
    if isinstance(d, defaultdict):
        d = {k: default_to_regular(v) for k, v in d.items()}
    return d

export_data = {
    "timeline": default_to_regular(timeline),
    "interactions": default_to_regular(interactions)
}

with open(output_file, 'w', encoding='utf-8') as f:
    json.dump(export_data, f, ensure_ascii=False, indent=2)

print(f"\nDaten gespeichert in: {output_file}")–
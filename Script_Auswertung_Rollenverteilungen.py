import json
from collections import Counter
import re

# --- KONFIGURATION ---
input_file = "Auswertung_Handlungsbeschreibungen.json"
output_file = "RollenverteilungFinal.json"
# --- 1. DATEN LADEN ---
print(f"--- FINALE ANALYSE (Propaganda-Boolean & 3 Rollen) ---")
try:
    with open(input_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
except FileNotFoundError:
    print(f"Fehler: Datei '{input_file}' nicht gefunden.")
    exit()

# --- 2. HILFSFUNKTIONEN ---

def get_year(val):
    # Holt Jahr aus Strings wie "01.01.1939" oder "1939"
    match = re.search(r'(19\d{2}|20\d{2})', str(val))
    return int(match.group(0)) if match else None

def map_role(rolle_raw):
    """
    Mappt Begriffe auf die 3 Hauptkategorien: Held, Opfer, Schurke.
    Falls deine Daten schon sauber sind, greifen die direkten Vergleiche.
    """
    if not rolle_raw: return None
    s = str(rolle_raw).strip().lower()
    
    # 1. SCHURKE
    if any(x in s for x in ["schurke", "verbrecher", "täter", "antagonist", "drahtzieher", "böse", "feind", "spion"]):
        return "Schurke"
    
    # 2. HELD
    if any(x in s for x in ["held", "polizist", "kommissar", "soldat", "kämpfer", "protagonist", "retter", "arzt", "offizier"]):
        return "Held"
        
    # 3. OPFER
    if any(x in s for x in ["opfer", "verfolgte", "tote", "leidtragende", "geschädigte"]):
        return "Opfer"
        
    return None

def normalize_age(age_str):
    if not age_str: return "Unbekannt"
    s = str(age_str).strip().lower()
    if "kind" in s: return "Kind"
    if "jugend" in s or "teen" in s: return "Jugendlich"
    if "erwachsen" in s: return "Erwachsener"
    if "senior" in s or "alt" in s: return "Senior"
    return s.capitalize()

# --- 3. DATEN-CONTAINER ---
# Struktur: Typ -> Zeitraum -> Daten
stats = {
    "Propaganda": {
        "Vor_1940": {"total": 0, "rollen": Counter(), "alter": {"Held": Counter(), "Opfer": Counter(), "Schurke": Counter()}},
        "Ab_1940":  {"total": 0, "rollen": Counter(), "alter": {"Held": Counter(), "Opfer": Counter(), "Schurke": Counter()}}
    },
    "Unterhaltung": {
        "Vor_1940": {"total": 0, "rollen": Counter(), "alter": {"Held": Counter(), "Opfer": Counter(), "Schurke": Counter()}},
        "Ab_1940":  {"total": 0, "rollen": Counter(), "alter": {"Held": Counter(), "Opfer": Counter(), "Schurke": Counter()}}
    }
}

valid_roles = ["Held", "Opfer", "Schurke"]

# --- 4. HAUPTDURCHLAUF ---
for film in data:
    # A) JAHR
    jahr = get_year(film.get("film_jahr"))
    if not jahr: continue # Ohne Jahr keine Statistik

    # B) PROPAGANDA STATUS (Deine neue Struktur)
    # Wir schauen in das Objekt "film_propaganda" nach dem Key "is_propaganda"
    prop_info = film.get("film_propaganda", {})
    
    # Sicherstellen, dass wir einen Boolean bekommen (True/False)
    is_prop = prop_info.get("is_propaganda")
    
    # Fallback: Falls es doch mal flach im JSON liegt (zur Sicherheit)
    if is_prop is None:
        is_prop = film.get("is_propaganda", False)

    typ = "Propaganda" if is_prop is True else "Unterhaltung"
    zeit = "Vor_1940" if jahr < 1940 else "Ab_1940"

    # C) ROLLEN & ALTER
    for char in film.get("charaktere", []):
        raw_rolle = char.get("rolle")
        rolle = map_role(raw_rolle) # Ordnet "Verbrecher" automatisch "Schurke" zu
        alter = normalize_age(char.get("alter"))

        if rolle in valid_roles:
            target = stats[typ][zeit]
            target["total"] += 1
            target["rollen"].update([rolle])
            target["alter"][rolle].update([alter])

# --- 5. VISUALISIERUNG (TERMINAL) ---
def print_block(titel, data_dict):
    total = data_dict["total"]
    if total == 0:
        print(f"  (Keine Daten für {titel})")
        return

    print(f"\n  >>> {titel} (Basis: {total} Figuren)")
    print(f"  {'ROLLE':<12} | {'ANZAHL':<6} | {'ANTEIL':<8} | {'TOP ALTERSGRUPPE'}")
    print("  " + "-"*60)
    
    for r in valid_roles:
        count = data_dict["rollen"][r]
        pct = (count / total * 100)
        
        # Häufigstes Alter ermitteln
        age_c = data_dict["alter"][r]
        if age_c:
            top_age_tuple = age_c.most_common(1)[0]
            age_str = f"{top_age_tuple[0]}"
        else:
            age_str = "-"

        print(f"  {r:<12} | {count:<6} | {pct:>5.1f}%  | {age_str}")

# AUSGABE
print("\n" + "="*70)
print(f"STATISTISCHE AUSWERTUNG (Input: {len(data)} Filme)")
print("="*70)

for typ in ["Propaganda", "Unterhaltung"]:
    print("\n" + "#"*70)
    print(f"KATEGORIE: {typ.upper()}")
    print("#"*70)

    data_vor = stats[typ]["Vor_1940"]
    data_ab = stats[typ]["Ab_1940"]

    print_block("VOR 1940", data_vor)
    print_block("AB 1940 (Kriegsbeginn)", data_ab)

    # Trend-Berechnung
    print(f"\n  --- TREND ({typ}) ---")
    if data_vor["total"] > 0 and data_ab["total"] > 0:
        for r in valid_roles:
            pct_vor = (data_vor["rollen"][r] / data_vor["total"] * 100)
            pct_ab  = (data_ab["rollen"][r] / data_ab["total"] * 100)
            delta = pct_ab - pct_vor
            
            icon = "➡️"
            if delta > 2.0: icon = "↗️ (steigt)"
            if delta < -2.0: icon = "↘️ (sinkt)"
            
            print(f"  {r:<10}: {pct_vor:.1f}% -> {pct_ab:.1f}% ({delta:+.1f}%) {icon}")
    else:
        print("  Zu wenige Daten für einen Trendvergleich.")

# --- 6. EXPORT ALS JSON ---
clean_stats = {}
for t in stats:
    clean_stats[t] = {}
    for z in stats[t]:
        clean_stats[t][z] = {
            "total_figuren": stats[t][z]["total"],
            "rollen_verteilung": dict(stats[t][z]["rollen"]),
            "alters_details": {r: dict(c) for r, c in stats[t][z]["alter"].items()}
        }

with open(output_file, 'w', encoding='utf-8') as f:
    json.dump(clean_stats, f, ensure_ascii=False, indent=2)

print(f"\n[Daten gespeichert]: {output_file}")
import wikipediaapi
import pandas as pd
import time

# Initialisierung (User Agent ist wichtig!)
wiki_wiki = wikipediaapi.Wikipedia(
    user_agent='as64nivi@studser.uni-leipzig.de',
    language='de',
    extract_format=wikipediaapi.ExtractFormat.WIKI
)

input_csv = "query.csv"  # Name deiner Datei mit den Links
output_csv = "ns_filme_mit_handlung_englisch.csv"
# --- FUNKTION ZUR PRÜFUNG ---
def check_english_link(wiki_url):
    try:
        if pd.isna(wiki_url) or "wikipedia.org" not in str(wiki_url):
            return None, "Kein Link"
        
        # Titel aus URL extrahieren (alles nach /wiki/)
        # z.B. https://de.wikipedia.org/wiki/Das_Testament_des_Dr._Mabuse_(1933)
        # -> Das_Testament_des_Dr._Mabuse_(1933)
        title_part = wiki_url.split("/wiki/")[-1]
        
        # URL-Encoding entfernen (z.B. %20 -> Leerzeichen)
        clean_title = unquote(title_part)
        
        # Seite laden
        page_py = wiki_wiki.page(clean_title)
        
        if not page_py.exists():
            return None, "Seite nicht gefunden"
        
        # Sprachlinks prüfen
        langlinks = page_py.langlinks
        if 'en' in langlinks:
            return langlinks['en'].fullurl, "Vorhanden"
        else:
            return None, "Nicht vorhanden"
            
    except Exception as e:
        return None, f"Fehler: {str(e)}"

# --- HAUPTPROGRAMM ---
print(f"Lese Datei: {input_csv} ...")
try:
    # CSV einlesen
    df = pd.read_csv(input_csv)
    
    # Neue Spalten erstellen
    df['en_wiki_link'] = None
    df['status'] = None
    
    print(f"Prüfe {len(df)} Filme auf englische Artikel...")
    
    # Durch jede Zeile iterieren
    for index, row in df.iterrows():
        german_link = row['wikipediaLink']
        film_label = row['filmLabel']
        
        # Prüfung durchführen
        en_link, status = check_english_link(german_link)
        
        # Ergebnis speichern
        df.at[index, 'en_wiki_link'] = en_link
        df.at[index, 'status'] = status
        
        # Ausgabe im Terminal (damit man sieht, dass was passiert)
        symbol = "✅" if en_link else "❌"
        print(f"[{index+1}/{len(df)}] {symbol} {film_label} -> {status}")
        
        # Kurze Pause um Wikipedia nicht zu überlasten
        time.sleep(0.1)

    # Speichern
    print(f"\nFertig! Speichere Ergebnisse in: {output_csv}")
    df.to_csv(output_csv, index=False)

except FileNotFoundError:
    print(f"Fehler: Die Datei '{input_csv}' wurde nicht gefunden.")
except Exception as e:
    print(f"Ein unerwarteter Fehler ist aufgetreten: {e}")
import pandas as pd
import wikipediaapi
import urllib.parse
import time

# --- KONFIGURATION ---
input_file = "query2.csv"  # Deine Datei mit den englischen Links
output_file = "ns_filme_mit_handlung_english.csv"

# 1. Setup der Wikipedia-API auf ENGLISCH
wiki_wiki = wikipediaapi.Wikipedia(
    user_agent='as64nivi@studser.uni-leipzig.de',
    language='en',  # WICHTIG: Hier auf 'en' gestellt!
    extract_format=wikipediaapi.ExtractFormat.WIKI
)

# 2. Lade deine CSV-Datei
print(f"Lese Datei: {input_file} ...")
try:
    df = pd.read_csv(input_file)
except Exception as e:
    print(f"Fehler beim Lesen der Datei: {e}")
    exit()

# Wir nehmen an, die Spalte heißt 'englishLink' (aus dem vorherigen Skript)
# Falls sie leer ist, überspringen wir die Zeile gleich
df = df.dropna(subset=['englishLink'])
print(f"Anzahl Filme mit englischem Link: {len(df)}")

# Funktion, um den Plot zu extrahieren
def get_plot_from_english_wikipedia(url):
    if pd.isna(url) or "wikipedia.org" not in str(url):
        return None
    
    # Titel aus URL holen (alles nach /wiki/)
    try:
        page_title_encoded = url.split("/wiki/")[-1]
        page_title = urllib.parse.unquote(page_title_encoded)
    except:
        return None
    
    page = wiki_wiki.page(page_title)
    
    if not page.exists():
        return None

    # ENGLISCHE Abschnittsüberschriften
    # "Plot" ist der Standard, aber manchmal heißt es auch anders
    possible_sections = ["Plot", "Synopsis", "Plot summary", "Story", "Premise"]
    
    # 1. Versuch: Suche nach spezifischer Section
    for section_name in possible_sections:
        section = page.section_by_title(section_name)
        if section:
             return section.text.replace('\n', ' ').replace('\r', '').strip()
    
    # 2. Versuch: Manchmal ist der Plot direkt der erste Abschnitt nach der Einleitung
    # (Das ist bei englischen Wikis seltener, aber möglich)
    
    return None 

# 3. Durchlauf starten
plots = []
print(f"Starte Download für {len(df)} Einträge...")

for index, row in df.iterrows():
    title = row['filmLabel'] # Oder wie deine Titel-Spalte heißt
    url = row['englishLink']
    
    print(f"[{index+1}/{len(df)}] Suche Plot für: {str(title)[:30]}...", end="\r")
    
    plot_text = get_plot_from_english_wikipedia(url)
    plots.append(plot_text)
    
    #time.sleep(0.1) 

# Daten speichern
# Wir erstellen eine Kopie, damit wir keine SettingWithCopyWarning kriegen
df_result = df.copy()
df_result['plot_text_en'] = plots

# Nur die speichern, wo wir auch was gefunden haben
df_clean = df_result.dropna(subset=['plot_text_en'])
# Leere Strings rausfiltern
df_clean = df_clean[df_clean['plot_text_en'] != ""]

print(f"\n\nFertig! {len(df_clean)} englische Handlungsbeschreibungen gefunden.")

# Speichern
df_clean.to_csv(output_file, index=False, encoding='utf-8-sig', sep=';') 

print(f"Daten gespeichert in: {output_file}")
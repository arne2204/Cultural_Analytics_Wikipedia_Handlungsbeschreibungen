import pandas as pd

# --- DATEINAMEN ---
file_german = "query.csv"           
file_english = "query_english.csv"  
output_file = "query2.csv"

print("Lade Dateien...")

# 1. Einlesen
df_de = pd.read_csv(file_german)
df_en = pd.read_csv(file_english)

# 2. Die IDs der deutschen Liste holen
valid_ids = set(df_de['film'])

print(f"Anzahl Filme in deutscher Liste: {len(valid_ids)}")
print(f"Anzahl Filme in englischer Liste (ungefiltert): {len(df_en)}")

# 3. Filtern
df_en_clean = df_en[df_en['film'].isin(valid_ids)].copy()

print(f"Anzahl Filme nach Bereinigung: {len(df_en_clean)}")

# --- HIER WAR DER FEHLER ---
# Wir benennen die Spalte 'enWiki' (aus deiner CSV) in 'englishLink' um
# Damit der Merge funktioniert und die Spalte eindeutig ist
df_en_clean = df_en_clean.rename(columns={'enWiki': 'englishLink'})

# Jetzt wählen wir nur ID und den neuen Link aus
# Da wir umbenannt haben, existiert 'englishLink' jetzt
df_en_mini = df_en_clean[['film', 'englishLink']]

# 4. Merge: Deutsche Liste + Englischer Link
df_final = pd.merge(df_de, df_en_mini, on='film', how='left')

# Speichern
df_final.to_csv(output_file, index=False)
print(f"Fertig! Datei gespeichert als: {output_file}")
print("Hinweis: Filme ohne englischen Artikel haben ein leeres Feld in 'englishLink'.")
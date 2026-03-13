import matplotlib.pyplot as plt
from wordcloud import WordCloud

# --- DEINE DATEN (Erweitert um Schurken) ---
words_data = {
    "Propaganda_Held": {
        "fanatisch": 9, "soldatisch": 8, "hart": 8, "kameradschaftlich": 7, 
        "pflichtbewusst": 7, "deutsch": 6, "opferbereit": 6, "stählern": 5
    },
    "Unterhaltung_Held": {
        "verliebt": 9, "charmant": 8, "eifersüchtig": 7, "elegant": 7, 
        "treu": 6, "musikalisch": 6, "galant": 5, "berufstätig": 5
    },
    
    "Propaganda_Opfer": {
        "ermordet": 9, "wehrlos": 8, "gequält": 8, "verraten": 7, 
        "deutsch": 7, "bedroht": 6, "ausgebeutet": 6, "unschuldig": 5
    },
    "Unterhaltung_Opfer": {
        "unglücklich": 9, "einsam": 8, "krank": 7, "verlassen": 7, 
        "missverstanden": 6, "arm": 6, "naiv": 5, "liebeskrank": 5
    },

    "Propaganda_Schurke": {
        "hinterhältig": 10, "fremd": 9, "gierig": 8, "verschwörerisch": 8, 
        "feige": 7, "grausam": 7, "manipulativ": 6, "parasitär": 6
    },
    "Unterhaltung_Schurke": {
        "kriminell": 10, "skrupellos": 9, "arrogant": 8, "erpresserisch": 7, 
        "eifersüchtig": 7, "brutal": 6, "betrügerisch": 6, "spieler": 5
    }
}

# --- FUNKTION: FLACHE WOLKEN ERSTELLEN ---
def create_cloud(freq_dict, filename, color_func):
    wc = WordCloud(
        width=1000, height=300, # Format: Sehr breit, wenig hoch (Banner-Artig)
        background_color="rgba(255, 255, 255, 0)", mode="RGBA",
        max_font_size=110, min_font_size=20,
        color_func=color_func,
        font_path=None 
    ).generate_from_frequencies(freq_dict)
    
    plt.figure(figsize=(8, 2.5)) # Seitenverhältnis anpassen
    plt.imshow(wc, interpolation="bilinear")
    plt.axis("off")
    plt.tight_layout(pad=0)
    plt.savefig(filename, dpi=300, transparent=True)
    plt.close()

# --- FARBEN (Grau/Schwarz für Schurken dazu) ---
def col_prop(word, **kwargs): return "hsl(0, 80%%, %d%%)" % (30) # Rot
def col_ent(word, **kwargs): return "hsl(210, 60%%, %d%%)" % (40) # Blau
def col_villain_prop(word, **kwargs): return "hsl(0, 0%%, %d%%)" % (20) # Fast Schwarz/Dunkelrot
def col_villain_ent(word, **kwargs): return "hsl(0, 0%%, %d%%)" % (40) # Grau

# --- GENERIERUNG ---
# Helden
create_cloud(words_data["Propaganda_Held"], "1_Prop_Held.png", col_prop)
create_cloud(words_data["Unterhaltung_Held"], "2_Ent_Held.png", col_ent)
# Opfer
create_cloud(words_data["Propaganda_Opfer"], "3_Prop_Opfer.png", col_prop)
create_cloud(words_data["Unterhaltung_Opfer"], "4_Ent_Opfer.png", col_ent)
# Schurken
create_cloud(words_data["Propaganda_Schurke"], "5_Prop_Schurke.png", col_villain_prop)
create_cloud(words_data["Unterhaltung_Schurke"], "6_Ent_Schurke.png", col_villain_ent)

print("6 flache Banner-Wortwolken erstellt.")
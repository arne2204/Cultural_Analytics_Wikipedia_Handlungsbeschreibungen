import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# --- 1. DATEN VORBEREITEN ---
# Wir erfassen alle 4 Zeiträume für Helden UND Opfer
data = [
    # HELDEN
    {"Genre": "Propaganda", "Zeit": "Vor 1939", "Rolle": "Held", "Kind": 4, "Total": 89},
    {"Genre": "Propaganda", "Zeit": "Ab 1939", "Rolle": "Held", "Kind": 9, "Total": 139},
    {"Genre": "Unterhaltung", "Zeit": "Vor 1939", "Rolle": "Held", "Kind": 4, "Total": 296},
    {"Genre": "Unterhaltung", "Zeit": "Ab 1939", "Rolle": "Held", "Kind": 3, "Total": 230},
    
    # OPFER
    {"Genre": "Propaganda", "Zeit": "Vor 1939", "Rolle": "Opfer", "Kind": 4, "Total": 49},
    {"Genre": "Propaganda", "Zeit": "Ab 1939", "Rolle": "Opfer", "Kind": 3, "Total": 70},
    {"Genre": "Unterhaltung", "Zeit": "Vor 1939", "Rolle": "Opfer", "Kind": 9, "Total": 76},
    {"Genre": "Unterhaltung", "Zeit": "Ab 1939", "Rolle": "Opfer", "Kind": 6, "Total": 60},
]

df = pd.DataFrame(data)

# Quote berechnen (Anteil Kinder an der jeweiligen Gruppe)
df["Quote"] = df["Kind"] / df["Total"] * 100

# --- 2. GRAFIK ERSTELLEN (2 Subplots) ---
fig, axes = plt.subplots(1, 2, figsize=(14, 6))

# Farben definieren (Rot für Propaganda, Blau für Unterhaltung)
palette = {"Propaganda": "#d62728", "Unterhaltung": "#1f77b4"}

# --- LINKES DIAGRAMM: KINDER ALS HELDEN ---
sns.barplot(
    data=df[df["Rolle"] == "Held"], 
    x="Zeit", y="Quote", hue="Genre", 
    ax=axes[0], palette=palette, edgecolor="black"
)
axes[0].set_title('Kinder als HELDEN\n(Aktive Kämpfer)', fontsize=14, fontweight='bold')
axes[0].set_ylabel('Anteil an allen Helden (%)', fontsize=12)
axes[0].set_xlabel('')
axes[0].set_ylim(0, 14) # Einheitliche Skala für Vergleichbarkeit
axes[0].grid(axis='y', linestyle='--', alpha=0.3)
axes[0].get_legend().remove() # Legende machen wir zentral

# Werte anschreiben (Helden)
for container in axes[0].containers:
    # Wir müssen etwas tricksen, um die absoluten Zahlen zu holen
    # Da Seaborn die Reihenfolge behält, iterieren wir parallel
    labels = []
    for bar in container:
        # Finde den passenden Wert im DataFrame basierend auf der Höhe
        height = bar.get_height()
        if height > 0:
            # Suche grob passenden Eintrag (Floating Point Toleranz beachten oder über Index gehen)
            # Einfacher: Wir nutzen die Höhe direkt für den Text
            row = df[(df["Rolle"]=="Held") & (abs(df["Quote"]-height) < 0.01)].iloc[0] # Trick zum Finden
            labels.append(f'{height:.1f}%\n({int(row["Kind"])}/{int(row["Total"])})')
        else:
            labels.append("")
    axes[0].bar_label(container, labels=labels, padding=3, fontsize=10, fontweight='bold')


# --- RECHTES DIAGRAMM: KINDER ALS OPFER ---
sns.barplot(
    data=df[df["Rolle"] == "Opfer"], 
    x="Zeit", y="Quote", hue="Genre", 
    ax=axes[1], palette=palette, edgecolor="black"
)
axes[1].set_title('Kinder als OPFER\n(Leidtragende)', fontsize=14, fontweight='bold')
axes[1].set_ylabel('Anteil an allen Opfern (%)', fontsize=12)
axes[1].set_xlabel('')
axes[1].set_ylim(0, 14) # Gleiche Skala wie links!
axes[1].grid(axis='y', linestyle='--', alpha=0.3)

# Werte anschreiben (Opfer)
for container in axes[1].containers:
    labels = []
    for bar in container:
        height = bar.get_height()
        if height > 0:
            # Suche passenden Eintrag für Opfer
            # Wir filtern nach Opfer und der exakten Höhe
            candidates = df[(df["Rolle"]=="Opfer") & (abs(df["Quote"]-height) < 0.001)]
            if not candidates.empty:
                # Falls mehrere Treffer (z.B. gleiche Quote), nehme den ersten, der zum x-Wert passt
                # Hier vereinfacht:
                row = candidates.iloc[0]
                labels.append(f'{height:.1f}%\n({int(row["Kind"])}/{int(row["Total"])})')
            else:
                 labels.append("")
        else:
            labels.append("")
    axes[1].bar_label(container, labels=labels, padding=3, fontsize=10, fontweight='bold')

# Gemeinsame Legende
handles, labels = axes[1].get_legend_handles_labels()
axes[1].get_legend().remove()
fig.legend(handles, labels, loc='upper center', bbox_to_anchor=(0.5, 0.05), ncol=2, fontsize=12, title="Film-Typ")

plt.tight_layout(rect=[0, 0.05, 1, 1]) # Platz für Legende unten lassen
plt.savefig('Kinder_Rollen_Vergleich_Komplett.png', dpi=300)
plt.show()
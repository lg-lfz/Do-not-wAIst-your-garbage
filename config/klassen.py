
"""
Zentrale Klassendefinitionen für das Müll-KI-Projekt.
"""

# Interne KI-Klassen
PAPER = "PAPER"
PLASTIC = "PLASTIC"
ORGANIC = "ORGANIC"
RESIDUAL = "RESIDUAL"

# Zuordnung der Klassen zu den Müllbehältern
MUELL_MAPPING = {
    PAPER: "Papiertonne",
    PLASTIC: "Gelber Sack",
    ORGANIC: "Biotonne",
    RESIDUAL: "Restmülltonne",
}

# Alle gültigen Klassen
KLASSEN = [
    PAPER,
    PLASTIC,
    ORGANIC,
    RESIDUAL,
]

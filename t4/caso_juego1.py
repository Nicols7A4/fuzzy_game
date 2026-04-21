# caso_juego1.py — FuzzySmash: motor de decisión difusa para NPC de pelea
#
# Entradas  (3): Relative_Distance, NPC_Damage_Percent, Edge_Proximity
# Salida    (1): Combat_Posture  [0-100]
#                  0-35  Hard_Defense
#                 24-60  Tactical_Evasion
#                 48-84  Projectile_Spam
#                 72-100 Aggressive_Melee

from mamdani import LinguisticVar, Mamdani, trapezoid, triangle


# ═══════════════════════════════════════════════════════════
# 1. VARIABLES LINGÜÍSTICAS
# ═══════════════════════════════════════════════════════════

distance = (
    LinguisticVar("Relative_Distance", [0, 500], "units")
    .add_set("Close_Combat", trapezoid(  0,   0,  90, 180))
    .add_set("Mid_Range",    triangle( 120, 250, 380))
    .add_set("Far_Away",     trapezoid(300, 400, 500, 500))
)

damage = (
    LinguisticVar("NPC_Damage_Percent", [0, 200], "%")
    .add_set("Healthy",  trapezoid(  0,  0,  45,  95))
    .add_set("Injured",  triangle(  60, 110, 160))
    .add_set("Critical", trapezoid(130, 170, 200, 200))
)

edge = (
    LinguisticVar("Edge_Proximity", [0, 100], "units")
    .add_set("Center",      trapezoid( 0,  0, 22, 46))
    .add_set("Near_Edge",   triangle( 28, 55, 82))
    .add_set("Danger_Zone", trapezoid(68, 85, 100, 100))
)

posture = (
    LinguisticVar("Combat_Posture", [0, 100])
    .add_set("Hard_Defense",      trapezoid( 0,  0, 15, 35))
    .add_set("Tactical_Evasion",  trapezoid(24, 36, 48, 60))
    .add_set("Projectile_Spam",   trapezoid(48, 60, 72, 84))
    .add_set("Aggressive_Melee",  trapezoid(72, 84, 100, 100))
)


# ═══════════════════════════════════════════════════════════
# 2. SISTEMA Y REGLAS
# ═══════════════════════════════════════════════════════════
#
# Sintaxis de cláusula:
#   (var, "conjunto")          ← positivo
#   (var, "conjunto", "NOT")   ← negado  →  1 - μ
#
# op="AND" (default) → min de todas las cláusulas
# op="OR"            → max de todas las cláusulas

D  = distance
HP = damage
E  = edge

npc = Mamdani(outputs=[posture])
R   = npc.add_rule   # alias corto

# ── Reglas cerca (Close_Combat) ──────────────────────────
R([(D,"Close_Combat"),(HP,"Healthy"),(E,"Center")],      "Aggressive_Melee")  # R1
R([(D,"Close_Combat"),(HP,"Healthy"),(E,"Near_Edge")],   "Tactical_Evasion")  # R2
R([(D,"Close_Combat"),(HP,"Healthy"),(E,"Danger_Zone")], "Hard_Defense")      # R3
R([(D,"Close_Combat"),(HP,"Injured")],                   "Tactical_Evasion")  # R4
R([(D,"Close_Combat"),(HP,"Critical")],                  "Hard_Defense")      # R5

# ── Reglas rango medio (Mid_Range) ───────────────────────
R([(D,"Mid_Range"),(HP,"Healthy"),(E,"Center")],         "Aggressive_Melee")  # R6
R([(D,"Mid_Range"),(HP,"Healthy"),(E,"Near_Edge")],      "Projectile_Spam")   # R7
R([(D,"Mid_Range"),(HP,"Healthy"),(E,"Danger_Zone")],    "Tactical_Evasion")  # R8
R([(D,"Mid_Range"),(HP,"Injured")],                      "Projectile_Spam")   # R9
R([(D,"Mid_Range"),(HP,"Critical")],                     "Hard_Defense")      # R10

# ── Reglas lejos (Far_Away) ──────────────────────────────
R([(D,"Far_Away"),(HP,"Healthy")],                       "Projectile_Spam")   # R11
R([(D,"Far_Away"),(HP,"Injured")],                       "Projectile_Spam")   # R12
R([(D,"Far_Away"),(HP,"Critical")],                      "Tactical_Evasion")  # R13

# ── Reglas de supervivencia y control espacial ───────────
R([(HP,"Critical"),(E,"Danger_Zone")],                   "Hard_Defense")      # R14
R([(E,"Danger_Zone"),(D,"Far_Away","NOT")],              "Hard_Defense")      # R15  NOT
R([(E,"Center"),(HP,"Healthy"),(D,"Far_Away","NOT")],    "Aggressive_Melee")  # R16  NOT
R([(E,"Center"),(HP,"Injured"),(D,"Far_Away")],          "Projectile_Spam")   # R17
R([(HP,"Critical"),(E,"Danger_Zone")],     "Hard_Defense",      op="OR")      # R18  OR
R([(D,"Far_Away"),(E,"Near_Edge")],        "Projectile_Spam",   op="OR")      # R19  OR
R([(HP,"Injured"),(E,"Center"),(D,"Close_Combat","NOT")],  "Tactical_Evasion")# R20  NOT


# ═══════════════════════════════════════════════════════════
# 3. FUNCIÓN DE DECISIÓN  (interfaz para el motor de juego)
# ═══════════════════════════════════════════════════════════

POSTURE_LABELS = {
    (0,  35): "Hard_Defense",
    (24, 60): "Tactical_Evasion",
    (48, 84): "Projectile_Spam",
    (72,100): "Aggressive_Melee",
}

def posture_label(value):
    """Etiqueta dominante según el valor crisp de Combat_Posture."""
    best, best_score = "Unknown", -1
    for (lo, hi), label in POSTURE_LABELS.items():
        if lo <= value <= hi:
            # centro del conjunto; cuanto más cerca, más dominante
            mid = (lo + hi) / 2
            score = 1 - abs(value - mid) / (hi - lo)
            if score > best_score:
                best, best_score = label, score
    return best

def decide(dist_val, dmg_val, edge_val, verbose=False):
    """
    Recibe tres valores crisp y retorna:
        { "posture_value": float, "posture_label": str }
    """
    result = npc.compute(
        inputs={D: dist_val, HP: dmg_val, E: edge_val},
        verbose=verbose
    )
    val   = result[posture]
    label = posture_label(val)
    return {"posture_value": round(val, 2), "posture_label": label}


# ═══════════════════════════════════════════════════════════
# 4. CASOS DE PRUEBA
# ═══════════════════════════════════════════════════════════

SCENARIOS = [
    {
        "name"  : "NPC fresco en centro, oponente encima",
        "dist"  : 50,    # Close_Combat
        "dmg"   : 20,    # Healthy
        "edge"  : 10,    # Center
        "expect": "Aggressive_Melee",
    },
    {
        "name"  : "NPC dañado, borde peligroso, oponente cerca",
        "dist"  : 60,    # Close_Combat / límite
        "dmg"   : 140,   # Critical
        "edge"  : 90,    # Danger_Zone
        "expect": "Hard_Defense",
    },
    {
        "name"  : "NPC lesionado a distancia media",
        "dist"  : 250,   # Mid_Range pico
        "dmg"   : 110,   # Injured pico
        "edge"  : 30,    # Near_Edge inicio
        "expect": "Projectile_Spam",
    },
    {
        "name"  : "NPC crítico, lejos del oponente",
        "dist"  : 420,   # Far_Away
        "dmg"   : 180,   # Critical
        "edge"  : 20,    # Center
        "expect": "Tactical_Evasion",
    },
    {
        "name"  : "NPC sano, borde peligroso, rango medio",
        "dist"  : 200,   # Mid_Range
        "dmg"   : 30,    # Healthy
        "edge"  : 88,    # Danger_Zone
        "expect": "Tactical_Evasion / Hard_Defense",
    },
]

def run_scenarios():
    W = 58
    print("╔" + "═"*W + "╗")
    print("║{:^{w}}║".format("FUZZYSMASH — Motor de Decisión NPC", w=W))
    print("╚" + "═"*W + "╝")

    for i, sc in enumerate(SCENARIOS, 1):
        print(f"\n{'─'*W}")
        print(f"  Escenario {i}: {sc['name']}")
        print(f"  Dist={sc['dist']}u  |  Daño={sc['dmg']}%  |  Borde={sc['edge']}u")
        print(f"{'─'*W}")

        out = decide(sc["dist"], sc["dmg"], sc["edge"], verbose=True)

        print(f"\n  ► Combat_Posture = {out['posture_value']:6.2f}  →  {out['posture_label']}")
        print(f"  ✓ Esperado       : {sc['expect']}")

    print(f"\n{'═'*W}\n")


if __name__ == "__main__":
    run_scenarios()
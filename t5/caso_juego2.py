# caso_juego2.py — FuzzyPokémon: motor de decisión difusa para NPC Pokémon
#
# Entradas  (4): Vida_Enemigo, Daño_Recibido, Vida_Propia, Pociones_Disponibles
# Salida    (1): Accion [0-100]
#                  0-40  Atacar (prioridad ofensiva)
#                 30-70  Estrategico (balance)
#                 60-100 Curarse (prioridad defensiva)

from mamdani import LinguisticVar, Mamdani, trapezoid, triangle


# ═══════════════════════════════════════════════════════════
# 1. VARIABLES LINGÜÍSTICAS
# ═══════════════════════════════════════════════════════════

vida_enemigo = (
    LinguisticVar("Vida_Enemigo", [0, 100], "HP")
    .add_set("Critico",  trapezoid(  0,  0, 20, 40))
    .add_set("Bajo",     triangle( 20, 40, 60))
    .add_set("Medio",    triangle( 40, 60, 80))
    .add_set("Alto",     trapezoid(60, 80, 100, 100))
)

daño_recibido = (
    LinguisticVar("Daño_Recibido", [0, 100], "damage/turn")
    .add_set("Bajo",     trapezoid(  0,  0, 20, 40))
    .add_set("Moderado", triangle( 25, 50, 75))
    .add_set("Alto",     trapezoid(60, 80, 100, 100))
)

vida_propia = (
    LinguisticVar("Vida_Propia", [0, 100], "HP")
    .add_set("Critico",  trapezoid(  0,  0, 20, 40))
    .add_set("Bajo",     triangle( 20, 40, 60))
    .add_set("Medio",    triangle( 40, 60, 80))
    .add_set("Alto",     trapezoid(60, 80, 100, 100))
)

pociones_disponibles = (
    LinguisticVar("Pociones_Disponibles", [0, 10], "count")
    .add_set("Ninguna",  trapezoid(  0,  0,  1,  2))
    .add_set("Pocas",    triangle(  1,  3,  5))
    .add_set("Varias",   trapezoid(  3,  5,  8, 10))
)

accion = (
    LinguisticVar("Accion", [0, 100])
    .add_set("Atacar",      trapezoid( 0,  0, 20, 40))
    .add_set("Estrategico", trapezoid(25, 40, 60, 75))
    .add_set("Curarse",     trapezoid(60, 80, 100, 100))
)


# ═══════════════════════════════════════════════════════════
# 2. SISTEMA Y REGLAS
# ═══════════════════════════════════════════════════════════
#
# Lógica Pokémon:
# - Si vida propia es CRÍTICA → preferir curación
# - Si enemigo está CRÍTICO → atacar
# - Si recibimos mucho daño → curarnos o ser estratégico
# - Si tenemos pocas pociones → ser más cuidadoso

VE = vida_enemigo
DR = daño_recibido
VP = vida_propia
PD = pociones_disponibles

npc = Mamdani(outputs=[accion])
R   = npc.add_rule   # alias corto

# ── REGLAS DE CURACIÓN (vida propia crítica) ─────────────
R([(VP, "Critico"), (PD, "Pocas", "NOT")],          "Curarse")      # R1: Si estoy crítico y tengo pociones
R([(VP, "Critico"), (PD, "Varias")],                "Curarse")      # R2: Si estoy crítico y tengo muchas
R([(VP, "Bajo"), (DR, "Alto"), (PD, "Pocas")],      "Curarse")      # R3: Daño alto + bajo HP
R([(VP, "Bajo"), (DR, "Moderado"), (PD, "Varias")], "Curarse")      # R4: Déficit sostenido

# ── REGLAS DE ATAQUE (enemigo en peligro) ────────────────
R([(VE, "Critico")],                                "Atacar")       # R5: Enemigo crítico → matar
R([(VE, "Critico"), (VP, "Alto")],                  "Atacar")       # R6: Enemigo débil + yo fuerte
R([(VE, "Bajo"), (VP, "Medio")],                    "Atacar")       # R7: Presionar ventaja
R([(VP, "Alto"), (DR, "Bajo")],                     "Atacar")       # R8: Yo fuerte + poco daño → ofensa

# ── REGLAS ESTRATÉGICAS (balance defensivo) ──────────────
R([(VP, "Medio"), (DR, "Moderado"), (VE, "Bajo")], "Estrategico")  # R9: Balance
R([(VP, "Medio"), (DR, "Moderado"), (PD, "Pocas")], "Estrategico") # R10: Conservador
R([(VP, "Bajo"), (VE, "Medio"), (PD, "Pocas")],    "Estrategico")  # R11: Defensa sin cura
R([(VE, "Medio"), (DR, "Alto"), (VP, "Medio")],    "Estrategico")  # R12: Batalla equilibrada


# ═══════════════════════════════════════════════════════════
# 3. FUNCIÓN DE DECISIÓN (interfaz para el motor del juego)
# ═══════════════════════════════════════════════════════════

ACTION_LABELS = {
    (0,  40): "Atacar",
    (25, 75): "Estrategico",
    (60,100): "Curarse",
}

def action_label(value):
    """Etiqueta dominante según el valor crisp de Accion."""
    best, best_score = "Estrategico", -1
    for (lo, hi), label in ACTION_LABELS.items():
        if lo <= value <= hi:
            mid = (lo + hi) / 2
            score = 1 - abs(value - mid) / (hi - lo)
            if score > best_score:
                best, best_score = label, score
    return best

def decide(vida_enem, daño_rec, vida_prop, pociones, verbose=False):
    """
    Recibe cuatro valores crisp y retorna:
        { "accion_value": float, "accion_label": str }
    """
    result = npc.compute(
        inputs={
            VE: vida_enem,
            DR: daño_rec,
            VP: vida_prop,
            PD: pociones
        },
        verbose=verbose
    )
    val   = result[accion]
    label = action_label(val)
    return {"accion_value": round(val, 2), "accion_label": label}


# ═══════════════════════════════════════════════════════════
# 4. CASOS DE PRUEBA
# ═══════════════════════════════════════════════════════════

SCENARIOS = [
    {
        "name"  : "NPC crítico, sin pociones → CURACIÓN URGENTE",
        "vida_enem"  : 50,
        "daño_rec"   : 20,
        "vida_prop"  : 15,
        "pociones"   : 0,
        "expect": "Estrategico / Curarse",
    },
    {
        "name"  : "Enemigo crítico, NPC fuerte → ATAQUE",
        "vida_enem"  : 10,
        "daño_rec"   : 5,
        "vida_prop"  : 80,
        "pociones"   : 2,
        "expect": "Atacar",
    },
    {
        "name"  : "Daño moderado constante, pociones disponibles",
        "vida_enem"  : 60,
        "daño_rec"   : 15,
        "vida_prop"  : 45,
        "pociones"   : 3,
        "expect": "Estrategico / Curarse",
    },
    {
        "name"  : "Balance completo → ESTRATÉGICO",
        "vida_enem"  : 50,
        "daño_rec"   : 12,
        "vida_prop"  : 55,
        "pociones"   : 1,
        "expect": "Estrategico",
    },
    {
        "name"  : "NPC saludable, bajo daño, enemigo débil → ATAQUE",
        "vida_enem"  : 30,
        "daño_rec"   : 3,
        "vida_prop"  : 95,
        "pociones"   : 1,
        "expect": "Atacar",
    },
]

def run_scenarios():
    W = 60
    print("╔" + "═"*W + "╗")
    print("║{:^{w}}║".format("FUZZYPOKÉMON — Motor de Decisión NPC", w=W))
    print("╚" + "═"*W + "╝")

    for i, sc in enumerate(SCENARIOS, 1):
        print(f"\n{'─'*W}")
        print(f"  Escenario {i}: {sc['name']}")
        print(f"  Vida Enemy={sc['vida_enem']:3d}% | Daño/turn={sc['daño_rec']:2d} | Vida Propia={sc['vida_prop']:3d}% | Pociones={sc['pociones']}")
        print(f"{'─'*W}")

        out = decide(sc["vida_enem"], sc["daño_rec"], sc["vida_prop"], sc["pociones"], verbose=True)

        print(f"\n  ► Accion = {out['accion_value']:6.2f}  →  {out['accion_label']}")
        print(f"  ✓ Esperado       : {sc['expect']}")

    print(f"\n{'═'*W}\n")


if __name__ == "__main__":
    run_scenarios()
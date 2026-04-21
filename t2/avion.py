# avion.py — Caso turbulencias en avión con la librería Mamdani

from mamdani import LinguisticVar, Mamdani, trap_left, triangle, trap_right


# ─────────────────────────────────────────────
# 1. VARIABLES LINGÜÍSTICAS
# ─────────────────────────────────────────────

velocidad = (
    LinguisticVar("Velocidad", [0, 1000], unit="km/h")
    .add_set("low",  trap_left(450, 500))
    .add_set("ok",   triangle(450, 550, 700))
    .add_set("high", trap_right(550, 850))
)

angulo = (
    LinguisticVar("Ángulo", [-10, 10], unit="grados")
    .add_set("down",  trap_left(-5, 0))
    .add_set("level", triangle(-5, 0, 5))
    .add_set("up",    trap_right(0, 5))
)

posicion = (
    LinguisticVar("Posición", [0, 10], unit="cm")
    .add_set("low",  trap_left(0, 4))
    .add_set("lm",   triangle(2, 4, 6))
    .add_set("m",    triangle(4, 6, 8))
    .add_set("hm",   triangle(6, 8, 10))
    .add_set("high", trap_right(8, 10))
)


# ─────────────────────────────────────────────
# 2. SISTEMA Y REGLAS
#    Las reglas apuntan a variables de salida
#    como objetos, no como strings
# ─────────────────────────────────────────────

sistema = Mamdani(outputs=[posicion])

#          Entradas (n vars)                Salidas (m vars)
sistema.add_rule({velocidad:"low",  angulo:"up"},    {posicion:"hm"})
sistema.add_rule({velocidad:"low",  angulo:"level"}, {posicion:"hm"})
sistema.add_rule({velocidad:"low",  angulo:"down"},  {posicion:"low"})
sistema.add_rule({velocidad:"ok",   angulo:"up"},    {posicion:"hm"})
sistema.add_rule({velocidad:"ok",   angulo:"level"}, {posicion:"m"})
sistema.add_rule({velocidad:"ok",   angulo:"down"},  {posicion:"lm"})
sistema.add_rule({velocidad:"high", angulo:"up"},    {posicion:"high"})
sistema.add_rule({velocidad:"high", angulo:"level"}, {posicion:"hm"})
sistema.add_rule({velocidad:"high", angulo:"down"},  {posicion:"hm"})


# ─────────────────────────────────────────────
# 3. EJECUTAR
# ─────────────────────────────────────────────

print("=" * 45)
print("  SISTEMA MAMDANI — TURBULENCIAS AVIÓN")
print("=" * 45)

Ve_val, An_val = 650, -2.5
print(f"  Velocidad : {Ve_val} km/h")
print(f"  Ángulo    : {An_val} grados")
print("-" * 45)

results = sistema.compute(
    inputs={velocidad: Ve_val, angulo: An_val},
    verbose=True
)

print("\n" + "=" * 45)
print("  RESULTADO FINAL")
for var, val in results.items():
    print(f"  {var.name} = {round(val, 4)} {var.unit}")
print("=" * 45)
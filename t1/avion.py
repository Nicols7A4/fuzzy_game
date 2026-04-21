# avion.py — Caso turbulencias en avión usando la librería Mamdani

from mamdani import LinguisticVar, Mamdani, trap_inzquierdo, triangulo, trap_derecho


# ─────────────────────────────────────────────
# 1. DEFINIR VARIABLES LINGÜÍSTICAS
# ─────────────────────────────────────────────

velocidad = (
    LinguisticVar("Velocidad", [0, 1000], unit="km/h")
    .add_set("low",  trap_inzquierdo(450, 500))
    .add_set("ok",   triangulo(450, 550, 700))
    .add_set("high", trap_derecho(550, 850))
)

angulo = (
    LinguisticVar("Ángulo", [-10, 10], unit="grados")
    .add_set("down",  trap_inzquierdo(-5, 0))
    .add_set("level", triangulo(-5, 0, 5))
    .add_set("up",    trap_derecho(0, 5))
)

posicion = (
    LinguisticVar("Posición", [0, 10], unit="cm")
    .add_set("low",  trap_inzquierdo(0, 4))
    .add_set("lm",   triangulo(2, 4, 6))
    .add_set("m",    triangulo(4, 6, 8))
    .add_set("hm",   triangulo(6, 8, 10))
    .add_set("high", trap_derecho(8, 10))
)


# ─────────────────────────────────────────────
# 2. CONSTRUIR SISTEMA Y AGREGAR REGLAS
# ─────────────────────────────────────────────

sistema = Mamdani(output_var=posicion, resolution=1000)

#          Velocidad   Ángulo    →  Posición
sistema.add_rule({velocidad: "low",  angulo: "up"},    "hm")
sistema.add_rule({velocidad: "low",  angulo: "level"}, "hm")
sistema.add_rule({velocidad: "low",  angulo: "down"},  "low")
sistema.add_rule({velocidad: "ok",   angulo: "up"},    "hm")
sistema.add_rule({velocidad: "ok",   angulo: "level"}, "m")
sistema.add_rule({velocidad: "ok",   angulo: "down"},  "lm")
sistema.add_rule({velocidad: "high", angulo: "up"},    "high")
sistema.add_rule({velocidad: "high", angulo: "level"}, "hm")
sistema.add_rule({velocidad: "high", angulo: "down"},  "hm")


# ─────────────────────────────────────────────
# 3. EJECUTAR CON VALORES DE ENTRADA
# ─────────────────────────────────────────────

Ve_val = 515   # km/h  → "ok"
An_val = -2.5  # grados → entre "level" y "down"

print("=" * 45)
print("  SISTEMA MAMDANI — TURBULENCIAS AVIÓN")
print("=" * 45)
print(f"  Velocidad : {Ve_val} km/h")
print(f"  Ángulo    : {An_val} grados")
print("-" * 45)

# Fuzzificación
mu_vel = velocidad.fuzzify(Ve_val)
mu_ang = angulo.fuzzify(An_val)

print("\n[1] FUZZIFICACIÓN")
print(f"  Velocidad → {mu_vel}")
print(f"  Ángulo    → {mu_ang}")

# Razonamiento + Defusificación
memberships = {velocidad: mu_vel, angulo: mu_ang}
agregado = sistema.infer(memberships)

print("\n[2] RAZONAMIENTO (alfa por conjunto de salida)")
for conj, alpha in agregado.items():
    print(f"  μ_{conj}(Ps) = {round(alpha, 4)}")

salida = sistema.defuzzify(agregado)

print("\n[3] DEFUSIFICACIÓN (centroide)")
print(f"  Posición = {round(salida, 4)} cm")
print("=" * 45)
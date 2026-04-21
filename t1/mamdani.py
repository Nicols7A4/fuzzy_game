# mamdani.py — Librería básica de lógica difusa Mamdani


# ─────────────────────────────────────────────
# FUNCIONES DE MEMBRESÍA
# ─────────────────────────────────────────────

def triangulo(a, b, c):
    def f(x):
        if x <= a or x >= c: return 0.0
        if x < b:  return (x - a) / (b - a)
        if x == b: return 1.0
        return (c - x) / (c - b)
    return f

def trap_inzquierdo(a, b):
    def f(x):
        if x <= a:   return 1.0
        if x < b:    return (b - x) / (b - a)
        return 0.0
    return f

def trap_derecho(a, b):
    def f(x):
        if x >= b:  return 1.0
        if x > a:   return (x - a) / (b - a)
        return 0.0
    return f

def trap_normal(a, b, c, d):
    def f(x):
        if x <= a or x >= d: return 0.0
        if x < b:   return (b - x) / (b - a)
        if x > c:   return (x - c) / (d - c)
        if x >= b and x <= c: return 1.0
        return (c - x) / (c - b)
    return f

# ─────────────────────────────────────────────
# VARIABLE LINGÜÍSTICA
# ─────────────────────────────────────────────

class LinguisticVar:
    def __init__(self, name, universe, unit=""):
        self.name = name
        self.universe = universe
        self.unit = unit
        self.sets = {} 

    def add_set(self, name, fn):
        self.sets[name] = fn
        return self

    def fuzzify(self, x):
        """Devuelve dict {conjunto: grado} para el valor x."""
        return {name: fn(x) for name, fn in self.sets.items()}

    def __repr__(self):
        return f"LinguisticVar({self.name}, sets={list(self.sets)})"


# ─────────────────────────────────────────────
# SISTEMA MAMDANI
# ─────────────────────────────────────────────

class Mamdani:
    def __init__(self, output_var: LinguisticVar, resolution=1000):
        self.output = output_var
        self.rules = []
        self.resolution = resolution

    def add_rule(self, antecedents: dict, consequent: str, op="AND"):
        """
        antecedents: {"VarName": "conjunto", ...}
        consequent:  nombre del conjunto de salida
        op:          "AND" (min) | "OR" (max)
        """
        self.rules.append({"ant": antecedents, "cons": consequent, "op": op})

    def _firing_strength(self, rule, memberships: dict):
        values = [memberships[var][conj] for var, conj in rule["ant"].items()]
        return min(values) if rule["op"] == "AND" else max(values)

    def infer(self, memberships: dict):
        """
        memberships: {"VarName": {conjunto: grado, ...}, ...}
        Devuelve dict {conjunto_salida: alpha_recortado}
        """
        aggregated = {name: 0.0 for name in self.output.sets}
        for rule in self.rules:
            alpha = self._firing_strength(rule, memberships)
            cons = rule["cons"]
            aggregated[cons] = max(aggregated[cons], alpha)  # unión por máximo
        return aggregated

    def defuzzify(self, aggregated: dict):
        """Centroide sobre la unión de conjuntos recortados."""
        lo, hi = self.output.universe
        step = (hi - lo) / self.resolution

        num = den = 0.0
        x = lo
        while x <= hi:
            # grado agregado: máximo de todos los conjuntos recortados en x
            mu = max(
                min(alpha, self.output.sets[name](x))
                for name, alpha in aggregated.items()
            )
            num += x * mu
            den += mu
            x += step

        return num / den if den != 0 else (lo + hi) / 2

    def compute(self, inputs: dict):
        """
        inputs: {"VarName": valor_crisp, ...}
        Requiere que cada LinguisticVar haya sido registrada aquí.
        Devuelve el valor crisp de salida.
        """
        # fuzzificar cada variable de entrada
        memberships = {}
        for var, value in inputs.items():
            memberships[var] = var.fuzzify(value)

        aggregated = self.infer(memberships)
        return self.defuzzify(aggregated), aggregated
# mamdani.py — Librería básica de lógica difusa Mamdani
#              Soporta n entradas y m salidas


# ─────────────────────────────────────────────
# FUNCIONES DE MEMBRESÍA
# ─────────────────────────────────────────────

def trap_left(a, b):
    """Trapecio izquierdo: 1 si x <= a, decrece hasta b."""
    def f(x):
        if x <= a: return 1.0
        if x < b:  return (b - x) / (b - a)
        return 0.0
    return f

def triangle(a, b, c):
    """Triángulo: sube de a a b, baja de b a c."""
    def f(x):
        if x <= a or x >= c: return 0.0
        if x < b:  return (x - a) / (b - a)
        if x == b: return 1.0
        return (c - x) / (c - b)
    return f

def trap_right(a, b):
    """Trapecio derecho: crece desde a, 1 si x >= b."""
    def f(x):
        if x >= b: return 1.0
        if x > a:  return (x - a) / (b - a)
        return 0.0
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
        """Devuelve {conjunto: grado} para el valor crisp x."""
        return {name: fn(x) for name, fn in self.sets.items()}

    def __repr__(self):
        return f"LinguisticVar({self.name}, sets={list(self.sets)})"


# ─────────────────────────────────────────────
# SISTEMA MAMDANI  (n entradas, m salidas)
# ─────────────────────────────────────────────

class Mamdani:
    """
    Sistema Mamdani genérico.

    Cada regla tiene la forma:
        antecedents : { LinguisticVar: "conjunto", ... }   <- n entradas
        consequents : { LinguisticVar: "conjunto", ... }   <- m salidas
        op          : "AND" | "OR"

    Uso:
        sys = Mamdani([out1, out2])
        sys.add_rule({v1: "low", v2: "high"}, {out1: "medium", out2: "small"})
        result = sys.compute({v1: 3.5, v2: 7.0})
        # result -> {out1: valor_crisp, out2: valor_crisp}
    """

    def __init__(self, outputs, resolution=1000):
        self.outputs = outputs if isinstance(outputs, list) else [outputs]
        self.resolution = resolution
        self.rules = []

    def add_rule(self, antecedents: dict, consequents, op="AND"):
        """
        antecedents : {LinguisticVar: "conjunto", ...}
        consequents : {LinguisticVar: "conjunto", ...}
                      Si solo hay una salida, puede pasarse como str.
        """
        if isinstance(consequents, str):
            consequents = {self.outputs[0]: consequents}
        self.rules.append({"ant": antecedents, "cons": consequents, "op": op})

    def _firing_strength(self, rule, memberships):
        values = [memberships[var][conj] for var, conj in rule["ant"].items()]
        return min(values) if rule["op"] == "AND" else max(values)

    def _infer_output(self, output_var, memberships):
        """Agrega (por máximo) los alfas de todas las reglas para una salida."""
        aggregated = {name: 0.0 for name in output_var.sets}
        for rule in self.rules:
            if output_var not in rule["cons"]:
                continue
            alpha = self._firing_strength(rule, memberships)
            conj  = rule["cons"][output_var]
            aggregated[conj] = max(aggregated[conj], alpha)
        return aggregated

    def _defuzzify(self, output_var, aggregated):
        """Centroide sobre la unión de conjuntos recortados."""
        lo, hi = output_var.universe
        step = (hi - lo) / self.resolution
        num = den = 0.0
        x = lo
        while x <= hi:
            mu = max(
                min(alpha, output_var.sets[name](x))
                for name, alpha in aggregated.items()
            )
            num += x * mu
            den += mu
            x += step
        return num / den if den != 0 else (lo + hi) / 2

    def compute(self, inputs: dict, verbose=False):
        """
        inputs  : {LinguisticVar: valor_crisp, ...}
        verbose : imprime fuzzificación y razonamiento
        Retorna : {LinguisticVar: valor_crisp_defusificado}
        """
        # 1. Fuzzificar entradas
        memberships = {var: var.fuzzify(val) for var, val in inputs.items()}

        if verbose:
            print("[1] FUZZIFICACIÓN")
            for var, mu in memberships.items():
                print(f"  {var.name} → { {k: round(v,4) for k,v in mu.items()} }")

        # 2. Razonar y defusificar cada salida
        results = {}
        for out_var in self.outputs:
            aggregated = self._infer_output(out_var, memberships)

            if verbose:
                print(f"\n[2] RAZONAMIENTO → {out_var.name}")
                for conj, alpha in aggregated.items():
                    print(f"  μ_{conj} = {round(alpha, 4)}")

            crisp = self._defuzzify(out_var, aggregated)
            results[out_var] = crisp

            if verbose:
                print(f"[3] DEFUSIFICACIÓN → {out_var.name} = {round(crisp, 4)} {out_var.unit}")

        return results
# demo.py — Demostración automática de FuzzyPokémon
#
# Simula un combate automático entre Pikachu e IA para mostrar cómo funciona
# el sistema sin requerir entrada del usuario.

import random
from caso_juego2 import decide

class PokemonState:
    def __init__(self, name, hp=100, max_hp=100):
        self.name = name
        self.hp = hp
        self.max_hp = max_hp
        self.pociones = 3
        self.last_damage_received = 0
    
    def is_alive(self):
        return self.hp > 0
    
    def take_damage(self, dmg):
        self.last_damage_received = dmg
        self.hp = max(0, self.hp - dmg)
    
    def heal(self, amount=30):
        self.hp = min(self.max_hp, self.hp + amount)
        self.pociones -= 1
    
    def has_potions(self):
        return self.pociones > 0

ATTACK_TYPES = {
    "Ataque_Normal": {
        "damage": (18, 25),
        "accuracy": 1.0,
        "description": "Ataque Normal"
    },
    "Ataque_Especial": {
        "damage": (25, 35),
        "accuracy": 0.85,
        "description": "Ataque Especial (puede fallar)"
    },
}

def execute_attack(attacker, defender):
    """Selecciona ataque aleatorio y aplica daño."""
    attack_name = random.choice(list(ATTACK_TYPES.keys()))
    attack = ATTACK_TYPES[attack_name]
    
    if random.random() > attack["accuracy"]:
        print(f"  ✗ {attacker.name} intentó {attack['description']}... ¡FALLÓ!")
        return False, 0
    
    damage = random.randint(*attack["damage"])
    defender.take_damage(damage)
    print(f"  ✓ {attacker.name} usa {attack['description']} → {damage} de daño")
    return True, damage

def execute_heal(pokemon):
    """Cura el Pokémon."""
    if not pokemon.has_potions():
        print(f"  ✗ {pokemon.name} sin pociones disponibles!")
        return False
    
    heal_amount = 30
    pokemon.heal(heal_amount)
    print(f"  ✓ {pokemon.name} se cura +{heal_amount} HP (Pociones: {pokemon.pociones})")
    return True

def print_status(player, npc):
    """Muestra estado actual de ambos Pokémon."""
    bar_len = 15
    
    p_filled = int((player.hp / player.max_hp) * bar_len)
    p_bar = "█" * p_filled + "░" * (bar_len - p_filled)
    
    n_filled = int((npc.hp / npc.max_hp) * bar_len)
    n_bar = "█" * n_filled + "░" * (bar_len - n_filled)
    
    print(f"\n{player.name:12s} [{p_bar}] {player.hp:3d}/{player.max_hp:3d} HP")
    print(f"{npc.name:12s} [{n_bar}] {npc.hp:3d}/{npc.max_hp:3d} HP")

def demo():
    """Simula un combate automático."""
    W = 60
    print("╔" + "═"*W + "╗")
    print("║{:^{w}}║".format("FUZZYPOKÉMON — Demo Automática", w=W))
    print("║{:^{w}}║".format("Combate: Pikachu (Jugador) vs Charizard (IA Difusa)", w=W))
    print("╚" + "═"*W + "╝")
    
    player = PokemonState("Pikachu", hp=100, max_hp=100)
    npc = PokemonState("Charizard", hp=100, max_hp=100)
    turn = 0
    
    print_status(player, npc)
    
    while player.is_alive() and npc.is_alive():
        turn += 1
        print(f"\n{'─'*W}")
        print(f"TURNO {turn}")
        print(f"{'─'*W}")
        
        # Turno Jugador (jugador ataca con probabilidad)
        if random.random() < 0.6:  # 60% atacar, 40% curarse
            print(f"\n[TURNO PIKACHU] Atacar")
            execute_attack(player, npc)
        else:
            if player.has_potions():
                print(f"\n[TURNO PIKACHU] Curarse")
                execute_heal(player)
            else:
                print(f"\n[TURNO PIKACHU] Atacar (sin pociones)")
                execute_attack(player, npc)
        
        if not npc.is_alive():
            break
        
        # Turno NPC (usa lógica difusa)
        decision = decide(
            vida_enem=player.hp,
            daño_rec=player.last_damage_received,
            vida_prop=npc.hp,
            pociones=npc.pociones,
            verbose=False
        )
        
        accion_label = decision["accion_label"]
        accion_value = decision["accion_value"]
        
        if accion_label == "Atacar":
            action = "atacar"
        elif accion_label == "Estrategico":
            action = "curarse" if (npc.has_potions() and random.random() > 0.5) else "atacar"
        else:
            action = "curarse" if npc.has_potions() else "atacar"
        
        print(f"\n[TURNO CHARIZARD] IA decide: {accion_label} (valor={accion_value:.1f})")
        
        if action == "atacar":
            print("  Charizard ataca!")
            execute_attack(npc, player)
        else:
            print("  Charizard se cura!")
            if not execute_heal(npc):
                print("  → Charizard ataca en su lugar!")
                execute_attack(npc, player)
        
        print_status(player, npc)
        
        if turn >= 20:  # Límite de turnos para demo
            print(f"\n{'─'*W}")
            print("⏱ Demo limitada a 20 turnos")
            break
    
    print(f"\n{'═'*W}")
    
    if not player.is_alive():
        print("¡CHARIZARD GANA! Pikachu ha sido derrotado.")
    elif not npc.is_alive():
        print("¡PIKACHU GANA! Charizard ha sido derrotado.")
    else:
        print("¡EMPATE! Combate interrumpido.")
    
    print(f"\nTurnos totales: {turn}")
    print(f"Estado final:")
    print(f"  Pikachu:  {player.hp:3d}/{player.max_hp} HP | Pociones: {player.pociones}")
    print(f"  Charizard: {npc.hp:3d}/{npc.max_hp} HP | Pociones: {npc.pociones}")
    print()

if __name__ == "__main__":
    random.seed(42)  # Para reproducibilidad
    demo()

# game.py — FuzzyPokémon: Juego interactivo 1v1 basado en lógica difusa
#
# Mecánica:
#   - Dos Pokémon, uno controlado por el jugador, otro por IA con lógica difusa
#   - Turnos alternados
#   - El jugador ataca/se cura con teclas (a/c)
#   - El NPC decide automáticamente según su lógica difusa
#   - Fin del juego cuando alguien alcanza 0 HP

import os
import sys
import random
from caso_juego2 import decide

# ═══════════════════════════════════════════════════════════
# CONFIGURACIÓN DEL JUEGO
# ═══════════════════════════════════════════════════════════

class PokemonState:
    def __init__(self, name, hp=100, max_hp=100):
        self.name = name
        self.hp = hp
        self.max_hp = max_hp
        self.pociones = 3
        self.last_damage_received = 0
        self.posicion_defensiva = 0  # 0-100% cobertura defensiva
    
    def is_alive(self):
        return self.hp > 0
    
    def take_damage(self, dmg):
        self.last_damage_received = dmg
        # La cobertura defensiva reduce el daño
        dmg_reducido = int(dmg * (1 - self.posicion_defensiva / 100))
        self.hp = max(0, self.hp - dmg_reducido)
        # Atacar reduce la posición defensiva
        self.posicion_defensiva = max(0, self.posicion_defensiva - 20)
    
    def heal(self, amount=30):
        self.hp = min(self.max_hp, self.hp + amount)
        self.pociones -= 1
        # Curarse aumenta la posición defensiva
        self.posicion_defensiva = min(100, self.posicion_defensiva + 40)
    
    def has_potions(self):
        return self.pociones > 0
    
    def __repr__(self):
        hp_bar_len = 16
        def_bar_len = 16
        
        hp_filled = int((self.hp / self.max_hp) * hp_bar_len)
        hp_bar = "█" * hp_filled + "░" * (hp_bar_len - hp_filled)
        
        def_filled = int((self.posicion_defensiva / 100) * def_bar_len)
        def_bar = "▓" * def_filled + "░" * (def_bar_len - def_filled)
        
        return (f"{self.name:12s} HP: [{hp_bar}] {self.hp:3d}/{self.max_hp}  "
                f"DEF: [{def_bar}] {int(self.posicion_defensiva):3d}%")


# ═══════════════════════════════════════════════════════════
# LÓGICA DE ATAQUE
# ═══════════════════════════════════════════════════════════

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
    "Ataque_Riesgoso": {
        "damage": (35, 50),
        "accuracy": 0.6,
        "description": "Ataque Riesgoso (muy incierto)"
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


# ═══════════════════════════════════════════════════════════
# INTERFAZ DE USUARIO
# ═══════════════════════════════════════════════════════════

def clear_screen():
    """Limpia la pantalla según el SO."""
    os.system('cls' if os.name == 'nt' else 'clear')

def print_header(turn_number):
    """Imprime encabezado de turno."""
    W = 60
    print("╔" + "═"*W + "╗")
    print("║{:^{w}}║".format(f"FUZZYPOKÉMON — Turno {turn_number}", w=W))
    print("╚" + "═"*W + "╝")

def print_status(player, npc):
    """Muestra estado actual de ambos Pokémon."""
    print(f"\n{player}")
    print(f"{npc}")
    print()

def print_menu():
    """Muestra opciones del jugador."""
    print("Elige tu acción:")
    print("  [A] Atacar")
    print("  [C] Curarse")
    print("  [Q] Salir")
    print()

def get_player_action():
    """Obtiene acción del jugador."""
    while True:
        choice = input("Tu acción (a/c/q): ").strip().upper()
        if choice in ['A', 'C', 'Q']:
            return choice
        print("  ✗ Opción no válida. Intenta de nuevo.")

def print_turn_summary(player, npc, turn_type):
    """Muestra resumen del turno."""
    print(f"\n{'─'*60}")
    if turn_type == "player":
        print(f"[TURNO DEL JUGADOR]")
    else:
        print(f"[TURNO DEL NPC]")
        print(f"  Decisión IA: {npc.last_decision}")
    print(f"{'─'*60}\n")


# ═══════════════════════════════════════════════════════════
# MÁQUINA DE ESTADO DEL JUEGO
# ═══════════════════════════════════════════════════════════

class PokemonBattle:
    def __init__(self):
        self.player = PokemonState("Pikachu", hp=100, max_hp=100)
        self.npc = PokemonState("Charizard", hp=100, max_hp=100)
        self.turn = 0
        self.log = []
    
    def npc_decide(self):
        """IA del NPC toma decisión usando lógica difusa."""
        decision = decide(
            vida_enem=self.player.hp,
            daño_rec=self.player.last_damage_received,
            vida_prop=self.npc.hp,
            pociones=self.npc.pociones,
            verbose=False
        )
        
        accion_label = decision["accion_label"]
        accion_value = decision["accion_value"]
        
        # Mapeo de decisión difusa a acción concreta
        if accion_label == "Atacar":
            action = "atacar"
        elif accion_label == "Estrategico":
            # 50/50 entre atacar y curarse si tiene pociones
            if self.npc.has_potions() and random.random() > 0.5:
                action = "curarse"
            else:
                action = "atacar"
        else:  # "Curarse"
            if self.npc.has_potions():
                action = "curarse"
            else:
                action = "atacar"
        
        self.npc.last_decision = f"{accion_label} (valor={accion_value:.1f}) → {action.upper()}"
        return action
    
    def player_turn(self):
        """Turno del jugador."""
        self.turn += 1
        clear_screen()
        print_header(self.turn)
        print_status(self.player, self.npc)
        print_menu()
        
        action = get_player_action()
        
        print(f"\n{'─'*60}")
        
        if action == 'Q':
            return "quit"
        elif action == 'A':
            print("[TURNO DEL JUGADOR] Atacar")
            execute_attack(self.player, self.npc)
        elif action == 'C':
            print("[TURNO DEL JUGADOR] Curarse")
            if not self.player.has_potions():
                print(f"  ✗ {self.player.name} sin pociones disponibles!")
            else:
                execute_heal(self.player)
        
        print(f"{'─'*60}\n")
        input("Presiona ENTER para continuar...")
        
        return "continue"
    
    def npc_turn(self):
        """Turno del NPC."""
        action = self.npc_decide()
        
        clear_screen()
        print_header(self.turn)
        print_status(self.player, self.npc)
        print_turn_summary(self.player, self.npc, "npc")
        
        if action == "atacar":
            print("Charizard ataca!")
            execute_attack(self.npc, self.player)
        elif action == "curarse":
            print("Charizard se cura!")
            if not self.npc.has_potions():
                print(f"  ✗ {self.npc.name} sin pociones!")
                print("  → Charizard ataca en su lugar!")
                execute_attack(self.npc, self.player)
            else:
                execute_heal(self.npc)
        
        print(f"\n{'─'*60}\n")
        input("Presiona ENTER para continuar...")
    
    def check_end_game(self):
        """Revisa si el juego terminó."""
        if not self.player.is_alive():
            return "npc_win"
        elif not self.npc.is_alive():
            return "player_win"
        return None
    
    def print_game_over(self, result):
        """Muestra pantalla de fin de juego."""
        clear_screen()
        W = 60
        print("╔" + "═"*W + "╗")
        
        if result == "player_win":
            print("║{:^{w}}║".format("¡VICTORIA! Ganaste el combate!", w=W))
            print("║{:^{w}}║".format(f"{self.npc.name} ha sido derrotado", w=W))
        else:
            print("║{:^{w}}║".format("¡DERROTA! Perdiste el combate", w=W))
            print("║{:^{w}}║".format(f"{self.player.name} ha sido derrotado", w=W))
        
        print("╚" + "═"*W + "╝")
        print()
        print(f"Turnos totales: {self.turn}")
        print(f"\nEstado final:")
        print(f"  {self.player}")
        print(f"  {self.npc}")
        print()
    
    def run(self):
        """Loop principal del juego."""
        clear_screen()
        print("╔" + "═"*60 + "╗")
        print("║{:^60}║".format("FUZZYPOKÉMON — Juego Interactivo"))
        print("║{:^60}║".format("Lógica Difusa Mamdani vs Jugador"))
        print("╚" + "═"*60 + "╝\n")
        print("Controla a Pikachu contra un Charizard equipado con IA difusa.")
        print("¡Vence al NPC usando estrategia y gestión de recursos!\n")
        input("Presiona ENTER para empezar...")
        
        while True:
            # Turno del jugador
            result = self.player_turn()
            if result == "quit":
                print("\n¡Hasta luego!")
                return
            
            # Verificar fin de juego
            end_result = self.check_end_game()
            if end_result:
                self.print_game_over(end_result)
                return
            
            # Turno del NPC
            self.npc_turn()
            
            # Verificar fin de juego
            end_result = self.check_end_game()
            if end_result:
                self.print_game_over(end_result)
                return


# ═══════════════════════════════════════════════════════════
# PUNTO DE ENTRADA
# ═══════════════════════════════════════════════════════════

if __name__ == "__main__":
    battle = PokemonBattle()
    battle.run()

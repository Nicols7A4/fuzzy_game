# FuzzyPokémon — Juego Interactivo con Lógica Difusa Mamdani

## Descripción

**FuzzyPokémon** es un juego de batalla 1v1 entre Pokémon donde el rival (NPC) toma decisiones usando **Lógica Difusa Mamdani**. El sistema integra cuatro variables de entrada para generar decisiones inteligentes y realistas en un combate tipo Pokémon.

## Estructura del Proyecto

```
t5/
├── mamdani.py           # Librería Mamdani (sistema difuso)
├── caso_juego2.py       # Sistema difuso + casos de prueba
├── game.py              # Motor del juego interactivo
└── README.md            # Este archivo
```

## Variables del Sistema Difuso

### Entradas (Visión del NPC)

| Variable | Universo | Conjuntos Difusos |
|----------|----------|-------------------|
| **Vida Enemigo** | 0-100 HP | Crítico, Bajo, Medio, Alto |
| **Daño Recibido** | 0-100 damage/turn | Bajo, Moderado, Alto |
| **Vida Propia** | 0-100 HP | Crítico, Bajo, Medio, Alto |
| **Pociones** | 0-10 unidades | Ninguna, Pocas, Varias |

### Salida

| Variable | Universo | Conjuntos Difusos |
|----------|----------|-------------------|
| **Acción** | 0-100 | Atacar (0-40), Estratégico (25-75), Curarse (60-100) |

## Reglas Difusas (12 reglas)

El sistema implementa reglas estratégicas Pokémon:

- **Curación prioritaria**: Si vida propia es crítica y hay pociones → Curarse
- **Ofensiva**: Si enemigo está crítico → Atacar
- **Defensa**: Si el daño es alto y vida propia es baja → Curarse
- **Equilibrio**: Si ambos están en media vida → Estratégico (balance defensivo)

## Cómo Jugar

### 1. Ejecutar los Casos de Prueba

Primero, verifica que el sistema de lógica difusa funciona correctamente:

```bash
cd d:\dev\fuzzy_mamdani\t5
python caso_juego2.py
```

Verás 5 escenarios de prueba que muestran:
- **Fuzzificación**: Cómo se convierten valores numéricos a grados de membresía
- **Razonamiento**: Qué reglas se activan y con qué fuerza
- **Defusificación**: Conversión del resultado difuso a valor crisp (0-100)

### 2. Ejecutar el Juego Interactivo

```bash
python game.py
```

### 3. Controles del Juego

```
[A] Atacar   → Daño aleatorio (18-25) / (25-35) / (35-50)
[C] Curarse  → Recupera 30 HP por poción
[Q] Salir    → Abandona la batalla
```

## Mecánica del Juego

### Estructura de Turnos

1. **Turno del Jugador**:
   - Ves el estado de ambos Pokémon
   - Eliges atacar, curarte o salir
   - El juego muestra el resultado

2. **Turno del NPC**:
   - El sistema difuso calcula: `decide(vida_enemigo, daño_recibido, vida_propia, pociones)`
   - Decide si atacar, curarse o combinar ambos
   - Muestra la decisión IA con valores difusos

### Estadísticas

- **HP inicial**: 100 (ambos)
- **Pociones iniciales**: 3 (ambos)
- **Curación por poción**: 30 HP
- **Daño por ataque**: 18-25 (Normal), 25-35 (Especial, 85% precisión), 35-50 (Riesgoso, 60% precisión)

### Condición de Victoria

- **Ganas** si destruyes a Charizard (lleva a 0 HP)
- **Pierdes** si tu Pikachu llega a 0 HP
- **Abanona** presionando `Q` en cualquier momento

## Ejemplo de Sesión

```
───────────────────────────────────────────────
  Escenario 1: Enemigo crítico, NPC fuerte → ATAQUE
  Vida Enemy= 10% | Daño/turn= 5 | Vida Propia= 80% | Pociones=2
───────────────────────────────────────────────
[1] FUZZIFICACIÓN
  Vida_Enemigo         → {'Critico': 1.0, 'Bajo': 0.0, ...}
  ...

[2] RAZONAMIENTO → Accion
  Atacar               α=1.000  ████████████████████
  Estrategico          α=0.000  
  Curarse              α=0.000  

[3] DEFUSIFICACIÓN → 15.581 

  ► Accion = 15.58 → Atacar
```

## Características Principales

✅ **Lógica Difusa Mamdani** con 12 reglas complejas  
✅ **4 entradas y 1 salida** en el sistema de decisión  
✅ **Operadores AND/OR** en antecedentes  
✅ **Defusificación por centroide** para obtener valor crisp  
✅ **Interfaz interactiva** con controles por teclas  
✅ **Sistema de ataque con probabilidad** (ataques especiales pueden fallar)  
✅ **Gestión de recursos** (pociones limitadas)  
✅ **Visualización en tiempo real** de decisiones IA  

## Mejoras Futuras (Propuestas)

- [ ] Sistema de tipos de Pokémon (super-efectivo, resistencia)
- [ ] Movimientos especiales con energía limitada
- [ ] Múltiples Pokémon por entrenador
- [ ] Estadísticas de experiencia y nivel
- [ ] Sistema de probabilidades más elaborado
- [ ] Visualización gráfica
- [ ] Multijugador local
- [ ] Más reglas difusas para comportamiento más complejo

## Notas Técnicas

- **Lenguaje**: Python 3.7+
- **Sistema Operativo**: Windows/Linux/macOS
- **Dependencias**: Ninguna (solo librería estándar)
- **Resolución Mamdani**: 1000 puntos para defusificación

## Archivos

- **mamdani.py**: Implementación del sistema Mamdani
  - Funciones de membresía: trapezoid, triangle, trap_left, trap_right
  - Clase `LinguisticVar` para variables difusas
  - Clase `Mamdani` para el motor de razonamiento

- **caso_juego2.py**: Sistema especializado para Pokémon
  - Definición de 4 variables lingüísticas
  - 12 reglas de decisión estratégicas
  - Función `decide()` que calcula la acción del NPC
  - 5 escenarios de prueba

- **game.py**: Motor del juego
  - Clase `PokemonState` para representar Pokémon
  - Clase `PokemonBattle` para controlar el flujo del juego
  - Sistema de turnos alternados
  - Interfaz de usuario por terminal

---

¡Disfruta el juego y experimenta con la lógica difusa! 🎮✨

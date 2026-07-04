# Hyper Clash — Documentación Técnica

> Juego de pelea 2D local desarrollado en Python con Pygame.

---

## Tabla de contenidos

1. [Descripción general](#1-descripción-general)
2. [Estructura del proyecto](#2-estructura-del-proyecto)
3. [Dependencias](#3-dependencias)
4. [Cómo ejecutar](#4-cómo-ejecutar)
5. [Arquitectura del código](#5-arquitectura-del-código)
6. [Datos de personajes](#6-datos-de-personajes)
7. [Clase `Fighter`](#7-clase-fighter)
8. [Clase `HitEffect`](#8-clase-hiteffect)
9. [Funciones auxiliares](#9-funciones-auxiliares)
10. [Funciones de pantalla](#10-funciones-de-pantalla)
11. [Loop principal y estados del juego](#11-loop-principal-y-estados-del-juego)
12. [Mecánica de mundo invertido](#12-mecánica-de-mundo-invertido)
13. [Sistema de controles](#13-sistema-de-controles)
14. [Assets](#14-assets)
15. [Herramienta auxiliar: `detect_sprites.py`](#15-herramienta-auxiliar-detect_spritespy)
16. [Constantes globales](#16-constantes-globales)
17. [Flujo de estados](#17-flujo-de-estados)

---

## 1. Descripción general

**Hyper Clash** es un juego de pelea 2D para uno o dos jugadores en el mismo teclado. Está construido íntegramente en Python usando Pygame para gráficos/audio y OpenCV para reproducir el video de fondo del menú.

### Características principales

- **4 personajes** jugables con estadísticas, sprites y animaciones propias.
- **2 modos de juego**: 1 vs 1 (dos humanos) y 1 vs IA (jugador contra CPU).
- **Mecánica de mundo invertido**: cada 15 segundos la gravedad se invierte, cambiando el suelo al techo y viceversa.
- **Sistema de combate** con ataque normal, ataque fuerte, dash y dash-ataque.
- **Doble salto** disponible para todos los personajes.
- **Efectos visuales de impacto** con partículas y flash animado.
- **Efecto de sombra fantasma** (ghost trail) durante movimientos activos.
- **Menú animado** con video de fondo en bucle y música de ambiente.
- **HUD** con barras de vida, indicador de modo de gravedad y temporizador de inversión.

---

## 2. Estructura del proyecto

```
juego_pelea/
├── main.py                  # Código fuente principal (único archivo de juego)
├── detect_sprites.py        # Utilidad para detectar dimensiones de spritesheets
├── DOCUMENTACION.md         # Este archivo
└── assets/
    ├── fondo.png            # Fondo del escenario de pelea
    ├── chars/
    │   ├── blind/           # Sprites de "The Blind Huntress"
    │   ├── Kobold/          # Sprites de "Kobold"
    │   ├── sam/             # Sprites de "Sam"
    │   └── samurai/         # Sprites de "Samurai"
    ├── IA/                  # Sprites alternativos (referencia, no usados en main.py)
    ├── menu/
    │   ├── music.mp3        # Música de fondo del menú
    │   ├── nubes.mp4        # Video de fondo animado del menú
    │   ├── logo.png         # Logo del juego
    │   ├── play.png         # Botón "Jugar"
    │   ├── exit.png         # Botón "Salir"
    │   ├── music.png        # Icono de música (toggle)
    │   ├── 1vs1.png         # Botón modo 1 vs 1
    │   ├── 1vsIA.png        # Botón modo 1 vs IA
    │   ├── volver.png       # Botón "Volver"
    │   ├── selectmode.png   # Título "Seleccionar modo"
    │   └── select_character.png  # Título "Seleccionar personaje"
    └── player/              # Sprites de referencia adicionales
```

---

## 3. Dependencias

| Librería | Versión mínima recomendada | Uso |
|---|---|---|
| `pygame` | 2.x | Motor gráfico, audio, eventos, fuentes |
| `opencv-python` (`cv2`) | 4.x | Lectura y decodificación del video de fondo |
| `numpy` | 1.x | Generación de sonido hover sintético (opcional) |
| `sys`, `os`, `math`, `random` | stdlib | Utilidades estándar de Python |

> **Nota:** `numpy` es opcional. Si no está instalado, el sonido de hover simplemente se omite sin error fatal.

Instalación rápida:
```bash
pip install pygame opencv-python numpy
```

---

## 4. Cómo ejecutar

```bash
cd juego_pelea
python main.py
```

El juego detecta automáticamente la resolución del monitor y abre la ventana con un margen de 100 px en cada dimensión (`monitor_w - 100` × `monitor_h - 100`).

---

## 5. Arquitectura del código

`main.py` es un único módulo que sigue una estructura secuencial clásica de Pygame:

```
Importaciones
    └─► Datos de personajes (dict `characters`)
    └─► Constantes de controles (dict `CONTROLS`)
    └─► Inicialización de Pygame / ventana / fuentes
    └─► Funciones de carga de assets
    └─► Carga de assets globales (imágenes, video, música)
    └─► Definición de Rects de botones
    └─► Clase Fighter
    └─► Clase HitEffect
    └─► Funciones de HUD (draw_hud, _hp_bar, draw_controls)
    └─► Función run_fight()       ← lógica de combate
    └─► Función run_char_select() ← pantalla de selección
    └─► Loop principal (while True) con máquina de estados
```

### Máquina de estados (`game_state`)

| Estado | Descripción |
|---|---|
| `"menu"` | Pantalla principal con logo, botones Jugar/Salir y toggle de música |
| `"select_mode"` | Pantalla para elegir entre 1 vs 1 y 1 vs IA |
| `"char_select"` | Pantalla de selección de personaje; llama a `run_char_select()` y luego a `run_fight()` |

---

## 6. Datos de personajes

El diccionario global `characters` centraliza toda la configuración de cada personaje.

### Estructura de una entrada

```python
"nombre_clave": {
    "folder":   str,          # Ruta relativa a la carpeta de sprites
    "health":   int,          # Puntos de vida iniciales
    "speed":    int,          # Velocidad horizontal (px/frame)
    "damage":   int,          # Daño base por golpe
    "frame_w":  int,          # Ancho de frame por defecto en el spritesheet
    "frame_h":  int,          # Alto de frame en el spritesheet
    "scale":    (int, int),   # Tamaño final renderizado (ancho, alto)
    "y_offset": int,          # Ajuste vertical para alinear sprite con hitbox
    "sprites": {
        "nombre_anim": {
            "file":   str,    # Nombre del archivo PNG
            "frames": int,    # Número de fotogramas en el sheet
            "fw":     int,    # (Opcional) Ancho de frame específico para esta animación
        },
        ...
    }
}
```

### Tabla comparativa de personajes

| Personaje | HP | Velocidad | Daño base | Estilo |
|---|---|---|---|---|
| **blind** | 100 | 7 | 15 | Equilibrado, muchas animaciones únicas |
| **kobold** | 80 | 9 | 10 | Rápido y frágil |
| **samurai** | 140 | 4 | 30 | Lento pero muy poderoso |
| **sam** | 110 | 6 | 20 | Equilibrado con animaciones completas |

### Animaciones disponibles por personaje

| Clave | Descripción |
|---|---|
| `idle` | Reposo |
| `run` | Correr |
| `jump` | Inicio del salto |
| `midair` | En el aire (velocidad vertical baja) |
| `fall` | Cayendo |
| `dash` | Dash horizontal |
| `attack1` | Ataque normal |
| `attack2` | Ataque fuerte |
| `dash_attack` | Ataque durante el dash |
| `hit` | Recibir golpe |
| `death` | Muerte |

---

## 7. Clase `Fighter`

Representa a un luchador (humano o IA). Gestiona física, animación, combate y la lógica de la CPU.

### Constantes de clase

| Constante | Valor | Descripción |
|---|---|---|
| `DASH_SPEED` | 18 | Píxeles por frame durante el dash |
| `DASH_FRAMES` | 12 | Duración del dash en frames |
| `HIT_STUN` | 14 | Frames de inmovilidad al recibir un golpe |
| `SHADOW_DELAY` | 12 | Frames de retraso del efecto ghost trail |

### Atributos de instancia

| Atributo | Tipo | Descripción |
|---|---|---|
| `key` | `str` | Clave del personaje en `characters` |
| `cfg` | `dict` | Referencia a la configuración del personaje |
| `sprites` | `dict` | Diccionario `{anim: [Surface, ...]}` cargado al inicio |
| `ctrl_key` | `str` | `"p1"` o `"p2"`, determina qué teclas usa |
| `is_ai` | `bool` | `True` si es controlado por la CPU |
| `rect` | `pygame.Rect` | Hitbox de posición (55×55 px) |
| `vel_y` | `float` | Velocidad vertical actual |
| `gravity` | `float` | Aceleración gravitacional (0.55 px/frame²) |
| `jump_power` | `float` | Impulso inicial del salto (-11) |
| `on_ground` | `bool` | `True` cuando está en el suelo/techo |
| `facing_right` | `bool` | Dirección en que mira el personaje |
| `hp` / `max_hp` | `int` | Vida actual y máxima |
| `speed` | `int` | Velocidad horizontal (tomada de `cfg`) |
| `base_damage` | `int` | Daño base (tomado de `cfg`) |
| `anim` | `str` | Nombre de la animación activa |
| `frame_idx` | `float` | Índice flotante del fotograma actual |
| `anim_spd` | `float` | Velocidad de avance de animación (0.20) |
| `attacking` | `bool` | `True` durante un ataque activo |
| `atk_type` | `str\|None` | Tipo de ataque en curso |
| `atk_timer` | `int` | Frames restantes del ataque |
| `atk_hit` | `bool` | `True` si el ataque ya conectó (evita doble daño) |
| `atk_cd` | `int` | Cooldown entre ataques (frames) |
| `dashing` | `bool` | `True` durante un dash activo |
| `dash_timer` | `int` | Frames restantes del dash |
| `dash_dir` | `int` | Dirección del dash (+1 derecha, -1 izquierda) |
| `hit_stun` | `int` | Frames de stun restantes tras recibir golpe |
| `dead` | `bool` | `True` cuando HP llega a 0 |
| `knockback` | `float` | Velocidad horizontal de retroceso (decae 22%/frame) |
| `jump_count` | `int` | Saltos realizados (máximo 2 para doble salto) |
| `shadow_hist` | `list` | Historial de snapshots para el ghost trail |
| `shadow_snap` | `tuple\|None` | Snapshot retrasado actualmente visible |
| `ai_jump_t` | `int` | Contador de frames para salto periódico de la IA |
| `ai_cd` | `int` | Cooldown de ataque de la IA |

### Métodos públicos

#### `__init__(char_key, start_x, facing_right, ctrl_key, is_ai=False)`
Inicializa el luchador cargando sprites y estableciendo todos los atributos de estado.

#### `draw(surface, flip_world=False)`
Dibuja el ghost trail y el sprite principal en `surface`. Si `flip_world=True`, voltea el sprite verticalmente. El ghost trail solo se activa en animaciones de movimiento activo (`run`, `jump`, `midair`, `fall`, `dash`, `attack1`, `attack2`, `dash_attack`).

#### `handle_input(keys, events)`
Procesa la entrada del teclado para el jugador humano. Prioridad de acciones:
1. Iniciar dash (si no está atacando ni en cooldown).
2. Dash-ataque (si está en dash y presiona ataque).
3. Iniciar ataque normal o fuerte.
4. Movimiento horizontal y salto (bloqueados durante ataque).
5. Actualizar animación según estado.

#### `handle_ai(target)`
Lógica de la CPU. Comportamiento:
- **Esquivar**: si el objetivo ataca y está a menos de 130 px, retrocede.
- **Acercarse**: si la distancia es mayor a 75 px, corre hacia el objetivo.
- **Atacar**: si está a ≤75 px y el cooldown lo permite. Usa `attack2` si tiene menos del 35% de HP, `attack1` en caso contrario.
- **Saltar**: cada 120 frames si está en el suelo.

#### `update(flip_world=False)`
Actualiza la física y el estado cada frame:
- Descuenta timers (hit_stun, atk_cd).
- Aplica movimiento de dash.
- Avanza el timer de ataque y lo finaliza cuando expira.
- Aplica knockback con decaimiento exponencial (×0.78/frame).
- Aplica gravedad y resuelve colisión con suelo/techo (normal o invertido).
- Limita la posición horizontal a los bordes de la pantalla.

#### `take_hit(dmg, kdir)`
Aplica daño, activa hit_stun y knockback. Si HP llega a 0, activa la animación de muerte y marca `dead = True`.

#### `attack_hitbox()`
Devuelve un `pygame.Rect` que representa el área de golpe activa, o `None` si no está atacando. El alcance es 70 px para `dash_attack` y 55 px para los demás.

#### `attack_damage()`
Calcula el daño del ataque actual aplicando un multiplicador según el tipo:

| Tipo | Multiplicador | Daño final (base×mult×0.33) |
|---|---|---|
| `attack1` | ×1.0 | base × 0.33 |
| `attack2` | ×1.7 | base × 0.561 |
| `dash_attack` | ×1.4 | base × 0.462 |

### Métodos privados

| Método | Descripción |
|---|---|
| `_frames(anim=None)` | Devuelve la lista de frames de la animación indicada (o la activa). Fallback a `idle`. |
| `current_img()` | Devuelve el `Surface` del fotograma actual, volteado horizontalmente si mira a la izquierda. |
| `_start_attack(atype)` | Inicia un ataque: establece tipo, calcula duración (`frames × 5 + 4`) y reinicia el índice. |
| `_set_anim(name)` | Cambia la animación activa y reinicia `frame_idx` solo si es diferente a la actual. |
| `_advance_anim()` | Avanza `frame_idx` en `anim_spd`. La animación `death` se congela en el último frame. |

---

## 8. Clase `HitEffect`

Efecto visual de partículas que aparece en el punto de impacto de cada golpe.

### `__init__(x, y, color=(255, 220, 50))`
Crea el efecto en la posición `(x, y)` con el color indicado. Genera 10 partículas con ángulo, velocidad y tamaño aleatorios.

### `update()`
Avanza la simulación un frame: mueve cada partícula según su velocidad, aplica gravedad leve (+0.4 en `vel_y`) y reduce el tamaño gradualmente. Decrementa el timer de vida.

### `draw(surface)`
Dibuja tres capas:
1. **Flash central**: círculo semitransparente que encoge con el tiempo.
2. **Partículas**: círculos pequeños que se dispersan y encogen.
3. **Texto de impacto**: etiqueta aleatoria (`HIT!`, `POW!`, `BAM!`) visible solo en los primeros 8 frames.

### Propiedad `alive`
Devuelve `True` mientras `timer > 0`. Se usa para limpiar la lista de efectos activos.

### Colores por tipo de ataque

| Tipo de ataque | Color |
|---|---|
| `attack1` (normal) | Amarillo `(255, 220, 50)` |
| `attack2` (fuerte) | Rojo `(255, 80, 80)` |
| `dash_attack` | Violeta `(150, 80, 255)` |

---

## 9. Funciones auxiliares

### `load_frames(path, fw, fh, n, scale) → list[Surface]`
Carga un spritesheet horizontal y extrae `n` fotogramas de tamaño `fw × fh`, escalándolos a `scale`. Si el archivo no existe o hay error, devuelve un placeholder magenta semitransparente.

| Parámetro | Tipo | Descripción |
|---|---|---|
| `path` | `str` | Ruta al archivo PNG |
| `fw` | `int` | Ancho de cada frame en el sheet |
| `fh` | `int` | Alto de cada frame en el sheet |
| `n` | `int` | Número de frames a extraer |
| `scale` | `(int,int)` | Tamaño final del frame escalado |

### `_placeholder(scale) → list[Surface]`
Devuelve una lista con un único `Surface` magenta semitransparente del tamaño indicado. Se usa como fallback cuando falla la carga de un sprite.

### `load_character_sprites(key) → dict`
Carga todos los sprites de un personaje usando su configuración en `characters[key]`. Devuelve un diccionario `{nombre_anim: [Surface, ...]}`.

### `load_img(path, size) → Surface`
Carga una imagen PNG y la escala al tamaño `size`. Versión simplificada para assets de UI.

### `get_video_frame() → Surface`
Lee el siguiente frame del video `nubes.mp4` con OpenCV, lo convierte de BGR a RGB, lo redimensiona a la resolución de la ventana y lo devuelve como `pygame.Surface`. Si el video llega al final, lo reinicia automáticamente.

---

## 10. Funciones de pantalla

### `draw_hud(p1, p2, mode, flip_timer, flip_world)`
Dibuja el HUD completo en la parte superior de la pantalla:
- Barra de vida de P1 (verde, izquierda).
- Barra de vida de P2 / IA (roja, derecha).
- Texto "VS" centrado.
- Indicador de estado de gravedad y temporizador de inversión.

### `_hp_bar(x, y, w, hp, max_hp, color, name, left)`
Dibuja una barra de vida individual con fondo oscuro, relleno proporcional al HP actual, borde gris y etiqueta con el nombre del personaje.

### `draw_controls(mode)`
Muestra en la parte inferior de la pantalla los controles del teclado. En modo `"1v1"` muestra los controles de ambos jugadores; en `"1vIA"` solo los de P1.

---

## 11. Loop principal y estados del juego

### `run_fight(p1_key, p2_key, mode) → str`
Ejecuta la pelea completa. Devuelve `"menu"` si el jugador presiona ESC, o `"char_select"` cuando termina la pelea.

**Flujo interno:**
1. Crea los dos `Fighter` con sus posiciones iniciales.
2. Muestra la cuenta regresiva `3 → 2 → 1 → ¡FIGHT!`.
3. Bucle a 60 FPS:
   - Gestiona el temporizador de inversión de mundo.
   - Procesa input de jugadores / IA.
   - Actualiza física de ambos luchadores.
   - Detecta colisiones de hitbox de ataque → aplica daño → genera `HitEffect`.
   - Resuelve solapamiento físico entre personajes (push-apart).
   - Dibuja fondo, personajes, efectos y HUD.
4. Al detectar un `dead`, espera 1 s, muestra la pantalla de victoria 3 s y retorna.

### `run_char_select(mode) → tuple | None`
Pantalla de selección de personaje. Devuelve `(p1_key, p2_key)` cuando ambos están elegidos, o `None` si el jugador vuelve atrás.

**Comportamiento según modo:**
- `"1vIA"`: el primer clic elige al jugador; la IA se asigna aleatoriamente entre los personajes restantes.
- `"1v1"`: primer clic → P1, segundo clic → P2, tercer clic → reinicia selección.

**Efectos visuales:**
- Borde verde para P1 seleccionado, rojo para P2.
- Borde dorado al hacer hover.
- Tooltip con estadísticas (HP, SPD, DMG) al pasar el cursor.
- Sonido de hover al cambiar de personaje.

### Loop principal (`while True`)
Máquina de estados que gestiona las transiciones entre pantallas:

```
menu ──[Jugar]──► select_mode ──[1v1 / 1vIA]──► char_select
  ▲                   ▲                              │
  │                   │                    run_char_select()
  │                   │                              │
  │                   └──────[ESC / volver]──────────┤
  │                                                  │
  │                                         run_fight()
  │                                                  │
  └──────────────────[outcome == "menu"]─────────────┤
                      [outcome == "char_select"] ─────┘
```

---

## 12. Mecánica de mundo invertido

Cada 15 segundos reales el mundo se invierte. El temporizador `flip_timer` se decrementa una vez por segundo; al llegar a 0:

1. `flip_world` se alterna (`True` ↔ `False`).
2. `flip_timer` se reinicia a 15.
3. Las velocidades verticales de ambos luchadores se ponen a 0.
4. Los historiales de ghost trail se limpian.
5. Los personajes se reposicionan al nuevo "suelo":
   - Si `flip_world` pasa a `False` (gravedad normal): los que estén en la mitad superior van al `GROUND`.
   - Si `flip_world` pasa a `True` (gravedad invertida): los que estén en la mitad inferior van al `CEILING`.
6. Se muestra un flash blanco de 120 ms como transición visual.

### Efecto en la física (`Fighter.update`)

| Estado | Gravedad | Suelo | Techo |
|---|---|---|---|
| Normal (`flip_world=False`) | `vel_y += 0.55` | `GROUND = HEIGHT - 140` | `y = 0` |
| Invertido (`flip_world=True`) | `vel_y -= 0.55` | `CEILING = 80` | `HEIGHT - rect.height` |

El fondo también se voltea verticalmente (`bg_flipped`) y los sprites de los personajes se invierten en el eje Y.

---

## 13. Sistema de controles

### Teclas por defecto

| Acción | Jugador 1 | Jugador 2 |
|---|---|---|
| Mover izquierda | `A` | `←` |
| Mover derecha | `D` | `→` |
| Saltar (doble salto) | `W` | `↑` |
| Ataque normal | `J` | `Num 1` |
| Ataque fuerte | `K` | `Num 2` |
| Dash | `L` | `Num 3` |
| Dash-ataque | `L` luego `J` o `K` | `Num3` luego `Num1` o `Num2` |
| Volver al menú | `ESC` | `ESC` |

Los controles están definidos en el diccionario global `CONTROLS` y se pueden modificar cambiando las constantes `pygame.K_*` correspondientes.

### Prioridad de acciones (por frame)

```
1. ¿Está muerto o en hit_stun?  → No hace nada
2. ¿Puede iniciar dash?         → Inicia dash
3. ¿Está en dash + tecla ataque? → Dash-ataque, cancela dash
4. ¿Puede atacar?               → Inicia attack1 o attack2
5. ¿Está atacando?              → Bloquea movimiento
6. Movimiento horizontal
7. Salto (hasta 2 veces)
8. Actualizar animación
```

---

## 14. Assets

### Spritesheets

Todos los spritesheets son PNG horizontales: los fotogramas se disponen de izquierda a derecha en una sola fila. El color negro `(0,0,0)` se usa como color clave de transparencia (`set_colorkey`).

### Formato esperado

```
[frame 0][frame 1][frame 2]...[frame n-1]
```

Ancho total = `frame_w × n_frames`  
Alto = `frame_h`

### Video de fondo

`assets/menu/nubes.mp4` — se reproduce en bucle con OpenCV. Cada frame se convierte de BGR a RGB y se transpone para adaptarse al sistema de coordenadas de Pygame (`swapaxes(0,1)`).

### Audio

| Archivo | Uso | Volumen |
|---|---|---|
| `assets/menu/music.mp3` | Música de fondo del menú (bucle infinito) | 0.5 |
| `assets/menu/hover.wav` | Sonido al pasar el cursor por un personaje | 0.4 |

Si `hover.wav` no existe, se genera un tono sintético de 880 Hz con numpy. Si numpy tampoco está disponible, el sonido se omite silenciosamente.

---

## 15. Herramienta auxiliar: `detect_sprites.py`

Script de diagnóstico que se ejecuta una sola vez para identificar las dimensiones reales de los spritesheets.

```bash
python detect_sprites.py
```

Para cada archivo PNG de cada personaje, prueba anchos de frame comunes (32, 48, 64, 80, 96, 128, 192, 240, 256 px) y muestra el primero que divide exactamente el ancho total de la imagen. Útil para configurar correctamente los valores `frame_w` y `fw` en el diccionario `characters`.

**Salida de ejemplo:**
```
========================================
  SAM
========================================
  IDLE.png                  total=672x84  -> frame_w=112  frames=6
  RUN.png                   total=768x84  -> frame_w=96   frames=8
  JUMP.png                  total=480x84  -> frame_w=96   frames=5
```

---

## 16. Constantes globales

| Constante | Valor | Descripción |
|---|---|---|
| `WIDTH` | `monitor_w - 100` | Ancho de la ventana |
| `HEIGHT` | `monitor_h - 100` | Alto de la ventana |
| `GROUND` | `HEIGHT - 140` | Posición Y del suelo en modo normal |
| `CEILING` | `80` | Posición Y del techo en modo invertido |
| `CHAR_KEYS` | `["blind","kobold","samurai","sam"]` | Lista ordenada de personajes |
| `CHAR_RECTS` | `list[pygame.Rect]` | Posiciones de los iconos en la pantalla de selección |

### Fuentes

| Variable | Tamaño | Uso |
|---|---|---|
| `font_big` | 36 px bold | Cuenta regresiva, nombre del ganador |
| `font_med` | 24 px bold | Mensajes de victoria secundarios |
| `font_small` | 18 px | Instrucciones en selección de personaje |
| `font_tiny` | 14 px | HUD, controles, estadísticas de personaje |

---

## 17. Flujo de estados

```
Inicio
  │
  ▼
┌─────────────────────────────────────────────────────────────────┐
│  MENÚ PRINCIPAL                                                 │
│  • Logo animado (oscilación senoidal)                           │
│  • Video de fondo en bucle                                      │
│  • Botones: Jugar / Salir / Toggle música                       │
└──────────────────────────┬──────────────────────────────────────┘
                           │ [Jugar]
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│  SELECCIÓN DE MODO                                              │
│  • 1 vs 1  /  1 vs IA                                          │
│  • Botón Volver                                                 │
└──────────────────────────┬──────────────────────────────────────┘
                           │ [Modo elegido]
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│  SELECCIÓN DE PERSONAJE                                         │
│  • 4 iconos con hover, stats y borde de selección               │
│  • En 1vIA: IA asignada aleatoriamente                          │
│  • En 1v1: P1 → P2 → reset                                     │
└──────────────────────────┬──────────────────────────────────────┘
                           │ [Ambos elegidos]
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│  PELEA                                                          │
│  • Cuenta regresiva 3-2-1-FIGHT                                 │
│  • Bucle de combate a 60 FPS                                    │
│  • Inversión de mundo cada 15 s                                 │
│  • Fin: pantalla de victoria → vuelve a selección               │
└─────────────────────────────────────────────────────────────────┘
```

---

*Documentación generada para Hyper Clash — `main.py` (~841 líneas) + `detect_sprites.py`*

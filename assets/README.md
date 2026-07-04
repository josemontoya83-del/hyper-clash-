# 🎮 Hyper Clash

Juego de pelea 2D local desarrollado en **Python** con **Pygame**, para uno o dos jugadores en el mismo teclado.

![Python](https://img.shields.io/badge/Python-3.x-blue)
![Pygame](https://img.shields.io/badge/Pygame-2.x-green)
![Status](https://img.shields.io/badge/status-completado-success)

## 📖 Descripción

Hyper Clash es un juego de pelea estilo arcade construido íntegramente en Python, usando Pygame para el motor gráfico/audio y OpenCV para reproducir el video de fondo animado del menú.

## ✨ Características

- 🥊 **4 personajes jugables**, cada uno con sprites, animaciones y estadísticas propias
- 🎮 **2 modos de juego**: 1 vs 1 (dos jugadores) y 1 vs IA (contra la CPU)
- 🌀 **Mecánica de mundo invertido**: la gravedad se invierte cada 15 segundos, cambiando el suelo por el techo
- ⚔️ **Sistema de combate**: ataque normal, ataque fuerte, dash y dash-ataque
- 🦘 **Doble salto** disponible para todos los personajes
- 💥 **Efectos visuales**: partículas de impacto, flash animado y sombra fantasma (ghost trail)
- 🎬 **Menú animado** con video de fondo en bucle y música de ambiente
- ❤️ **HUD** con barras de vida, indicador de gravedad y temporizador de inversión

## 🕹️ Controles

| Acción | Jugador 1 | Jugador 2 |
|---|---|---|
| Moverse | `A` / `D` | `←` / `→` |
| Saltar | `W` | `↑` |
| Ataque 1 | `J` | `Num 1` |
| Ataque 2 | `K` | `Num 2` |
| Dash | `L` | `Num 3` |
| Dash-ataque | `L` + `J` | — |

## 🛠️ Instalación y ejecución

```bash
# Clonar el repositorio
git clone https://github.com/josemontoya83-del/hyper-clash.git
cd hyper-clash

# Instalar dependencias
pip install -r requirements.txt

# Ejecutar el juego
python main.py
```

## 📦 Dependencias

- `pygame` — motor gráfico, audio, eventos y fuentes
- `opencv-python` — lectura y decodificación del video de fondo del menú
- `numpy` *(opcional)* — generación de sonido sintético para el hover del menú

## 🏗️ Arquitectura

El proyecto sigue una arquitectura orientada a objetos con una máquina de estados clásica de Pygame:

```
Importaciones
  └─► Datos de personajes (dict `characters`)
  └─► Constantes de controles (dict `CONTROLS`)
  └─► Inicialización de Pygame / ventana / fuentes
  └─► Carga de assets globales
  └─► Clase Fighter        ← lógica de personajes
  └─► Clase HitEffect      ← efectos visuales de impacto
  └─► Funciones de HUD
  └─► run_fight()          ← lógica de combate
  └─► run_char_select()    ← pantalla de selección de personaje
  └─► Loop principal con máquina de estados (menu / select_mode / char_select)
```

Documentación técnica completa disponible en [`DOCUMENTACION.md`](./DOCUMENTACION.md).

## 📂 Estructura del proyecto

```
hyper-clash/
├── main.py                  # Código fuente principal
├── detect_sprites.py        # Utilidad para detectar dimensiones de spritesheets
├── DOCUMENTACION.md         # Documentación técnica detallada
├── requirements.txt
└── assets/
    ├── chars/               # Sprites de los 4 personajes
    ├── menu/                # Assets del menú (video, música, botones)
    └── fondo.png            # Fondo del escenario de pelea
```

## 🎨 Créditos de assets

Los sprites de personajes fueron obtenidos de packs de pixel art de itch.io, incluyendo la serie *SHADOW Series - The Blind Huntress*.

## 👤 Autor

**José Antonio Montoya García**
Estudiante de Ingeniería en Software y Tecnologías Emergentes — UABC, FIAD

---

⭐ Si te gustó el proyecto, dale una estrella al repositorio.

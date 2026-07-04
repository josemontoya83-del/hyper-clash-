"""
Hyper Clash - Juego de pelea 2D
================================
Juego de pelea local desarrollado con Pygame. Soporta dos modos:
  - 1 vs 1: dos jugadores humanos en el mismo teclado.
  - 1 vs IA: un jugador humano contra un oponente controlado por la CPU.

Características principales:
  - 4 personajes seleccionables, cada uno con estadísticas y sprites únicos.
  - Mecánica de "mundo invertido" que voltea la gravedad cada 15 segundos.
  - Sistema de dash, doble salto, ataques normales y ataques de dash.
  - Efectos visuales de impacto con partículas.
  - Menú animado con video de fondo y música de ambiente.

Controles:
  Jugador 1 : A/D mover | W saltar | J ataque1 | K ataque2 | L dash | L+J dash-ataque
  Jugador 2 : ←/→ mover | ↑ saltar | Num1 ataque1 | Num2 ataque2 | Num3 dash

Dependencias: pygame, opencv-python (cv2), numpy (opcional, para sonido hover sintético)
"""

import pygame
import sys
import cv2
import math
import os
import random

# ─────────────────────────────────────────────────────────────────────────────
# DATOS DE PERSONAJES
# Diccionario con la configuración de cada personaje jugable.
# Cada entrada define:
#   folder    – ruta a la carpeta de sprites del personaje.
#   health    – puntos de vida iniciales.
#   speed     – velocidad de desplazamiento horizontal (píxeles/frame).
#   damage    – daño base por golpe (se multiplica según el tipo de ataque).
#   frame_w   – ancho de cada fotograma en el spritesheet por defecto.
#   frame_h   – alto de cada fotograma en el spritesheet.
#   scale     – tamaño final (ancho, alto) al que se escala el sprite en pantalla.
#   y_offset  – ajuste vertical para alinear el sprite con el hitbox del personaje.
#   sprites   – diccionario de animaciones; cada animación indica el archivo PNG,
#               el número de fotogramas y, opcionalmente, un ancho de frame propio (fw).
# ─────────────────────────────────────────────────────────────────────────────
characters = {
    "blind": {
        "folder": "assets/chars/blind",
        "health": 100, "speed": 7, "damage": 15,
        "frame_w": 240, "frame_h": 128, "scale": (200, 160),
        "y_offset": 100,
        "sprites": {
            "idle":        {"file": "1 - Idle.png",         "frames": 12},
            "run":         {"file": "2 - Run.png",          "frames": 8},
            "jump":        {"file": "3 - jump.png",         "frames": 4},
            "midair":      {"file": "4 - mid-air.png",      "frames": 2},
            "fall":        {"file": "5 - fall.png",         "frames": 4},
            "dash":        {"file": "6 - dash.png",         "frames": 4},
            "attack1":     {"file": "10 - attack 1.png",    "frames": 4},
            "attack2":     {"file": "11 - attack 3.png",    "frames": 6},
            "dash_attack": {"file": "12 - dash attack.png", "frames": 4},
            "hit":         {"file": "14 - hit.png",         "frames": 2},
            "death":       {"file": "15 - death.png",       "frames": 6},
        }
    },
    "kobold": {
        "folder": "assets/chars/Kobold",
        "health": 80, "speed": 9, "damage": 10,
        "frame_w": 148, "frame_h": 96, "scale": (120, 100),
        "y_offset": 45,
        "sprites": {
            "idle":        {"file": "IDLE.png",     "frames": 6},
            "run":         {"file": "RUN.png",      "frames": 8},
            "jump":        {"file": "RUN.png",      "frames": 4},
            "midair":      {"file": "IDLE.png",     "frames": 3},
            "fall":        {"file": "RUN.png",      "frames": 4},
            "dash":        {"file": "RUN.png",      "frames": 8},
            "attack1":     {"file": "ATTACK 1.png", "frames": 5},
            "attack2":     {"file": "ATTACK 1.png", "frames": 5},
            "dash_attack": {"file": "ATTACK 1.png", "frames": 5},
            "hit":         {"file": "IDLE.png",     "frames": 3},
            "death":       {"file": "IDLE.png",     "frames": 6},
        }
    },
    "samurai": {
        "folder": "assets/chars/samurai",
        "health": 140, "speed": 4, "damage": 30,
        "frame_w": 160, "frame_h": 96, "scale": (180, 150),
        "y_offset": 60,
        "sprites": {
            "idle":        {"file": "IDLE.png",     "frames": 6,  "fw": 160},
            "run":         {"file": "RUN.png",      "frames": 8,  "fw": 192},
            "jump":        {"file": "RUN.png",      "frames": 4,  "fw": 192},
            "midair":      {"file": "IDLE.png",     "frames": 3,  "fw": 160},
            "fall":        {"file": "RUN.png",      "frames": 4,  "fw": 192},
            "dash":        {"file": "RUN.png",      "frames": 8,  "fw": 192},
            "attack1":     {"file": "ATTACK 1.png", "frames": 6,  "fw": 112},
            "attack2":     {"file": "ATTACK 1.png", "frames": 6,  "fw": 112},
            "dash_attack": {"file": "ATTACK 1.png", "frames": 6,  "fw": 112},
            "hit":         {"file": "HURT.png",     "frames": 3,  "fw": 128},
            "death":       {"file": "HURT.png",     "frames": 3,  "fw": 128},
        }
    },
    "sam": {
        "folder": "assets/chars/sam",
        "health": 110, "speed": 6, "damage": 20,
        "frame_w": 96, "frame_h": 84, "scale": (180, 150),
        "y_offset": 80,
        "sprites": {
            "idle":        {"file": "IDLE.png",     "frames": 6,  "fw": 112},
            "run":         {"file": "RUN.png",      "frames": 8,  "fw": 96},
            "jump":        {"file": "JUMP.png",     "frames": 5,  "fw": 96},
            "midair":      {"file": "JUMP.png",     "frames": 3,  "fw": 96},
            "fall":        {"file": "JUMP.png",     "frames": 3,  "fw": 96},
            "dash":        {"file": "WALK.png",     "frames": 8,  "fw": 96},
            "attack1":     {"file": "ATTACK 1.png", "frames": 6,  "fw": 96},
            "attack2":     {"file": "ATTACK 2.png", "frames": 5,  "fw": 96},
            "dash_attack": {"file": "ATTACK 3.png", "frames": 6,  "fw": 96},
            "hit":         {"file": "HURT.png",     "frames": 4,  "fw": 96},
            "death":       {"file": "DEATH.png",    "frames": 12, "fw": 96},
        }
    },
}

CONTROLS = {
    "p1": {
        "left": pygame.K_a, "right": pygame.K_d, "jump": pygame.K_w,
        "attack1": pygame.K_j, "attack2": pygame.K_k, "dash": pygame.K_l,
    },
    "p2": {
        "left": pygame.K_LEFT, "right": pygame.K_RIGHT, "jump": pygame.K_UP,
        "attack1": pygame.K_KP1, "attack2": pygame.K_KP2, "dash": pygame.K_KP3,
    },
}

pygame.init()
pygame.mixer.init()

# Sonido hover de personaje
try:
    hover_sound = pygame.mixer.Sound("assets/menu/hover.wav")
    hover_sound.set_volume(0.4)
except:
    try:
        import numpy as np
        sample_rate = 22050
        duration    = 0.08
        t    = np.linspace(0, duration, int(sample_rate * duration), False)
        wave = (np.sin(2 * np.pi * 880 * t) * 0.3 * 32767).astype(np.int16)
        stereo = np.column_stack([wave, wave])
        hover_sound = pygame.sndarray.make_sound(stereo)
        hover_sound.set_volume(0.3)
    except:
        hover_sound = None
info = pygame.display.Info()
WIDTH, HEIGHT = info.current_w - 100, info.current_h - 100
GROUND  = HEIGHT - 140
CEILING = 80
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Hyper Clash")
clock = pygame.time.Clock()

font_big   = pygame.font.SysFont("Arial", 36, bold=True)
font_med   = pygame.font.SysFont("Arial", 24, bold=True)
font_small = pygame.font.SysFont("Arial", 18)
font_tiny  = pygame.font.SysFont("Arial", 14)

def load_frames(path, fw, fh, n, scale):
    try:
        sheet = pygame.image.load(path).convert_alpha()
        sheet.set_colorkey((0, 0, 0))
        frames = []
        max_n = sheet.get_width() // fw
        for i in range(min(n, max_n)):
            f = sheet.subsurface((i * fw, 0, fw, fh)).copy()
            frames.append(pygame.transform.scale(f, scale))
        return frames if frames else _placeholder(scale)
    except Exception as e:
        print(f"[ERROR] {path}: {e}")
        return _placeholder(scale)

def _placeholder(scale):
    s = pygame.Surface(scale, pygame.SRCALPHA)
    s.fill((180, 80, 180, 160))
    return [s]

def load_character_sprites(key):
    cfg = characters[key]
    folder, default_fw, fh, scale = cfg["folder"], cfg["frame_w"], cfg["frame_h"], cfg["scale"]
    result = {}
    for name, info in cfg["sprites"].items():
        fw   = info.get("fw", default_fw)
        path = os.path.join(folder, info["file"])
        result[name] = load_frames(path, fw, fh, info["frames"], scale)
    return result

def load_img(path, size):
    return pygame.transform.scale(pygame.image.load(path).convert_alpha(), size)

video = cv2.VideoCapture("assets/menu/nubes.mp4")
def get_video_frame():
    ret, frame = video.read()
    if not ret:
        video.set(cv2.CAP_PROP_POS_FRAMES, 0); ret, frame = video.read()
    frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    frame = cv2.resize(frame, (WIDTH, HEIGHT))
    return pygame.surfarray.make_surface(frame.swapaxes(0, 1))

pygame.mixer.music.load("assets/menu/music.mp3")
pygame.mixer.music.set_volume(0.5)
pygame.mixer.music.play(-1)

play_img      = load_img("assets/menu/play.png",       (260, 90))
exit_img      = load_img("assets/menu/exit.png",       (260, 90))
logo_img      = load_img("assets/menu/logo.png",       (500, 220))
music_img     = load_img("assets/menu/music.png",      (70, 70))
mode1_img     = load_img("assets/menu/1vs1.png",       (420, 140))
mode2_img     = load_img("assets/menu/1vsIA.png",      (420, 140))
back_img      = load_img("assets/menu/volver.png",     (220, 80))
titlemode_img = load_img("assets/menu/selectmode.png", (560, 140))
titlechar_img = load_img("assets/menu/select_character.png", (560, 140))
background    = load_img("assets/fondo.png",           (WIDTH, HEIGHT))
char_icons    = {k: load_img(os.path.join(characters[k]["folder"], "Preview.png"), (150, 150))
                 for k in characters}

play_button  = pygame.Rect(WIDTH//2 - 130, HEIGHT//2 - 40,  260, 90)
exit_button  = pygame.Rect(WIDTH//2 - 130, HEIGHT//2 + 80,  260, 90)
music_button = pygame.Rect(WIDTH - 120,    20,               70,  70)
mode1_button = pygame.Rect(WIDTH//2 - 210, HEIGHT//2 - 70,  420, 140)
mode2_button = pygame.Rect(WIDTH//2 - 210, HEIGHT//2 + 100, 420, 140)
back_button  = pygame.Rect(20, 20, 220, 80)
CHAR_KEYS  = list(characters.keys())
CHAR_RECTS = [
    pygame.Rect(WIDTH//2 - 420, HEIGHT//2 - 80, 170, 200),
    pygame.Rect(WIDTH//2 - 200, HEIGHT//2 - 80, 170, 200),
    pygame.Rect(WIDTH//2 + 20,  HEIGHT//2 - 80, 170, 200),
    pygame.Rect(WIDTH//2 + 240, HEIGHT//2 - 80, 170, 200),
]

# ═══════════════════════════════════════════════════════════════════════════
#  CLASE FIGHTER
# ═══════════════════════════════════════════════════════════════════════════
class Fighter:
    DASH_SPEED    = 18
    DASH_FRAMES   = 12
    HIT_STUN      = 14
    SHADOW_DELAY  = 12   # frames de retraso de la sombra

    def __init__(self, char_key, start_x, facing_right, ctrl_key, is_ai=False):
        self.key          = char_key
        self.cfg          = characters[char_key]
        self.sprites      = load_character_sprites(char_key)
        self.ctrl_key     = ctrl_key
        self.is_ai        = is_ai

        self.rect         = pygame.Rect(start_x, GROUND, 55, 55)
        self.vel_y        = 0.0
        self.gravity      = 0.55
        self.jump_power   = -11
        self.on_ground    = False
        self.facing_right = facing_right

        self.hp           = self.cfg["health"]
        self.max_hp       = self.cfg["health"]
        self.speed        = self.cfg["speed"]
        self.base_damage  = self.cfg["damage"]

        self.anim         = "idle"
        self.frame_idx    = 0.0
        self.anim_spd     = 0.20

        self.attacking    = False
        self.atk_type     = None
        self.atk_timer    = 0
        self.atk_hit      = False
        self.atk_cd       = 0

        self.dashing      = False
        self.dash_timer   = 0
        self.dash_dir     = 1

        self.hit_stun     = 0
        self.dead         = False
        self.knockback    = 0.0
        self.jump_count   = 0

        # Sombra: guarda (x, y, imagen) con delay
        self.shadow_hist  = []
        self.shadow_snap  = None   # el snapshot retrasado

        self.ai_jump_t    = 0
        self.ai_cd        = 0

    def _frames(self, anim=None):
        key = anim or self.anim
        return self.sprites.get(key, self.sprites["idle"])

    def current_img(self):
        frames = self._frames()
        idx = int(self.frame_idx) % len(frames)
        img = frames[idx]
        if not self.facing_right:
            img = pygame.transform.flip(img, True, False)
        return img

    # ── DIBUJAR ─────────────────────────────────────────────────────────
    def draw(self, surface, flip_world=False):
        img   = self.current_img()
        y_off = self.cfg["y_offset"]

        # Invertir verticalmente si el mundo está boca abajo
        if flip_world:
            img = pygame.transform.flip(img, False, True)

        w, h = img.get_size()

        if flip_world:
            draw_x = self.rect.x - w // 2
            draw_y = self.rect.y - y_off // 2
        else:
            draw_x = self.rect.x - w // 2
            draw_y = self.rect.y - h + y_off

        # ── 1. Guardar snapshot solo cuando hay movimiento activo ──────────
        # No guardar en idle/hit/death para evitar el efecto doble
        ANIMS_CON_SOMBRA = {"run", "jump", "midair", "fall", "dash",
                            "attack1", "attack2", "dash_attack"}
        if self.anim in ANIMS_CON_SOMBRA:
            self.shadow_hist.append((self.rect.x, self.rect.y, img, y_off))
            if len(self.shadow_hist) > self.SHADOW_DELAY:
                self.shadow_snap = self.shadow_hist.pop(0)
        else:
            # Al dejar de moverse limpiar historial gradualmente
            if self.shadow_hist:
                self.shadow_hist.pop(0)
            else:
                self.shadow_snap = None

        # ── 2. Dibujar sombra retrasada ──────────────────────────────────
        if self.shadow_snap:
            sx, sy, simg, s_yoff = self.shadow_snap
            sw, sh = simg.get_size()
            ghost  = simg.copy()
            ghost.set_alpha(50)
            if flip_world:
                gx = sx - sw // 2
                gy = sy - s_yoff // 2
            else:
                gx = sx - sw // 2
                gy = sy - sh + s_yoff
            surface.blit(ghost, (gx, gy))

        # ── 4. Dibujar sprite principal ──────────────────────────────────
        surface.blit(img, (draw_x, draw_y))

    def handle_input(self, keys, events):
        if self.dead or self.hit_stun > 0:
            return
        ctrl = CONTROLS[self.ctrl_key]

        if not self.dashing and not self.attacking and self.atk_cd == 0:
            if keys[ctrl["dash"]]:
                self.dashing    = True
                self.dash_timer = self.DASH_FRAMES
                self.dash_dir   = 1 if self.facing_right else -1
                self._set_anim("dash")

        if self.dashing:
            for e in events:
                if e.type == pygame.KEYDOWN and e.key in (ctrl["attack1"], ctrl["attack2"]):
                    self._start_attack("dash_attack")
                    self.dashing = False
            return

        if not self.attacking and self.atk_cd == 0:
            for e in events:
                if e.type == pygame.KEYDOWN:
                    if e.key == ctrl["attack1"]:  self._start_attack("attack1")
                    elif e.key == ctrl["attack2"]: self._start_attack("attack2")

        if self.attacking:
            return

        moved = False
        if keys[ctrl["left"]]:
            self.rect.x -= self.speed; self.facing_right = False; moved = True
        if keys[ctrl["right"]]:
            self.rect.x += self.speed; self.facing_right = True;  moved = True

        for e in events:
            if e.type == pygame.KEYDOWN and e.key == ctrl["jump"]:
                if self.jump_count < 2:
                    self.vel_y = self.jump_power
                    self.jump_count += 1

        if not self.on_ground:
            if self.vel_y < -3:  self._set_anim("jump")
            elif self.vel_y < 2: self._set_anim("midair")
            else:                 self._set_anim("fall")
        elif moved: self._set_anim("run")
        else:       self._set_anim("idle")

    def handle_ai(self, target):
        if self.dead or self.hit_stun > 0: return
        self.ai_jump_t += 1
        if self.ai_cd > 0: self.ai_cd -= 1

        dist = abs(self.rect.x - target.rect.x)
        if target.attacking and dist < 130:
            dodge = -1 if target.rect.x < self.rect.x else 1
            self.rect.x += dodge * self.speed * 2

        if self.attacking: return

        if dist > 75:
            if self.rect.x < target.rect.x:
                self.rect.x += self.speed; self.facing_right = True
            else:
                self.rect.x -= self.speed; self.facing_right = False
            self._set_anim("run")
        else:
            self._set_anim("idle")

        if dist <= 75 and self.ai_cd == 0:
            t = "attack2" if self.hp < self.max_hp * 0.35 else "attack1"
            self._start_attack(t); self.ai_cd = 40

        if self.ai_jump_t > 120 and self.on_ground:
            self.vel_y = self.jump_power
            self.on_ground = False; self.jump_count = 1; self.ai_jump_t = 0

    def update(self, flip_world=False):
        if self.dead:
            self._advance_anim(); return

        if self.hit_stun > 0: self.hit_stun -= 1
        if self.atk_cd   > 0: self.atk_cd   -= 1

        if self.dashing:
            self.rect.x    += self.DASH_SPEED * self.dash_dir
            self.dash_timer -= 1
            if self.dash_timer <= 0:
                self.dashing = False; self._set_anim("idle")

        if self.attacking:
            self._advance_anim()
            self.atk_timer -= 1
            if self.atk_timer <= 0:
                self.attacking = False; self.atk_type = None
                self.atk_hit   = False; self.atk_cd   = 10
                self._set_anim("idle")
        else:
            self._advance_anim()

        self.rect.x  += int(self.knockback)
        self.knockback *= 0.78

        if flip_world:
            self.vel_y  -= self.gravity
            self.rect.y += int(self.vel_y)
            if self.rect.y <= CEILING:
                self.rect.y = CEILING; self.vel_y = 0
                self.on_ground = True;  self.jump_count = 0
            else:
                self.on_ground = False
            if self.rect.y > HEIGHT - self.rect.height:
                self.rect.y = HEIGHT - self.rect.height; self.vel_y = 0
        else:
            self.vel_y  += self.gravity
            self.rect.y += int(self.vel_y)
            if self.rect.y >= GROUND:
                self.rect.y = GROUND; self.vel_y = 0
                self.on_ground = True; self.jump_count = 0
            else:
                self.on_ground = False
            if self.rect.y < 0:
                self.rect.y = 0; self.vel_y = 0

        self.rect.x = max(0, min(self.rect.x, WIDTH - self.rect.width))

    def take_hit(self, dmg, kdir):
        if self.dead: return
        self.hp -= dmg; self.hit_stun = self.HIT_STUN
        self.knockback = kdir * 11
        self._set_anim("hit"); self.frame_idx = 0.0
        if self.hp <= 0:
            self.hp = 0; self.dead = True
            self._set_anim("death"); self.frame_idx = 0.0

    def attack_hitbox(self):
        if not self.attacking: return None
        reach = 70 if self.atk_type == "dash_attack" else 55
        if self.facing_right:
            return pygame.Rect(self.rect.right, self.rect.y + 5, reach, 42)
        else:
            return pygame.Rect(self.rect.left - reach, self.rect.y + 5, reach, 42)

    def attack_damage(self):
        mult = {"attack1": 1.0, "attack2": 1.7, "dash_attack": 1.4}.get(self.atk_type, 1.0)
        return self.base_damage * mult * 0.33

    def _start_attack(self, atype):
        frames = self._frames(atype)
        self.attacking = True; self.atk_type = atype
        self.atk_timer = len(frames) * 5 + 4
        self.atk_hit   = False
        self._set_anim(atype); self.frame_idx = 0.0

    def _set_anim(self, name):
        if self.anim != name:
            self.anim = name; self.frame_idx = 0.0

    def _advance_anim(self):
        frames = self._frames()
        self.frame_idx += self.anim_spd
        if self.anim == "death" and self.frame_idx >= len(frames):
            self.frame_idx = len(frames) - 0.01
        else:
            self.frame_idx %= len(frames)

# ═══════════════════════════════════════════════════════════════════════════
#  EFECTOS DE GOLPE
# ═══════════════════════════════════════════════════════════════════════════
class HitEffect:
    def __init__(self, x, y, color=(255, 220, 50)):
        self.x       = x
        self.y       = y
        self.timer   = 18        # duración en frames
        self.color   = color
        # Partículas: (dx, dy, tamaño)
        self.particles = []
        for _ in range(10):
            angle  = random.uniform(0, 2 * math.pi)
            speed  = random.uniform(3, 9)
            self.particles.append([
                random.uniform(-8, 8),          # offset x inicial
                random.uniform(-8, 8),          # offset y inicial
                math.cos(angle) * speed,        # velocidad x
                math.sin(angle) * speed,        # velocidad y
                random.randint(3, 7),           # tamaño
            ])

    def update(self):
        self.timer -= 1
        for p in self.particles:
            p[0] += p[2]   # mover x
            p[1] += p[3]   # mover y
            p[3] += 0.4    # gravedad leve
            p[4] = max(1, p[4] - 0.3)  # encoger

    def draw(self, surface):
        if self.timer <= 0:
            return
        alpha = int(255 * (self.timer / 18))

        # Flash central
        radius = int(22 * (self.timer / 18))
        if radius > 0:
            flash = pygame.Surface((radius*2, radius*2), pygame.SRCALPHA)
            pygame.draw.circle(flash, (*self.color, min(alpha, 160)), (radius, radius), radius)
            surface.blit(flash, (self.x - radius, self.y - radius))

        # Partículas
        for p in self.particles:
            px, py, _, _, size = p
            if size >= 1:
                part = pygame.Surface((int(size*2), int(size*2)), pygame.SRCALPHA)
                pygame.draw.circle(part, (*self.color, alpha),
                                   (int(size), int(size)), int(size))
                surface.blit(part, (int(self.x + px - size), int(self.y + py - size)))

        # Texto de impacto (solo primeros frames)
        if self.timer > 10:
            labels = ["HIT!", "POW!", "BAM!"]
            txt = font_tiny.render(random.choice(labels) if self.timer == 18 else "HIT!",
                                   True, self.color)
            surface.blit(txt, (self.x - txt.get_width()//2, self.y - 30))

    @property
    def alive(self):
        return self.timer > 0

# ═══════════════════════════════════════════════════════════════════════════
#  HUD + CONTROLES
# ═══════════════════════════════════════════════════════════════════════════
def draw_hud(p1, p2, mode, flip_timer, flip_world):
    BAR_W = 220
    _hp_bar(40, 18, BAR_W, p1.hp, p1.max_hp, (50, 210, 70), p1.key.upper(), left=True)
    label2 = "IA" if p2.is_ai else p2.key.upper()
    _hp_bar(WIDTH - 40 - BAR_W, 18, BAR_W, p2.hp, p2.max_hp, (220, 60, 60), label2, left=False)
    vs = font_tiny.render("VS", True, (255, 255, 255))
    screen.blit(vs, (WIDTH//2 - vs.get_width()//2, 22))
    flip_color = (255, 80, 80) if flip_world else (100, 200, 255)
    flip_label = "⬆ MUNDO INVERTIDO" if flip_world else "⬇ MUNDO NORMAL"
    ft = font_tiny.render(f"{flip_label}  [{flip_timer}s]", True, flip_color)
    screen.blit(ft, (WIDTH//2 - ft.get_width()//2, 45))

def _hp_bar(x, y, w, hp, max_hp, color, name, left):
    ratio = max(0.0, hp / max_hp)
    pygame.draw.rect(screen, (40, 10, 10),   (x, y, w, 20), border_radius=5)
    pygame.draw.rect(screen, color,           (x, y, int(w * ratio), 20), border_radius=5)
    pygame.draw.rect(screen, (220, 220, 220), (x, y, w, 20), 1, border_radius=5)
    ns = font_tiny.render(name, True, (255, 255, 255))
    screen.blit(ns, (x if left else x + w - ns.get_width(), y + 22))

def draw_controls(mode):
    lines = ["P1: WASD mover  |  J Atk1  |  K Atk2  |  L Dash  |  L+J DashAtk"]
    if mode == "1v1":
        lines.append("P2: Flechas mover  |  Num1 Atk1  |  Num2 Atk2  |  Num3 Dash")
    y0 = HEIGHT - len(lines) * 17 - 4
    for i, line in enumerate(lines):
        s = font_tiny.render(line, True, (170, 170, 170))
        screen.blit(s, (WIDTH//2 - s.get_width()//2, y0 + i * 17))

# ═══════════════════════════════════════════════════════════════════════════
#  PELEA
# ═══════════════════════════════════════════════════════════════════════════
def run_fight(p1_key, p2_key, mode):
    p1 = Fighter(p1_key, WIDTH//2 - 300, True,  "p1", is_ai=False)
    p2 = Fighter(p2_key, WIDTH//2 + 300, False, "p2", is_ai=(mode == "1vIA"))

    flip_world  = False
    flip_timer  = 15
    last_tick   = pygame.time.get_ticks()
    bg_flipped  = pygame.transform.flip(background, False, True)
    hit_effects = []   # lista de efectos de golpe activos

    for n in ["3", "2", "1", "¡FIGHT!"]:
        screen.blit(background, (0, 0))
        color = (255, 60, 60) if n == "¡FIGHT!" else (255, 220, 0)
        t = font_big.render(n, True, color)
        screen.blit(t, (WIDTH//2 - t.get_width()//2, HEIGHT//2 - 40))
        pygame.display.update()
        pygame.time.wait(600 if n != "¡FIGHT!" else 400)

    while True:
        clock.tick(60)
        events = pygame.event.get()
        for e in events:
            if e.type == pygame.QUIT: pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                return "menu"

        now = pygame.time.get_ticks()
        if now - last_tick >= 1000:
            flip_timer -= 1
            last_tick   = now
            if flip_timer <= 0:
                flip_world = not flip_world
                flip_timer = 15
                p1.vel_y = p2.vel_y = 0
                # Limpiar historial de sombra al invertir
                p1.shadow_hist.clear(); p1.shadow_snap = None
                p2.shadow_hist.clear(); p2.shadow_snap = None
                if not flip_world:
                    if p1.rect.y < HEIGHT//2: p1.rect.y = GROUND
                    if p2.rect.y < HEIGHT//2: p2.rect.y = GROUND
                else:
                    if p1.rect.y > HEIGHT//2: p1.rect.y = CEILING
                    if p2.rect.y > HEIGHT//2: p2.rect.y = CEILING
                flash = pygame.Surface((WIDTH, HEIGHT))
                flash.fill((255, 255, 255)); flash.set_alpha(140)
                screen.blit(flash, (0, 0))
                pygame.display.update()
                pygame.time.wait(120)

        keys = pygame.key.get_pressed()
        p1.handle_input(keys, events)
        if p2.is_ai: p2.handle_ai(p1)
        else:         p2.handle_input(keys, events)

        p1.update(flip_world)
        p2.update(flip_world)

        for attacker, defender in [(p1, p2), (p2, p1)]:
            if attacker.attacking and not attacker.atk_hit:
                hb = attacker.attack_hitbox()
                if hb and hb.colliderect(defender.rect):
                    defender.take_hit(attacker.attack_damage(),
                                      1 if attacker.facing_right else -1)
                    attacker.atk_hit = True
                    # Crear efecto de golpe en el punto de impacto
                    ex = (hb.x + hb.width//2)
                    ey = (hb.y + hb.height//2)
                    # Color según tipo de ataque
                    if attacker.atk_type == "attack2":
                        color = (255, 80, 80)    # rojo para ataque fuerte
                    elif attacker.atk_type == "dash_attack":
                        color = (150, 80, 255)   # violeta para dash attack
                    else:
                        color = (255, 220, 50)   # amarillo para ataque normal
                    hit_effects.append(HitEffect(ex, ey, color))

        ov = p1.rect.inflate(-8, 0).clip(p2.rect.inflate(-8, 0))
        if ov.width > 0:
            push = ov.width // 2 + 1
            if p1.rect.centerx < p2.rect.centerx:
                p1.rect.x -= push; p2.rect.x += push
            else:
                p1.rect.x += push; p2.rect.x -= push

        screen.blit(bg_flipped if flip_world else background, (0, 0))
        p1.draw(screen, flip_world)
        p2.draw(screen, flip_world)

        # Actualizar y dibujar efectos de golpe
        for ef in hit_effects:
            ef.update()
            ef.draw(screen)
        hit_effects[:] = [ef for ef in hit_effects if ef.alive]

        draw_hud(p1, p2, mode, flip_timer, flip_world)
        draw_controls(mode)
        pygame.display.update()

        if p1.dead or p2.dead:
            pygame.time.wait(1000)
            winner = ("IA" if p2.is_ai else p2.key.upper()) if p1.dead else p1.key.upper()
            screen.blit(bg_flipped if flip_world else background, (0, 0))
            p1.draw(screen, flip_world); p2.draw(screen, flip_world)
            draw_hud(p1, p2, mode, flip_timer, flip_world)
            m1 = font_big.render(f"¡{winner} GANA! 🏆", True, (255, 220, 0))
            m2 = font_med.render("ESC = menú   |   cualquier tecla = revancha", True, (200, 200, 200))
            screen.blit(m1, (WIDTH//2 - m1.get_width()//2, HEIGHT//2 - 50))
            screen.blit(m2, (WIDTH//2 - m2.get_width()//2, HEIGHT//2 + 10))
            pygame.display.update()
            pygame.time.wait(3000)
            return "char_select"

# ═══════════════════════════════════════════════════════════════════════════
#  SELECCIÓN DE PERSONAJE
# ═══════════════════════════════════════════════════════════════════════════
def run_char_select(mode):
    sel          = [None, None]
    last_hovered = None   # personaje sobre el que estaba el cursor el frame anterior

    while True:
        clock.tick(60)
        vf     = get_video_frame()
        events = pygame.event.get()
        for e in events:
            if e.type == pygame.QUIT: pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                return None
            if e.type == pygame.MOUSEBUTTONDOWN:
                mp = e.pos
                
                if back_button.collidepoint(mp): return None
                for i, rect in enumerate(CHAR_RECTS):
                    if rect.collidepoint(mp):
                        key = CHAR_KEYS[i]
                        if mode == "1vIA":
                            sel[0] = key
                            if key == "kobold":
                                sel[1] = "blind"
                            elif key == "blind":
                                sel[1] = "kobold"
                            else:
                                sel[1] = random.choice(["blind", "kobold"])
                        else:
                            if sel[0] is None:   sel[0] = key
                            elif sel[1] is None: sel[1] = key
                            else:                sel = [None, None]
                        break

        if sel[0] and sel[1]:
            return sel[0], sel[1]

        screen.blit(vf, (0, 0))
        screen.blit(back_img,      (30, 20))
        screen.blit(titlechar_img, (WIDTH//2 - 280, 45))

        if mode == "1vIA":     inst = "Elige tu personaje  (IA será aleatoria)"
        elif sel[0] is None:   inst = "P1 (verde): elige tu personaje"
        else:                  inst = f"P1: {sel[0].upper()}  —  P2 (rojo): elige tu personaje"
        is_ = font_small.render(inst, True, (255, 255, 180))
        screen.blit(is_, (WIDTH//2 - is_.get_width()//2, 160))

        mp = pygame.mouse.get_pos()

        # Detectar qué personaje tiene el hover y reproducir sonido al cambiar
        current_hovered = None
        for i, key in enumerate(CHAR_KEYS):
            if CHAR_RECTS[i].collidepoint(mp):
                current_hovered = key
                break
        if current_hovered != last_hovered and current_hovered is not None:
            if hover_sound: hover_sound.play()
        last_hovered = current_hovered

        for i, key in enumerate(CHAR_KEYS):
            rect = CHAR_RECTS[i]
            bg = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
            bg.fill((15, 15, 25, 170))
            screen.blit(bg, rect.topleft)
            if key == sel[0]:
                pygame.draw.rect(screen, (50, 255, 100), rect.inflate(8, 8), 3, border_radius=10)
            elif key == sel[1]:
                pygame.draw.rect(screen, (255, 80, 80),  rect.inflate(8, 8), 3, border_radius=10)
            elif rect.collidepoint(mp):
                pygame.draw.rect(screen, (255, 215, 0),  rect.inflate(8, 8), 2, border_radius=10)
            icon = char_icons[key]
            screen.blit(icon, (rect.x + (rect.w - icon.get_width())//2, rect.y + 10))
            ns = font_small.render(key.upper(), True, (255, 255, 255))
            screen.blit(ns, (rect.x + (rect.w - ns.get_width())//2, rect.bottom - 30))
            if rect.collidepoint(mp):
                c = characters[key]
                stats = [f"HP  {c['health']}", f"SPD {c['speed']}", f"DMG {c['damage']}"]
                px = rect.x - 95 if rect.x > 400 else rect.right + 5
                px = max(4, min(px, WIDTH - 90))
                for li, st in enumerate(stats):
                    ss = font_tiny.render(st, True, (255, 255, 140))
                    screen.blit(ss, (px, rect.y + li * 19))

        if mode == "1v1":
            leg = font_tiny.render("Verde=P1  |  Rojo=P2  |  3er click=resetear", True, (190, 190, 190))
            screen.blit(leg, (WIDTH//2 - leg.get_width()//2, HEIGHT - 22))
        pygame.display.update()

# ═══════════════════════════════════════════════════════════════════════════
#  LOOP PRINCIPAL
# ═══════════════════════════════════════════════════════════════════════════
game_state = "menu"
game_mode  = None
music_on   = True

while True:
    clock.tick(60)
    vf = get_video_frame()

    if game_state == "menu":
        for e in pygame.event.get():
            if e.type == pygame.QUIT: pygame.quit(); sys.exit()
            if e.type == pygame.MOUSEBUTTONDOWN:
                mp = e.pos
                if music_button.collidepoint(mp):
                    music_on = not music_on
                    if music_on:
                        pygame.mixer.music.set_volume(0.5)
                    else:
                        pygame.mixer.music.set_volume(0)
                if play_button.collidepoint(mp):  
                    game_state = "select_mode"
                if exit_button.collidepoint(mp):  
                    pygame.quit(); sys.exit()
        screen.blit(vf, (0, 0))
        screen.blit(logo_img,  (WIDTH//2 - 250, 20 + math.sin(pygame.time.get_ticks()*0.003)*10))
        screen.blit(play_img,  (WIDTH//2 - 130, HEIGHT//2 - 40))
        screen.blit(exit_img,  (WIDTH//2 - 130, HEIGHT//2 + 80))
        screen.blit(music_img, (WIDTH - 120, 20))
        pygame.display.update()

    elif game_state == "select_mode":
        for e in pygame.event.get():
            if e.type == pygame.QUIT: pygame.quit(); sys.exit()
            if e.type == pygame.MOUSEBUTTONDOWN:
                mp = e.pos
                if music_button.collidepoint(mp):
                    music_on = not music_on
                    pygame.mixer.music.set_volume(0.5 if music_on else 0)
                if mode1_button.collidepoint(mp): game_mode = "1v1";  game_state = "char_select"
                if mode2_button.collidepoint(mp): game_mode = "1vIA"; game_state = "char_select"
                if back_button.collidepoint(mp):  game_state = "menu"
        screen.blit(vf, (0, 0))
        screen.blit(titlemode_img, (WIDTH//2 - 280, 105))
        screen.blit(mode1_img, (WIDTH//2 - 210, HEIGHT//2 - 70))
        screen.blit(mode2_img, (WIDTH//2 - 210, HEIGHT//2 + 100))
        screen.blit(back_img,  (30, 30))
        screen.blit(music_img, (WIDTH - 120, 20))
        pygame.display.update()

    elif game_state == "char_select":
        pygame.mixer.music.stop()
        result = run_char_select(game_mode)
        if result is None:
            game_state = "select_mode"
            pygame.mixer.music.play(-1)
        else:
            p1_key, p2_key = result
            outcome = run_fight(p1_key, p2_key, game_mode)
            pygame.mixer.music.load("assets/menu/music.mp3")
            pygame.mixer.music.play(-1)
            game_state = "select_mode" if outcome == "menu" else "char_select"
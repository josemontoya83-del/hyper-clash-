"""
Ejecuta esto UNA VEZ en tu proyecto y te dice el tamaño real de cada sprite.
python detect_sprites.py
"""
import pygame
import os

pygame.init()
pygame.display.set_mode((1,1), pygame.NOFRAME)

chars = {
    "sam":     {"folder": "assets/chars/sam",     "files": ["IDLE.png","RUN.png","JUMP.png","WALK.png","ATTACK 1.png","ATTACK 2.png","ATTACK 3.png","HURT.png","DEATH.png"]},
    "samurai": {"folder": "assets/chars/samurai", "files": ["IDLE.png","RUN.png","ATTACK 1.png","HURT.png"]},
    "Kobold":  {"folder": "assets/chars/Kobold",  "files": ["IDLE.png","RUN.png","ATTACK 1.png"]},
    "blind":   {"folder": "assets/chars/blind",   "files": ["1 - Idle.png","2 - Run.png","10 - attack 1.png"]},
}

for char, data in chars.items():
    print(f"\n{'='*40}")
    print(f"  {char.upper()}")
    print(f"{'='*40}")
    for fname in data["files"]:
        path = os.path.join(data["folder"], fname)
        try:
            img = pygame.image.load(path)
            w, h = img.get_size()
            # Adivinar frames comunes
            for fw in [32,48,64,80,96,128,192,240,256]:
                if w % fw == 0 and fw <= w:
                    frames = w // fw
                    print(f"  {fname:25s}  total={w}x{h}  -> frame_w={fw}  frames={frames}")
                    break
            else:
                print(f"  {fname:25s}  total={w}x{h}  -> frame_w=??? (no divisible exactamente)")
        except Exception as e:
            print(f"  {fname:25s}  ERROR: {e}")

pygame.quit()

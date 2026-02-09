import os
import json
import time
import pygame

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FACES_DIR = os.path.join(BASE_DIR, "assets", "faces")
STATE_FILE = os.path.join(BASE_DIR, "runtime", "state.json")

DEFAULT_STATE = "idle"
FPS = 30

STATE_TO_FILE = {
    "idle": "idle.png",
    "listening": "listening.png",
    "thinking": "thinking.png",
    "speaking": "speaking.png",
    "error": "error.png",
    "sleep": "sleep.png",
}

def read_state():
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            return json.load(f).get("state", DEFAULT_STATE)
    except Exception:
        return DEFAULT_STATE

def load_face(screen, state):
    fname = STATE_TO_FILE.get(state, STATE_TO_FILE.get(DEFAULT_STATE))
    path = os.path.join(FACES_DIR, fname)
    if not os.path.exists(path):
        return None
    img = pygame.image.load(path)
    # escala pra caber certinho na resolução atual da tela
    img = pygame.transform.smoothscale(img, screen.get_size())
    return img

def main():
    pygame.init()

    # FULLSCREEN real
    screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    pygame.mouse.set_visible(False)
    clock = pygame.time.Clock()

    last_state = None
    current_img = None

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return

        state = read_state()
        if state != last_state:
            img = load_face(screen, state)
            if img:
                current_img = img
            last_state = state

        if current_img:
            screen.blit(current_img, (0, 0))
        pygame.display.flip()
        clock.tick(FPS)

if __name__ == "__main__":
    main()


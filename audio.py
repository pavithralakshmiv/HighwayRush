
import math
import os
import random
from array import array
import pygame

FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "sounds")


class Audio:
    def __init__(self, data):
        self.data, self.sounds = data, {}
        if not pygame.mixer.get_init():
            return
        self.rate, _, self.channels = pygame.mixer.get_init()
        notes = [110, 110, 165, 147, 131, 131, 196, 165]
        recipes = {
            "click": (0.06, lambda t: math.sin(t * 5500)),
            "coin": (0.15, lambda t: math.sin(t * (6200 if t < 0.05 else 8300))),
            "nitro": (0.5, lambda t: random.uniform(-1, 1) * (1 - t * 2)),
            "crash": (0.6, lambda t: random.uniform(-1, 1) * (1 - t / 0.6) ** 2),
            "engine": (0.5, lambda t: math.sin(t * 440) * 0.6 + math.sin(t * 880) * 0.3),
            "music": (3.2, lambda t: math.sin(math.tau * notes[int(t / 0.4) % 8] * t)
                      * (1 - (t % 0.4) / 0.4)),
        }
        for name, (length, wave) in recipes.items():
            try:
                self.sounds[name] = self.load(name) or self.make(length, wave)
            except (pygame.error, ValueError):
                pass
        for name in ("music", "engine"):
            if name in self.sounds:
                self.sounds[name].set_volume(0)
                self.sounds[name].play(-1)

    def load(self, name):
        for ext in (".ogg", ".wav"):
            path = os.path.join(FOLDER, name + ext)
            if os.path.exists(path):
                try:
                    return pygame.mixer.Sound(path)
                except pygame.error:
                    pass
        return None

    def make(self, length, wave):
        samples = array("h")
        for i in range(int(self.rate * length)):
            value = int(wave(i / self.rate) * 9000)
            samples.extend([value] * self.channels)
        return pygame.mixer.Sound(buffer=samples.tobytes())

    def play(self, name):
        if name in self.sounds:
            self.sounds[name].set_volume(self.data["sfx"])
            self.sounds[name].play()

    def update(self, speed):
        """Set music volume and engine loudness (speed 0 means silent)."""
        if "music" in self.sounds:
            self.sounds["music"].set_volume(self.data["music"] * 0.5)
        if "engine" in self.sounds:
            level = 0.15 + speed / 600 if speed else 0
            self.sounds["engine"].set_volume(self.data["sfx"] * level)

"""Highway Rush: run with  python main.py"""
import sys
import pygame
import art
import save_manager
from audio import Audio
from game import Race
from settings import *


class App:
    def __init__(self):
        pygame.mixer.pre_init(22050, -16, 1, 512)
        pygame.init()
        self.screen = pygame.display.set_mode((W, H), pygame.SCALED | pygame.RESIZABLE)
        pygame.display.set_caption("Highway Rush")
        self.clock = pygame.time.Clock()
        self.data = save_manager.load()
        self.audio = Audio(self.data)
        self.state, self.back, self.race = "menu", "menu", None
        self.car = self.data["selected"]
        self.fade, self.scroll, self.running = 255, 0, True
        self.buttons, self.note = [], ""

    def go(self, state):
        self.state, self.fade, self.note = state, 180, ""
        self.buttons = []

    def button(self, label, x, y, action, width=260):
        rect = (x - width // 2, y, width, 46)
        art.button(self.screen, label, rect)
        self.buttons.append((pygame.Rect(rect), action))

    def start(self, mode=None, mission=None):
        mode = mode or self.data["mode"]
        if mode == "Challenge" and not mission:
            return self.go("missions")
        self.data["mode"] = mode
        self.race = Race(self.data, self.audio, mode, mission)
        self.go("race")

    def leave(self, then):
        """Bank the current race, save, then run the next action."""
        self.race.finish()
        save_manager.save(self.data)
        then()

    def settings(self, back):
        self.back = back
        self.go("settings")

    def change(self, key):
        if key == "env":
            self.data[key] = (self.data[key] + 1) % len(ENVS)
        else:
            self.data[key] = 0 if self.data[key] >= 0.99 else round(self.data[key] + 0.2, 1)
        save_manager.save(self.data)

    def buy(self, price):
        if self.car not in self.data["owned"]:
            if self.data["coins"] < price:
                self.note = "Not enough coins"
                return
            self.data["coins"] -= price
            self.data["owned"].append(self.car)
        self.data["selected"] = self.car
        save_manager.save(self.data)

    def upgrade(self, part):
        up = self.data["upgrades"].setdefault(str(self.car), {})
        level = up.get(part, 0)
        price = 150 * (level + 1)
        if level >= 3:
            self.note = "Already at maximum level"
        elif self.data["coins"] < price:
            self.note = "Not enough coins"
        else:
            self.data["coins"] -= price
            up[part] = level + 1
            save_manager.save(self.data)

    def browse(self, step):
        self.car = (self.car + step) % len(CARS)
        self.note = ""

    # ---------- screens ----------
    def draw_menu(self):
        for i, lane in enumerate((0, 2, 3)):
            image = art.car_image(CARS[i + 1][6])
            y = (self.scroll * (0.4 + i * 0.2) + i * 290) % 900 - 100
            self.screen.blit(image, (ROAD_X + lane * LANE_W + 18, y))
        art.panel(self.screen, (270, 30, 360, 640))
        art.text(self.screen, "HIGHWAY RUSH", 62, (450, 85), YELLOW)
        items = [("PLAY", self.start), ("CAR GARAGE", lambda: self.go("garage")),
                 ("GAME MODES", lambda: self.go("modes")),
                 ("MISSIONS", lambda: self.go("missions")),
                 ("HIGH SCORES", lambda: self.go("scores")),
                 ("SETTINGS", lambda: self.settings("menu")), ("EXIT GAME", self.quit)]
        for i, (label, action) in enumerate(items):
            self.button(label, 450, 140 + i * 70, action)

    def title(self, name):
        art.panel(self.screen, (170, 20, 560, 660), 230)
        art.text(self.screen, name, 54, (450, 65), YELLOW)

    def draw_modes(self):
        self.title("GAME MODES")
        for i, mode in enumerate(("Endless", "Time Trial", "Challenge")):
            self.button(mode, 450, 170 + i * 90, lambda m=mode: self.start(m), 320)
        self.button("BACK", 450, 610, lambda: self.go("menu"))

    def draw_missions(self):
        self.title("MISSIONS")
        for i, mission in enumerate(MISSIONS):
            done = "DONE" if mission[0] in self.data["completed"] else f"+{mission[4]} coins"
            self.button(f"{mission[1]}  ({done})", 450, 120 + i * 70,
                        lambda m=mission: self.start("Challenge", m), 500)
        self.button("BACK", 450, 610, lambda: self.go("menu"))

    def draw_scores(self):
        self.title("HIGH SCORES")
        for i, score in enumerate(self.data["scores"]):
            art.text(self.screen, f"{i + 1}.   {score}", 40, (450, 150 + i * 50))
        art.text(self.screen, f"Best score: {self.data['high_score']}", 36, (450, 450), CYAN)
        art.text(self.screen, f"Best distance: {self.data['best_distance']:.2f} km",
                 36, (450, 495), CYAN)
        self.button("BACK", 450, 610, lambda: self.go("menu"))

    def draw_settings(self):
        self.title("SETTINGS")
        d = self.data
        rows = [(f"Music volume: {d['music']:.0%}", "music"),
                (f"Sound volume: {d['sfx']:.0%}", "sfx"),
                (ENVS[d["env"]][0], "env")]
        for i, (label, key) in enumerate(rows):
            self.button(label, 450, 160 + i * 80, lambda k=key: self.change(k), 340)
        self.button("Toggle fullscreen", 450, 400, pygame.display.toggle_fullscreen, 340)
        self.button("BACK", 450, 610, lambda: self.go(self.back))

    def draw_garage(self):
        self.title("CAR GARAGE")
        name, top, accel, grip, cap, price, color = CARS[self.car]
        up = self.data["upgrades"].get(str(self.car), {})
        owned = self.car in self.data["owned"]
        art.text(self.screen, f"Coins: {self.data['coins']}", 32, (450, 105), CYAN)
        art.text(self.screen, name, 44, (450, 145))
        pygame.draw.ellipse(self.screen, (70, 75, 110), (365, 310, 170, 45))
        image = pygame.transform.rotozoom(art.car_image(color), 0, 1.6)
        self.screen.blit(image, image.get_rect(center=(450, 250)))
        self.button("<", 250, 225, lambda: self.browse(-1), 60)
        self.button(">", 650, 225, lambda: self.browse(1), 60)
        specs = (f"Speed {top + 15 * up.get('speed', 0)}   Accel {accel}   "
                 f"Handling {grip + 35 * up.get('handling', 0)}   "
                 f"Nitro {cap + 20 * up.get('nitro', 0)}")
        art.text(self.screen, specs, 28, (450, 375))
        status = "SELECTED" if self.car == self.data["selected"] else (
            "UNLOCKED - SELECT" if owned else f"LOCKED - BUY ({price})")
        self.button(status, 450, 400, lambda: self.buy(price), 340)
        if owned:
            for i, part in enumerate(("speed", "handling", "nitro")):
                level = up.get(part, 0)
                cost = "MAX" if level >= 3 else f"{150 * (level + 1)} coins"
                self.button(f"Upgrade {part} {level}/3 - {cost}", 450, 460 + i * 50,
                            lambda p=part: self.upgrade(p), 380)
        art.text(self.screen, self.note, 30, (450, 650), RED)
        self.button("BACK", 450, 610, lambda: self.go("menu"))

    def draw_race(self):
        self.race.draw(self.screen)
        self.button("PAUSE (Esc)", 800, 12, lambda: self.go("pause"), 170)

    def draw_pause(self):
        self.race.draw(self.screen)
        self.title("PAUSED")
        race = self.race
        items = [("RESUME", lambda: self.go("race")),
                 ("RESTART", lambda: self.leave(lambda: self.start(race.mode, race.mission))),
                 ("SETTINGS", lambda: self.settings("pause")),
                 ("MAIN MENU", lambda: self.leave(lambda: self.go("menu")))]
        for i, (label, action) in enumerate(items):
            self.button(label, 450, 160 + i * 80, action)

    def draw_over(self):
        r = self.race
        self.title(r.result)
        rows = [f"Final score: {r.score}", f"Distance: {r.distance:.2f} km",
                f"Coins earned: {r.earned}", f"Vehicles overtaken: {r.stats['overtaken']}",
                f"Best score: {self.data['high_score']}"]
        for i, row in enumerate(rows):
            art.text(self.screen, row, 38, (450, 160 + i * 52))
        self.button("RESTART", 450, 470, lambda: self.start(r.mode, r.mission))
        self.button("MAIN MENU", 450, 540, lambda: self.go("menu"))

    def quit(self):
        self.running = False

    def run(self):
        overlay = pygame.Surface((W, H))
        while self.running:
            dt = min(self.clock.tick(FPS) / 1000, 0.05)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.quit()
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    target = {"race": "pause", "pause": "race", "over": "menu",
                              "settings": self.back}.get(self.state, "menu")
                    self.go(target)
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    for rect, action in self.buttons:
                        if rect.collidepoint(event.pos):
                            self.audio.play("click")
                            action()
                            self.buttons = []
                            break
                elif event.type == pygame.WINDOWFOCUSLOST and self.state == "race":
                    self.go("pause")
            if self.state == "race":
                self.race.update(dt)
                if self.race.over:
                    save_manager.save(self.data)
                    self.go("over")
            self.audio.update(self.race.speed if self.state == "race" else 0)
            self.scroll += 250 * dt
            self.buttons = []
            if self.state not in ("race", "pause"):
                art.road(self.screen, self.data["env"], self.scroll)
            getattr(self, "draw_" + self.state)()
            if self.fade > 0:
                overlay.set_alpha(int(self.fade))
                self.screen.blit(overlay, (0, 0))
                self.fade -= 600 * dt
            pygame.display.flip()
        if self.race:
            self.race.finish()
        save_manager.save(self.data)
        pygame.quit()


if __name__ == "__main__":
    App().run()
    sys.exit()

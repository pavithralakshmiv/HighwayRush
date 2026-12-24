
import random
import pygame
import art
from settings import *

PLAYER_Y = 560
TYPES = {"Sedan": 25, "SUV": 30, "Sports": 25, "Truck": 40, "Bus": 45}  # damage


class Race:
    def __init__(self, data, audio, mode, mission=None):
        self.data, self.audio, self.mode, self.mission = data, audio, mode, mission
        index = data["selected"]
        _, top, self.accel, grip, cap, _, self.color = CARS[index]
        up = data["upgrades"].get(str(index), {})
        self.top = top + 15 * up.get("speed", 0)
        self.grip = grip + 35 * up.get("handling", 0)
        self.cap = cap + 20 * up.get("nitro", 0)
        self.nitro = self.cap
        self.x, self.vx, self.speed = 500.0, 0.0, 80.0
        self.traffic, self.coins, self.particles = [], [], []
        self.stats = dict(overtaken=0, clean_km=0.0, pickups=0, time=0.0,
                          speed=0.0, nitro_uses=0)
        self.distance = self.scroll = self.damage = self.bonus = 0.0
        self.earned = self.km = 0
        self.spawn = self.coin_timer = 1.0
        self.shake = self.safe = self.cooldown = self.message_time = 0.0
        self.boost = self.over = self.banked = False
        self.crash_time = None
        self.message, self.result = "", "GAME OVER"
        self.clock = 60.0

    @property
    def score(self):
        return int(self.distance * 1000 + self.bonus)

    def reward(self, coins, points, message):
        self.earned += coins
        self.bonus += points
        self.message, self.message_time = message, 1.2

    def emit(self, x, y, color, count, spread=60, fall=200):
        for _ in range(count):
            self.particles.append([x, y, random.uniform(-spread, spread),
                                   random.uniform(fall / 2, fall), 0.6, color])

    def update(self, dt):
        keys = pygame.key.get_pressed()
        self.message_time -= dt
        self.shake = max(0, self.shake - dt * 30)
        for p in self.particles:
            p[0] += p[2] * dt
            p[1] += p[3] * dt
            p[4] -= dt
        self.particles = [p for p in self.particles if p[4] > 0][-300:]
        if self.crash_time is not None:  # crash animation
            self.crash_time -= dt
            self.emit(self.x, PLAYER_Y, (110, 110, 110), 3, 90, -120)
            self.emit(self.x, PLAYER_Y, (255, 130, 30), 2, 150, 150)
            if self.crash_time <= 0:
                self.finish(True)
            return

        self.safe -= dt
        self.cooldown -= dt
        wants = keys[pygame.K_SPACE] and self.cooldown <= 0 and self.nitro > 0
        if wants and not self.boost:
            self.stats["nitro_uses"] += 1
            self.audio.play("nitro")
        self.boost = wants
        if self.boost:
            self.nitro = max(0, self.nitro - 32 * dt)
            if self.nitro == 0:
                self.cooldown = 2
            self.speed = min(self.top + 60, self.speed + 140 * dt)
            self.emit(self.x, PLAYER_Y + 50, CYAN, 3, 40, 350)
        else:
            self.nitro = min(self.cap, self.nitro + 3 * dt)
            if keys[pygame.K_UP] or keys[pygame.K_w]:
                if self.speed < self.top:
                    self.speed = min(self.top, self.speed + self.accel * dt)
            elif self.speed > 80:
                self.speed -= 20 * dt
            else:
                self.speed = min(80, self.speed + 30 * dt)
            if self.speed > self.top:
                self.speed -= 60 * dt
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.speed = max(40, self.speed - 160 * dt)
        steer = ((keys[pygame.K_RIGHT] or keys[pygame.K_d])
                 - (keys[pygame.K_LEFT] or keys[pygame.K_a]))
        self.vx += (steer * self.grip - self.vx) * min(1, 10 * dt)
        self.x = max(ROAD_X + 28, min(ROAD_X + LANES * LANE_W - 28, self.x + self.vx * dt))

        km = self.speed * dt / 3600
        self.distance += km
        self.scroll += self.speed * 3 * dt
        self.stats["time"] += dt
        self.stats["clean_km"] += km
        self.stats["speed"] = max(self.stats["speed"], self.speed)
        if int(self.distance) > self.km:
            self.km = int(self.distance)
            self.reward(10, 200, f"{self.km} KM!  +10 coins")
            if self.mode == "Time Trial":
                self.clock += 15
                self.message = f"{self.km} KM!  +15 seconds"
        if self.damage >= 50:  # smoke from a damaged car
            self.emit(self.x, PLAYER_Y - 30, (130, 130, 130), 1, 30, 180)
        self.update_traffic(dt)
        self.update_coins(dt)

        if self.mode == "Time Trial":
            self.clock -= dt
            if self.clock <= 0:
                self.result = "TIME UP"
                self.finish(True)
        if self.mission and self.stats[self.mission[2]] >= self.mission[3]:
            self.result = "MISSION COMPLETE"
            if self.mission[0] not in self.data["completed"]:
                self.data["completed"].append(self.mission[0])
                self.earned += self.mission[4]
            self.finish(True)

    def update_traffic(self, dt):
        level = min(1, self.stats["time"] / 180)
        self.spawn -= dt
        if self.spawn <= 0:
            self.spawn = 1.1 - 0.6 * level
            busy = {c["lane"] for c in self.traffic if c["y"] < 180}
            free = [i for i in range(LANES) if i not in busy]
            if len(busy) < 2 and free and self.speed > 75:
                kind, lane = random.choice(list(TYPES)), random.choice(free)
                color = random.choice([(210, 60, 70), (230, 230, 235), (80, 170, 110),
                                       (240, 150, 40), (110, 110, 135)])
                self.traffic.append(dict(kind=kind, lane=lane, y=-220, passed=False,
                                         speed=random.uniform(50, 75 + 40 * level),
                                         image=art.car_image(color, kind)))
        mine = art.car_image(self.color).get_rect(center=(self.x, PLAYER_Y)).inflate(-18, -12)
        for car in self.traffic[:]:
            x = ROAD_X + car["lane"] * LANE_W + LANE_W // 2
            for other in self.traffic:  # follow the car ahead
                if other["lane"] == car["lane"] and 0 < car["y"] - other["y"] < 200:
                    car["speed"] = min(car["speed"], other["speed"])
            # traffic behind the player slows down instead of rear-ending
            if abs(x - self.x) < 70 and 90 < car["y"] - PLAYER_Y < 260:
                car["speed"] = min(car["speed"], self.speed)
            # break up walls that would block all four lanes
            near = [c for c in self.traffic if abs(c["y"] - car["y"]) < 280]
            if len({c["lane"] for c in near}) == LANES and car["y"] == min(c["y"] for c in near):
                car["speed"] += 60 * dt
            car["y"] += (self.speed - car["speed"]) * 3 * dt
            rect = car["image"].get_rect(center=(x, car["y"])).inflate(-18, -12)
            if self.safe <= 0 and mine.colliderect(rect):
                self.traffic.remove(car)
                self.hit(TYPES[car["kind"]])
                continue
            if not car["passed"] and rect.top > mine.bottom:
                car["passed"] = True
                self.stats["overtaken"] += 1
                gap = abs(x - self.x) - (mine.width + rect.width) / 2
                if gap < 30 and self.safe <= 0:
                    self.nitro = min(self.cap, self.nitro + 12)
                    self.reward(2, 100, "NEAR MISS!  +2 coins")
                else:
                    self.reward(1, 50, "OVERTAKE  +1 coin")
            if car["y"] > H + 200 or car["y"] < -450:
                self.traffic.remove(car)

    def hit(self, amount):
        self.damage = min(100, self.damage + amount)
        self.speed *= 0.4
        self.safe, self.shake = 1.5, 14
        self.stats["clean_km"] = 0
        self.audio.play("crash")
        self.emit(self.x, PLAYER_Y - 40, (255, 170, 50), 40, 220, 250)
        if self.damage >= 100:
            self.crash_time, self.boost = 1.5, False

    def update_coins(self, dt):
        self.coin_timer -= dt * self.speed / 150
        if self.coin_timer <= 0:
            self.coin_timer = 1.3
            x = ROAD_X + random.randrange(LANES) * LANE_W + LANE_W // 2
            self.coins += [[x, -30 - i * 45] for i in range(4)]
        for coin in self.coins[:]:
            coin[1] += self.speed * 3 * dt
            if abs(coin[0] - self.x) < 38 and abs(coin[1] - PLAYER_Y) < 55:
                self.coins.remove(coin)
                self.earned += 1
                self.stats["pickups"] += 1
                self.nitro = min(self.cap, self.nitro + 2)
                self.audio.play("coin")
            elif coin[1] > H + 30:
                self.coins.remove(coin)

    def finish(self, natural=False):
        """Bank the rewards exactly once (also used when quitting early)."""
        if self.banked:
            return
        self.banked = True
        self.over = natural
        d = self.data
        if natural and self.score > d["high_score"] > 0:
            self.earned += 50
        d["coins"] += self.earned
        d["high_score"] = max(d["high_score"], self.score)
        d["best_distance"] = max(d["best_distance"], round(self.distance, 2))
        d["scores"] = sorted(d["scores"] + [self.score], reverse=True)[:5]

    def draw(self, screen):
        view = pygame.Surface((W, H))
        art.road(view, self.data["env"], self.scroll)
        for x, y in self.coins:
            pygame.draw.circle(view, (190, 130, 0), (x, y), 14)
            pygame.draw.circle(view, YELLOW, (x, y), 11)
            pygame.draw.line(view, WHITE, (x - 3, y - 6), (x - 3, y + 6), 3)
        for car in self.traffic:
            x = ROAD_X + car["lane"] * LANE_W + LANE_W // 2
            view.blit(car["image"], car["image"].get_rect(center=(x, car["y"])))
        for x, y, _, _, life, color in self.particles:
            pygame.draw.circle(view, color, (x, y), max(1, int(life * 9)))
        if self.boost:
            x, y = self.x, PLAYER_Y + 45
            pygame.draw.polygon(view, CYAN, [(x - 16, y), (x + 16, y), (x, y + random.randint(40, 75))])
            for _ in range(14):
                sx, sy = random.randrange(W), random.randrange(H)
                pygame.draw.line(view, WHITE, (sx, sy), (sx, sy + 60), 2)
        if self.safe <= 0 or int(self.safe * 10) % 2:
            image = pygame.transform.rotate(art.car_image(self.color), -self.vx / 40)
            view.blit(image, image.get_rect(center=(self.x, PLAYER_Y)))
        s = int(self.shake)
        screen.blit(view, (random.randint(-s, s), random.randint(-s, s)))
        self.hud(screen)

    def hud(self, screen):
        art.panel(screen, (10, 10, 220, 250))
        lines = [self.mode.upper(), f"Speed  {self.speed:.0f} km/h",
                 f"Distance  {self.distance:.2f} km", f"Score  {self.score}",
                 f"Coins  {self.earned}"]
        if self.mode == "Time Trial":
            lines.append(f"Time left  {max(0, self.clock):.0f} s")
        for i, line in enumerate(lines):
            art.text(screen, line, 28, (22, 20 + i * 28), center=False)
        for i, (name, part, color) in enumerate((("NITRO", self.nitro / self.cap, CYAN),
                                                 ("DAMAGE", self.damage / 100, RED))):
            y = 198 + i * 28
            art.text(screen, name, 22, (22, y), center=False)
            pygame.draw.rect(screen, (60, 60, 80), (95, y, 120, 14))
            pygame.draw.rect(screen, color, (95, y, int(120 * part), 14))
        art.panel(screen, (250, 10, 400, 36))
        goal = f"Next goal: reach {self.km + 1} km"
        if self.mission:
            goal = (f"{self.mission[1]}: {self.stats[self.mission[2]]:.1f}"
                    f" / {self.mission[3]}")
        art.text(screen, goal, 24, (450, 28))
        if self.message_time > 0:
            art.text(screen, self.message, 38, (450, 90), YELLOW)

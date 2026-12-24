"""Drawing helpers: text, buttons, cars, road and scenery."""
import pygame
from settings import *

_fonts, _cars, _hover = {}, {}, {}


def text(screen, msg, size, pos, color=WHITE, center=True):
    if size not in _fonts:
        _fonts[size] = pygame.font.Font(None, size)
    img = _fonts[size].render(str(msg), True, color)
    rect = img.get_rect(center=pos) if center else img.get_rect(topleft=pos)
    screen.blit(_fonts[size].render(str(msg), True, (0, 0, 0)), rect.move(2, 2))
    screen.blit(img, rect)


def panel(screen, rect, alpha=200):
    surface = pygame.Surface(rect[2:], pygame.SRCALPHA)
    pygame.draw.rect(surface, (*DARK, alpha), surface.get_rect(), border_radius=14)
    screen.blit(surface, rect[:2])


def button(screen, label, rect):
    rect = pygame.Rect(rect)
    target = 1 if rect.collidepoint(pygame.mouse.get_pos()) else 0
    glow = _hover.get((label, rect.topleft), 0)
    glow += (target - glow) * 0.25
    _hover[(label, rect.topleft)] = glow
    big = rect.inflate(glow * 12, glow * 4)
    color = [int(a + (b - a) * glow) for a, b in zip((38, 44, 74), (225, 60, 110))]
    pygame.draw.rect(screen, (8, 8, 18), big.move(0, 4), border_radius=12)
    pygame.draw.rect(screen, color, big, border_radius=12)
    pygame.draw.rect(screen, CYAN, big, 2, border_radius=12)
    text(screen, label, 28, big.center)


def car_image(color, kind="Sports"):
    key = (color, kind)
    if key not in _cars:
        w, h = {"Truck": (62, 150), "Bus": (64, 170), "SUV": (58, 104),
                "Sedan": (52, 98)}.get(kind, (52, 96))
        s = pygame.Surface((w + 12, h + 8), pygame.SRCALPHA)
        pygame.draw.rect(s, (0, 0, 0, 80), (10, 8, w, h), border_radius=18)
        for x in (1, w - 1):
            for y in (14, h - 34):
                pygame.draw.rect(s, (15, 15, 18), (x, y, 12, 24), border_radius=4)
        pygame.draw.rect(s, color, (6, 2, w, h), border_radius=18)
        light = [min(255, c + 60) for c in color]
        pygame.draw.rect(s, light, (12, 8, 7, h - 16), border_radius=4)
        glass = (35, 55, 80)
        if kind == "Truck":
            pygame.draw.rect(s, glass, (12, 12, w - 12, 18), border_radius=5)
            pygame.draw.rect(s, (215, 215, 220), (8, 44, w - 4, h - 48), border_radius=4)
        elif kind == "Bus":
            pygame.draw.rect(s, glass, (12, 10, w - 12, 20), border_radius=5)
            for y in range(40, h - 20, 26):
                pygame.draw.rect(s, glass, (10, y, w - 8, 16), border_radius=4)
        else:
            pygame.draw.polygon(s, glass, [(14, 26), (w - 2, 26), (w - 6, 44), (18, 44)])
            pygame.draw.rect(s, glass, (16, h - 30, w - 20, 14), border_radius=5)
            if kind == "Sports":
                pygame.draw.rect(s, (25, 25, 30), (8, h - 8, w - 4, 7))
        for x in (12, w - 10):
            pygame.draw.ellipse(s, (255, 250, 190), (x, 3, 10, 7))
            pygame.draw.rect(s, RED, (x, h - 4, 10, 5))
        _cars[key] = s
    return _cars[key]


def road(screen, env, scroll):
    _, ground, tar, decor = ENVS[env]
    screen.fill(ground)
    pygame.draw.rect(screen, (170, 170, 175), (ROAD_X - 18, 0, LANES * LANE_W + 36, H))
    pygame.draw.rect(screen, tar, (ROAD_X, 0, LANES * LANE_W, H))
    for y in range(int(scroll % 80) - 80, H, 80):
        for lane in range(1, LANES):
            pygame.draw.rect(screen, WHITE, (ROAD_X + lane * LANE_W - 3, y, 6, 42))
        for x in (ROAD_X - 14, ROAD_X + LANES * LANE_W + 4):
            pygame.draw.rect(screen, RED, (x, y, 10, 40))
    for i, y in enumerate(range(int(scroll % 200) - 200, H, 200)):
        for x in (110, 790):
            x += 30 if i % 2 else -30
            if decor == "tree":
                pygame.draw.circle(screen, (35, 90, 45), (x + 8, y + 10), 38)
                pygame.draw.circle(screen, (45, 125, 55), (x, y), 36)
                pygame.draw.circle(screen, (90, 175, 80), (x - 10, y - 10), 14)
            elif decor == "building":
                pygame.draw.rect(screen, (35, 40, 72), (x - 45, y - 60, 90, 130))
                for wx in range(x - 34, x + 30, 24):
                    for wy in range(y - 48, y + 55, 26):
                        pygame.draw.rect(screen, YELLOW, (wx, wy, 11, 13))
                pygame.draw.circle(screen, (255, 235, 160), (ROAD_X - 30 if x < 450 else 680, y), 9)
            else:
                green = (50, 125, 70)
                pygame.draw.rect(screen, green, (x - 9, y - 40, 18, 85), border_radius=9)
                for side in (-30, 18):
                    pygame.draw.rect(screen, green, (x + side, y - 24, 12, 36), border_radius=6)
                pygame.draw.rect(screen, green, (x - 26, y + 4, 52, 11), border_radius=5)

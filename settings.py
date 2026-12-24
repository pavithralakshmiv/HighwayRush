"""Game constants. Change these to tune the game."""
W, H, FPS = 900, 700, 60
ROAD_X, LANE_W, LANES = 250, 100, 4
WHITE, YELLOW, CYAN = (245, 245, 250), (255, 205, 50), (50, 220, 255)
RED, GREEN, DARK = (240, 70, 80), (70, 220, 120), (18, 20, 34)

# name, top speed (km/h), acceleration, handling, nitro capacity, price, color
CARS = [
    ("Starter Car", 200, 55, 300, 100, 0, (60, 140, 255)),
    ("Muscle Car", 230, 75, 280, 110, 500, (230, 80, 40)),
    ("Supercar", 260, 85, 350, 120, 1200, (250, 200, 30)),
    ("Drift King", 245, 80, 460, 130, 2000, (170, 80, 240)),
    ("Hypercar", 300, 110, 420, 160, 4000, (30, 220, 180)),
]
# id, description, race statistic, target, coin reward
MISSIONS = [
    ("pass", "Overtake 20 vehicles", "overtaken", 20, 150),
    ("clean", "Travel 5 km without crashing", "clean_km", 5, 250),
    ("coins", "Collect 100 coins", "pickups", 100, 300),
    ("time", "Survive for 3 minutes", "time", 180, 250),
    ("speed", "Reach 240 km/h", "speed", 240, 150),
    ("nitro", "Use nitro 5 times", "nitro_uses", 5, 100),
]
# name, ground, road, decoration
ENVS = [
    ("Sunny Highway", (72, 160, 75), (72, 74, 82), "tree"),
    ("Night Highway", (14, 18, 40), (38, 40, 52), "building"),
    ("Desert Highway", (214, 170, 100), (96, 82, 74), "cactus"),
]

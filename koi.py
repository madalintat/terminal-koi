#!/usr/bin/env python3
"""
Terminal Koi Pond - A relaxing lofi terminal visualization with emergent AI
"""

import curses
import math
import random
import time
import argparse
from dataclasses import dataclass, field
from typing import List, Tuple


@dataclass
class FoodSpot:
    """Temporary food location that attracts koi"""
    x: float
    y: float
    lifetime: float
    strength: float = 1.0


@dataclass
class Koi:
    """A koi fish with advanced emergent behavior"""
    x: float
    y: float
    angle: float
    speed: float
    color_pair: int
    size: int
    phase: float
    target_angle: float
    turn_rate: float = 0.05
    energy: float = 1.0
    resting: bool = False
    rest_timer: float = 0.0
    feeding: bool = False

    def update(self, width: int, height: int, delta_time: float, water_start_y: int,
               neighbors: List['Koi'], lilypads: List['LilyPad'], food_spots: List['FoodSpot'],
               time_of_day: float):
        """Advanced AI with multiple emergent behaviors"""

        # Energy management
        self.energy -= delta_time * 0.01
        if self.energy < 0.3 and not self.resting:
            self.resting = True
            self.rest_timer = random.uniform(3, 6)

        if self.resting:
            self.rest_timer -= delta_time
            if self.rest_timer <= 0:
                self.resting = False
                self.energy = min(1.0, self.energy + 0.5)

        # Circadian rhythm - slower at "night" (based on time_of_day cycle)
        time_factor = 0.5 + 0.5 * math.sin(time_of_day)  # 0.0 to 1.0
        current_speed = self.speed * (0.4 + 0.6 * time_factor)

        if self.resting:
            current_speed *= 0.2

        # Behavior forces
        separation = [0.0, 0.0]
        alignment = [0.0, 0.0]
        cohesion = [0.0, 0.0]
        lily_attraction = [0.0, 0.0]
        food_attraction = [0.0, 0.0]

        neighbor_count = 0
        center_x, center_y = 0.0, 0.0

        # Flocking behavior
        for other in neighbors:
            if other is self:
                continue
            dx = other.x - self.x
            dy = other.y - self.y
            dist = math.sqrt(dx*dx + dy*dy)

            # Separation: avoid crowding
            if dist < 15 and dist > 0:
                separation[0] -= dx / dist * 1.5
                separation[1] -= dy / dist * 1.5

            # Alignment & Cohesion
            if dist < 40:
                neighbor_count += 1
                alignment[0] += math.cos(other.angle)
                alignment[1] += math.sin(other.angle)
                center_x += other.x
                center_y += other.y

        # Lily pad attraction (shade seeking when tired)
        if self.energy < 0.6 and lilypads:
            nearest_lily = min(lilypads, key=lambda l: math.sqrt((l.x - self.x)**2 + (l.y - self.y)**2))
            dx = nearest_lily.x - self.x
            dy = nearest_lily.y - self.y
            dist = math.sqrt(dx*dx + dy*dy)
            if dist > 0 and dist < 50:
                lily_attraction[0] = dx / dist * (1.0 - self.energy)
                lily_attraction[1] = dy / dist * (1.0 - self.energy)

        # Food seeking behavior
        self.feeding = False
        if food_spots and self.energy < 0.8:
            for food in food_spots:
                dx = food.x - self.x
                dy = food.y - self.y
                dist = math.sqrt(dx*dx + dy*dy)

                if dist < 60:
                    attraction_strength = food.strength / max(dist, 1.0)
                    food_attraction[0] += dx * attraction_strength * 0.3
                    food_attraction[1] += dy * attraction_strength * 0.3

                    if dist < 5:
                        self.feeding = True
                        self.energy = min(1.0, self.energy + delta_time * 0.3)

        # Combine all forces
        total_fx = 0.0
        total_fy = 0.0

        if neighbor_count > 0:
            center_x /= neighbor_count
            center_y /= neighbor_count
            cohesion[0] = center_x - self.x
            cohesion[1] = center_y - self.y

            total_fx += separation[0] * 2.5 + alignment[0] * 0.6 + cohesion[0] * 0.12
            total_fy += separation[1] * 2.5 + alignment[1] * 0.6 + cohesion[1] * 0.12

        total_fx += lily_attraction[0] * 0.8 + food_attraction[0] * 1.5
        total_fy += lily_attraction[1] * 0.8 + food_attraction[1] * 1.5

        # Update target angle based on forces
        if abs(total_fx) > 0.15 or abs(total_fy) > 0.15:
            self.target_angle = math.atan2(total_fy, total_fx)

        # Smooth turning
        angle_diff = self.target_angle - self.angle
        while angle_diff > math.pi:
            angle_diff -= 2 * math.pi
        while angle_diff < -math.pi:
            angle_diff += 2 * math.pi
        self.angle += angle_diff * self.turn_rate

        # Movement
        self.x += math.cos(self.angle) * current_speed * delta_time
        self.y += math.sin(self.angle) * current_speed * delta_time

        # Boundary avoidance with softer turning
        margin = 8
        if self.x < margin:
            self.target_angle = 0 + random.uniform(-0.3, 0.3)
            self.x = margin
        elif self.x > width - margin:
            self.target_angle = math.pi + random.uniform(-0.3, 0.3)
            self.x = width - margin

        if self.y < water_start_y + margin:
            self.target_angle = math.pi/2 + random.uniform(-0.3, 0.3)
            self.y = water_start_y + margin
        elif self.y > height - margin:
            self.target_angle = -math.pi/2 + random.uniform(-0.3, 0.3)
            self.y = height - margin

        # Occasional exploration
        if not self.feeding and random.random() < 0.002:
            self.target_angle += random.uniform(-math.pi/2, math.pi/2)

        self.phase += current_speed * delta_time * 2.5


@dataclass
class Ripple:
    """Water ripple effect"""
    x: float
    y: float
    radius: float
    max_radius: float
    lifetime: float

    def update(self, delta_time: float) -> bool:
        self.radius += delta_time * 12
        self.lifetime -= delta_time
        return self.lifetime > 0 and self.radius < self.max_radius


@dataclass
class LilyPad:
    """Floating lily pad"""
    x: float
    y: float
    sway_phase: float
    sway_speed: float

    def update(self, delta_time: float):
        self.sway_phase += delta_time * self.sway_speed


@dataclass
class Dragonfly:
    """Dragonfly with ecosystem awareness"""
    x: float
    y: float
    target_x: float
    target_y: float
    speed: float
    wing_phase: float
    resting: bool = False
    rest_timer: float = 0

    def update(self, width: int, height: int, delta_time: float, water_start_y: int,
               koi_list: List[Koi], lilypads: List[LilyPad]):
        self.rest_timer -= delta_time

        # Flee from koi
        for koi in koi_list:
            dx = self.x - koi.x
            dy = self.y - koi.y
            dist = math.sqrt(dx*dx + dy*dy)
            if dist < 18:
                flee_angle = math.atan2(dy, dx)
                self.target_x = self.x + math.cos(flee_angle) * 25
                self.target_y = self.y + math.sin(flee_angle) * 25
                self.resting = False
                break

        # Land on lily pads
        if not self.resting and random.random() < 0.008 and lilypads:
            nearest = min(lilypads, key=lambda l: math.sqrt((l.x - self.x)**2 + (l.y - self.y)**2))
            if math.sqrt((nearest.x - self.x)**2 + (nearest.y - self.y)**2) < 30:
                self.target_x = nearest.x
                self.target_y = nearest.y
                self.resting = True
                self.rest_timer = random.uniform(2, 5)

        if self.resting and self.rest_timer <= 0:
            self.resting = False

        dx = self.target_x - self.x
        dy = self.target_y - self.y
        dist = math.sqrt(dx*dx + dy*dy)

        if dist < 2:
            self.target_x = random.uniform(10, width - 10)
            self.target_y = random.uniform(water_start_y + 8, height - 8)

        move_speed = self.speed * 0.3 if self.resting else self.speed
        if dist > 0:
            self.x += (dx / dist) * move_speed * delta_time
            self.y += (dy / dist) * move_speed * delta_time

        self.x = max(5, min(width - 5, self.x))
        self.y = max(water_start_y + 5, min(height - 5, self.y))
        self.wing_phase += delta_time * (8 if self.resting else 25)


@dataclass
class SakuraPetal:
    """Falling cherry blossom petal"""
    x: float
    y: float
    drift: float
    fall_speed: float
    phase: float

    def update(self, delta_time: float):
        self.phase += delta_time * 2
        self.x += math.sin(self.phase) * self.drift * delta_time
        self.y += self.fall_speed * delta_time


@dataclass
class Cloud:
    """Drifting cloud"""
    x: float
    y: float
    width: int
    speed: float


@dataclass
class Bird:
    """Flying bird"""
    x: float
    y: float
    speed: float
    wing_phase: float


@dataclass
class Building:
    """City building"""
    x: int
    width: int
    height: int
    windows: List[Tuple[int, int]]
    lights_blink_phase: List[float] = field(default_factory=list)


class KoiPond:
    """Main visualization with emergent life"""

    def __init__(self, stdscr, num_koi: int = 6, num_lilypads: int = 8, num_dragonflies: int = 2,
                 speed: float = 1.0, fps: int = 30, no_petals: bool = False,
                 no_birds: bool = False, no_clouds: bool = False):
        self.stdscr = stdscr
        self.running = True
        self.koi_list: List[Koi] = []
        self.ripples: List[Ripple] = []
        self.lilypads: List[LilyPad] = []
        self.dragonflies: List[Dragonfly] = []
        self.petals: List[SakuraPetal] = []
        self.clouds: List[Cloud] = []
        self.birds: List[Bird] = []
        self.buildings: List[Building] = []
        self.food_spots: List[FoodSpot] = []
        self.num_koi = num_koi
        self.num_lilypads = num_lilypads
        self.num_dragonflies = num_dragonflies
        self.speed_multiplier = speed
        self.fps = fps
        self.no_petals = no_petals
        self.no_birds = no_birds
        self.no_clouds = no_clouds
        self.time_of_day = 0.0

        curses.curs_set(0)
        stdscr.nodelay(True)
        stdscr.timeout(0)
        stdscr.scrollok(False)  # Disable scrolling
        curses.use_default_colors()

        # Color pairs
        if curses.has_colors():
            curses.init_pair(1, curses.COLOR_RED, -1)
            curses.init_pair(2, curses.COLOR_WHITE, -1)
            curses.init_pair(3, curses.COLOR_YELLOW, -1)
            curses.init_pair(4, 208 if curses.COLORS > 8 else curses.COLOR_YELLOW, -1)
            curses.init_pair(5, curses.COLOR_CYAN, -1)
            curses.init_pair(6, curses.COLOR_GREEN, -1)
            curses.init_pair(7, curses.COLOR_MAGENTA, -1)
            curses.init_pair(8, curses.COLOR_BLUE, -1)
            curses.init_pair(9, 240 if curses.COLORS > 8 else curses.COLOR_BLACK, -1)
            curses.init_pair(10, curses.COLOR_YELLOW, -1)
            curses.init_pair(11, 213 if curses.COLORS > 8 else curses.COLOR_MAGENTA, -1)  # Sakura pink

    def init_scene(self):
        """Initialize all scene elements"""
        height, width = self.stdscr.getmaxyx()
        water_start_y = int(height // 2.2)

        # Buildings
        random.seed(42)
        x = 0
        city_height = height // 6
        while x < width:
            bw = random.randint(7, 15)
            bh = random.randint(city_height // 2, city_height)
            windows = []
            blink_phases = []

            for wy in range(3, bh, 3):
                for wx in range(1, bw, 3):
                    if random.random() > 0.35:
                        windows.append((wx, wy))
                        blink_phases.append(random.uniform(0, 2 * math.pi))

            self.buildings.append(Building(x, bw, bh, windows, blink_phases))
            x += bw + random.randint(2, 5)
        random.seed()

        # Koi
        for _ in range(self.num_koi):
            self.koi_list.append(Koi(
                x=random.uniform(15, width - 15),
                y=random.uniform(water_start_y + 10, height - 10),
                angle=random.uniform(0, 2 * math.pi),
                speed=random.uniform(10, 18),
                color_pair=random.randint(1, 4),
                size=random.randint(2, 4),
                phase=random.uniform(0, 2 * math.pi),
                target_angle=random.uniform(0, 2 * math.pi)
            ))

        # Lily pads
        for _ in range(self.num_lilypads):
            self.lilypads.append(LilyPad(
                x=random.uniform(10, width - 10),
                y=random.uniform(water_start_y + 8, height - 8),
                sway_phase=random.uniform(0, 2 * math.pi),
                sway_speed=random.uniform(0.3, 1.0)
            ))

        # Dragonflies
        for _ in range(self.num_dragonflies):
            self.dragonflies.append(Dragonfly(
                x=random.uniform(20, width - 20),
                y=random.uniform(water_start_y + 10, height - 10),
                target_x=width / 2,
                target_y=height / 2,
                speed=25,
                wing_phase=0
            ))

        # Clouds - fewer and slower
        for _ in range(3):
            self.clouds.append(Cloud(
                x=random.uniform(0, width),
                y=random.uniform(2, height // 10),
                width=random.randint(6, 12),
                speed=random.uniform(1, 3)
            ))

    def draw_sky_and_mountains(self, width: int, height: int):
        """Draw background layers"""
        mountain_height = height // 6

        # Mountains
        for x in range(width):
            peak1 = int(mountain_height * 0.7 * (1 + math.sin(x * 0.035)) / 2)
            peak2 = int(mountain_height * 0.5 * (1 + math.sin(x * 0.055 + 1.5)) / 2)
            peak3 = int(mountain_height * 0.85 * (1 + math.sin(x * 0.022 + 3)) / 2)
            max_peak = max(peak1, peak2, peak3)

            for y in range(mountain_height):
                if y >= mountain_height - max_peak:
                    ratio = (y - (mountain_height - max_peak)) / max(max_peak, 1)
                    if ratio < 0.15:
                        char = '^' if x % 2 == 0 else '∧'
                    elif ratio < 0.45:
                        char = '/' if (x + y) % 2 == 0 else '\\'
                    else:
                        char = '▓' if x % 2 == 0 else '▒'
                    try:
                        self.stdscr.addstr(y, x, char, curses.color_pair(8) | curses.A_DIM)
                    except:
                        pass

    def draw_clouds(self, width: int, height: int, delta_time: float):
        """Draw drifting clouds"""
        for cloud in self.clouds:
            cloud.x += cloud.speed * delta_time
            if cloud.x > width + cloud.width:
                cloud.x = -cloud.width
                cloud.y = random.uniform(2, height // 8)

            cloud_chars = ['~', '≈', '∼']
            for i in range(cloud.width):
                cx = int(cloud.x + i)
                cy = int(cloud.y)
                if 0 <= cx < width and 0 <= cy < height:
                    try:
                        self.stdscr.addstr(cy, cx, random.choice(cloud_chars),
                                         curses.color_pair(2) | curses.A_DIM)
                    except:
                        pass

    def draw_cityscape(self, width: int, height: int, time_phase: float):
        """Draw traditional Japanese buildings"""
        city_start_y = height // 5

        for building in self.buildings:
            base_y = city_start_y + (city_start_y // 5 - building.height)

            # Draw traditional Japanese temple/house structure
            for y in range(building.height):
                for x in range(building.width):
                    bx = building.x + x
                    by = base_y + y

                    if bx >= width or by < 0 or by >= height:
                        continue

                    char = ' '
                    color = 9

                    # Tiered roof structure (pagoda style)
                    if y == 0:
                        # Top roof peak
                        if x == building.width // 2:
                            char = '^'
                        elif abs(x - building.width // 2) == 1:
                            char = '/'if x < building.width // 2 else '\\'
                    elif y == 1:
                        # Roof eaves
                        if x == 0:
                            char = '/'
                        elif x == building.width - 1:
                            char = '\\'
                        else:
                            char = '_'
                    elif y == 2:
                        # Roof edge decoration
                        if x == 0 or x == building.width - 1:
                            char = '|'
                        else:
                            char = '='
                    elif y >= 3 and y < building.height - 1:
                        # Building walls with traditional details
                        if x == 0 or x == building.width - 1:
                            char = '|'  # Pillars
                        else:
                            # Check for window/lantern with twinkling
                            window_idx = None
                            for idx, (wx, wy) in enumerate(building.windows):
                                if x == wx and y == wy:
                                    window_idx = idx
                                    break

                            if window_idx is not None:
                                # Twinkling lanterns
                                brightness = math.sin(time_phase * 2 + building.lights_blink_phase[window_idx])
                                if brightness > 0.2:
                                    char = '◉' if brightness > 0.7 else 'o'
                                    color = 10  # Yellow light
                                else:
                                    char = '·'
                            else:
                                # Wall texture
                                if (x + y) % 4 == 0:
                                    char = '╬'
                                elif x % 3 == 1:
                                    char = '┃'
                                else:
                                    char = '│'
                    else:
                        # Base/foundation
                        if x == 0 or x == building.width - 1:
                            char = '║'
                        else:
                            char = '═'

                    try:
                        self.stdscr.addstr(by, bx, char, curses.color_pair(color))
                    except:
                        pass

    def draw_water_effects(self, width: int, height: int, water_start_y: int, time_phase: float):
        """Draw subtle water shimmer"""
        for y in range(water_start_y, height):
            for x in range(0, width, 12):
                if random.random() > 0.99:
                    shimmer = math.sin(time_phase * 3 + x * 0.1 + y * 0.05)
                    if shimmer > 0.8:
                        try:
                            self.stdscr.addstr(y, x, '·', curses.color_pair(5) | curses.A_DIM)
                        except:
                            pass

    def draw_petals(self, width: int, height: int, water_start_y: int, delta_time: float):
        """Draw falling sakura petals"""
        # Spawn fewer petals
        if random.random() < 0.04:
            self.petals.append(SakuraPetal(
                x=random.uniform(0, width),
                y=0,
                drift=random.uniform(3, 8),
                fall_speed=random.uniform(8, 15),
                phase=random.uniform(0, 2 * math.pi)
            ))

        # Update and draw
        active_petals = []
        for petal in self.petals:
            petal.update(delta_time)
            if petal.y < height - 1 and 0 <= petal.x < width:
                active_petals.append(petal)
                char = '*' if int(petal.phase * 2) % 2 == 0 else '.'
                try:
                    self.stdscr.addstr(int(petal.y), int(petal.x), char,
                                     curses.color_pair(11))
                except:
                    pass
        self.petals = active_petals

    def draw_birds(self, width: int, height: int, water_start_y: int, delta_time: float):
        """Draw flying birds"""
        # Spawn fewer birds
        if random.random() < 0.002:
            self.birds.append(Bird(
                x=-5,
                y=random.uniform(height // 10, water_start_y - 10),
                speed=random.uniform(35, 55),
                wing_phase=0
            ))

        active_birds = []
        for bird in self.birds:
            bird.x += bird.speed * delta_time
            bird.wing_phase += delta_time * 15

            if bird.x < width + 5:
                active_birds.append(bird)
                wing = '^' if int(bird.wing_phase) % 2 == 0 else 'v'
                bird_char = f"<"
                try:
                    self.stdscr.addstr(int(bird.y), int(bird.x), bird_char,
                                     curses.color_pair(8) | curses.A_DIM)
                except:
                    pass
        self.birds = active_birds

    def run(self):
        """Main loop"""
        self.init_scene()
        last_time = time.time()
        ripple_timer = 0

        while self.running:
            current_time = time.time()
            delta_time = min(current_time - last_time, 0.1) * self.speed_multiplier
            last_time = current_time
            self.time_of_day += delta_time * 0.05

            try:
                height, width = self.stdscr.getmaxyx()
                if height < 20 or width < 60:
                    continue
            except:
                continue

            # Input
            try:
                key = self.stdscr.getch()
                if key in [ord('q'), ord('Q'), 27]:
                    self.running = False
            except:
                pass

            self.stdscr.clear()
            water_start_y = int(height // 2.2)

            # RENDER LAYERS
            self.draw_sky_and_mountains(width, height)
            if not self.no_clouds:
                self.draw_clouds(width, height, delta_time)
            self.draw_cityscape(width, height, self.time_of_day)
            if not self.no_petals:
                self.draw_petals(width, height, water_start_y, delta_time)
            if not self.no_birds:
                self.draw_birds(width, height, water_start_y, delta_time)
            self.draw_water_effects(width, height, water_start_y, self.time_of_day)

            # Lily pads
            for lily in self.lilypads:
                lily.update(delta_time)
                sway = math.sin(lily.sway_phase) * 0.5
                x, y = int(lily.x + sway), int(lily.y)
                if water_start_y <= y < height - 1 and 0 <= x < width - 2:
                    try:
                        self.stdscr.addstr(y, x, '(@)', curses.color_pair(6) | curses.A_BOLD)
                    except:
                        pass

            # Ripples
            ripple_timer += delta_time
            if ripple_timer > 1.8:
                ripple_timer = 0
                if self.koi_list and random.random() > 0.4:
                    koi = random.choice(self.koi_list)
                    self.ripples.append(Ripple(koi.x, koi.y, 1, random.uniform(10, 18), random.uniform(2, 4)))

            active_ripples = []
            for ripple in self.ripples:
                if ripple.update(delta_time):
                    active_ripples.append(ripple)
                    num_points = int(ripple.radius * 5)
                    for i in range(num_points):
                        angle = (i / num_points) * 2 * math.pi
                        x = int(ripple.x + math.cos(angle) * ripple.radius)
                        y = int(ripple.y + math.sin(angle) * ripple.radius)
                        if water_start_y <= y < height - 1 and 0 <= x < width - 1:
                            try:
                                self.stdscr.addstr(y, x, '~' if i % 2 == 0 else '.',
                                                 curses.color_pair(5) | curses.A_DIM)
                            except:
                                pass
            self.ripples = active_ripples

            # Food management
            active_food = []
            for food in self.food_spots:
                food.lifetime -= delta_time
                if food.lifetime > 0:
                    active_food.append(food)
                    # Draw food spot
                    fx, fy = int(food.x), int(food.y)
                    if water_start_y <= fy < height - 1 and 0 <= fx < width - 1:
                        try:
                            char = 'o' if food.lifetime > 2 else '.'
                            self.stdscr.addstr(fy, fx, char, curses.color_pair(3))
                        except:
                            pass
            self.food_spots = active_food

            # Spawn new food occasionally
            if random.random() < 0.01:
                self.food_spots.append(FoodSpot(
                    x=random.uniform(15, width - 15),
                    y=random.uniform(water_start_y + 15, height - 15),
                    lifetime=random.uniform(8, 15),
                    strength=random.uniform(0.8, 1.2)
                ))

            # Koi with advanced AI
            for koi in self.koi_list:
                koi.update(width, height, delta_time, water_start_y, self.koi_list,
                          self.lilypads, self.food_spots, self.time_of_day)
                tail_offset = math.sin(koi.phase) * 0.3
                body_chars = ['><>', '><', '>'][:koi.size]

                # Visual feedback for state
                color_mod = koi.color_pair
                if koi.feeding:
                    color_mod = 3  # Yellow when feeding
                elif koi.resting:
                    color_mod = 5  # Cyan when resting

                for i, char in enumerate(body_chars):
                    ox = -i * math.cos(koi.angle)
                    oy = -i * math.sin(koi.angle) + (tail_offset if i > 0 else 0)
                    dx, dy = int(koi.x + ox), int(koi.y + oy)

                    if water_start_y <= dy < height - 1 and 0 <= dx < width - 1:
                        try:
                            attr = curses.A_BOLD if not koi.resting else curses.A_DIM
                            self.stdscr.addstr(dy, dx, char, curses.color_pair(color_mod) | attr)
                        except:
                            pass

            # Dragonflies
            for df in self.dragonflies:
                if random.random() > 0.997:
                    df.x = random.uniform(15, width - 15)
                    df.y = random.uniform(water_start_y + 15, height - 15)

                df.update(width, height, delta_time, water_start_y, self.koi_list, self.lilypads)

                if random.random() > 0.15:
                    x, y = int(df.x), int(df.y)
                    wing = '-' if int(df.wing_phase) % 2 == 0 else '~'
                    if water_start_y <= y < height - 1 and 1 <= x < width - 2:
                        try:
                            self.stdscr.addstr(y, x-1, wing, curses.color_pair(7))
                            self.stdscr.addstr(y, x, 'o', curses.color_pair(7) | curses.A_BOLD)
                            self.stdscr.addstr(y, x+1, wing, curses.color_pair(7))
                        except:
                            pass

            try:
                self.stdscr.refresh()
            except:
                pass

            time.sleep(1/self.fps)


def main():
    parser = argparse.ArgumentParser(
        description='Terminal Koi Pond - A relaxing lofi terminal visualization with emergent AI',
        epilog='Press Q or ESC to quit. Enjoy the zen!'
    )
    parser.add_argument('-k', '--koi', type=int, default=6,
                        help='Number of koi fish (default: 6)')
    parser.add_argument('-l', '--lilypads', type=int, default=8,
                        help='Number of lily pads (default: 8)')
    parser.add_argument('-d', '--dragonflies', type=int, default=2,
                        help='Number of dragonflies (default: 2)')
    parser.add_argument('-s', '--speed', type=float, default=1.0,
                        help='Animation speed multiplier (default: 1.0, try 0.5 for slower, 2.0 for faster)')
    parser.add_argument('-f', '--fps', type=int, default=30,
                        help='Frames per second (default: 30)')
    parser.add_argument('--no-petals', action='store_true',
                        help='Disable falling sakura petals')
    parser.add_argument('--no-birds', action='store_true',
                        help='Disable flying birds')
    parser.add_argument('--no-clouds', action='store_true',
                        help='Disable drifting clouds')
    parser.add_argument('--minimal', action='store_true',
                        help='Minimal mode: disable petals, birds, and clouds')
    args = parser.parse_args()

    # Handle minimal mode
    if args.minimal:
        args.no_petals = True
        args.no_birds = True
        args.no_clouds = True

    try:
        curses.wrapper(lambda stdscr: KoiPond(
            stdscr,
            num_koi=args.koi,
            num_lilypads=args.lilypads,
            num_dragonflies=args.dragonflies,
            speed=args.speed,
            fps=args.fps,
            no_petals=args.no_petals,
            no_birds=args.no_birds,
            no_clouds=args.no_clouds
        ).run())
    except KeyboardInterrupt:
        pass
    except Exception as e:
        print(f"Error: {e}")


if __name__ == '__main__':
    main()

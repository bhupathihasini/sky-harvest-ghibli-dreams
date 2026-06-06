# -*- coding: utf-8 -*-
#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════╗
║           SKY HARVEST: GHIBLI DREAMS                            ║
║           A Magical Basket-Catching Adventure                   ║
║           Version 1.0 — Complete Indie Game                     ║
╚══════════════════════════════════════════════════════════════════╝

Controls:
  LEFT / A   — Move basket left
  RIGHT / D  — Move basket right
  ESC / P    — Pause
  SPACE      — Confirm / Start

Requirements: pip install pygame
"""

import pygame
import sys
import math
import random
import json
import os
import time
from dataclasses import dataclass, field
from typing import List, Optional, Tuple, Dict
from enum import Enum, auto

# ─────────────────────────────────────────────
#  CONSTANTS & CONFIGURATION
# ─────────────────────────────────────────────

SCREEN_W, SCREEN_H = 900, 700
FPS = 60
import os as _os
SAVE_FILE = _os.path.join(_os.path.expanduser("~"), "sky_harvest_save.json")

# ── Colour Palette (Ghibli-inspired pastels) ──
C_SKY_DAWN    = (255, 200, 150)
C_SKY_DAY     = (135, 206, 250)
C_SKY_DUSK    = (255, 140, 100)
C_SKY_NIGHT   = ( 30,  40,  80)
C_CLOUD       = (255, 255, 255, 200)
C_GRASS       = ( 90, 180,  80)
C_GOLD        = (255, 215,   0)
C_WHITE       = (255, 255, 255)
C_BLACK       = (  0,   0,   0)
C_PANEL       = ( 20,  20,  40, 210)
C_ACCENT      = (255, 180,  60)
C_RED         = (220,  60,  60)
C_GREEN       = ( 80, 200, 100)
C_PURPLE      = (160,  80, 220)
C_CYAN        = ( 80, 220, 220)
C_PINK        = (255, 150, 200)

# ── Level sky gradients (top, bottom) ──
LEVEL_SKIES = [
    ((160, 220, 255), (210, 240, 255)),   # L1 – bright day
    ((200, 240, 200), (240, 255, 220)),   # L2 – spring green
    ((255, 200, 150), (255, 160, 100)),   # L3 – golden sunset
    (( 50,  80, 160), (100, 140, 220)),   # L4 – twilight blue
    (( 20,  10,  50), ( 80,  20, 100)),   # L5 – mystical night
]

LEVEL_NAMES = [
    "Meadow Morning",
    "Garden Afternoon",
    "Sunset Harvest",
    "Twilight Storm",
    "Starfall Frenzy",
]

# ── Combo thresholds & multipliers ──
COMBO_THRESHOLDS = [(5, 2), (10, 3), (20, 5)]

# ─────────────────────────────────────────────
#  UTILITIES
# ─────────────────────────────────────────────

def lerp(a, b, t):
    return a + (b - a) * t

def lerp_color(c1, c2, t):
    return tuple(int(lerp(a, b, t)) for a, b in zip(c1, c2))

def clamp(v, lo, hi):
    return max(lo, min(hi, v))

def draw_rounded_rect(surf, color, rect, radius=12, alpha=255):
    """Draw a rounded rectangle with optional alpha."""
    s = pygame.Surface((rect[2], rect[3]), pygame.SRCALPHA)
    pygame.draw.rect(s, (*color[:3], alpha), (0, 0, rect[2], rect[3]), border_radius=radius)
    surf.blit(s, (rect[0], rect[1]))

def draw_text_shadow(surf, text, font, color, x, y, shadow_color=(0,0,0,120), offset=2):
    sh = font.render(text, True, (*shadow_color[:3],))
    surf.blit(sh, (x + offset, y + offset))
    tx = font.render(text, True, color)
    surf.blit(tx, (x, y))
    return tx.get_rect(topleft=(x, y))

def draw_text_centered(surf, text, font, color, cx, cy, shadow=True):
    tx = font.render(text, True, color)
    r = tx.get_rect(center=(cx, cy))
    if shadow:
        sh = font.render(text, True, (0, 0, 0))
        surf.blit(sh, (r.x + 2, r.y + 2))
    surf.blit(tx, r)
    return r

# ─────────────────────────────────────────────
#  SAVE / LOAD
# ─────────────────────────────────────────────

DEFAULT_SAVE = {
    "high_score": 0,
    "coins": 0,
    "unlocked_skins": [0],
    "active_skin": 0,
    "achievements": [],
    "stats": {"total_caught": 0, "total_missed": 0, "games_played": 0},
    "daily_claimed": "",
    "unlocked_levels": 1,
}

def load_save() -> dict:
    paths_to_try = [
        SAVE_FILE,
        _os.path.join(_os.path.expanduser("~"), "Desktop", "sky_harvest_save.json"),
        _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "sky_harvest_save.json"),
    ]
    for path in paths_to_try:
        if _os.path.exists(path):
            try:
                with open(path) as f:
                    data = json.load(f)
                for k, v in DEFAULT_SAVE.items():
                    data.setdefault(k, v)
                return data
            except Exception:
                pass
    return dict(DEFAULT_SAVE)

def write_save(data: dict):
    paths_to_try = [
        SAVE_FILE,
        _os.path.join(_os.path.expanduser("~"), "Desktop", "sky_harvest_save.json"),
        _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "sky_harvest_save.json"),
    ]
    for path in paths_to_try:
        try:
            with open(path, "w") as f:
                json.dump(data, f, indent=2)
            return
        except Exception:
            continue

# ─────────────────────────────────────────────
#  PARTICLE SYSTEM
# ─────────────────────────────────────────────

class Particle:
    """Single particle for explosions, sparkles, trails."""
    __slots__ = ["x","y","vx","vy","life","max_life","color","size","gravity","alpha_fade"]

    def __init__(self, x, y, color, vx=0.0, vy=0.0, life=45,
                 size=4.0, gravity=0.12, alpha_fade=True):
        self.x, self.y = float(x), float(y)
        self.vx, self.vy = vx, vy
        self.life = self.max_life = life
        self.color = color
        self.size = size
        self.gravity = gravity
        self.alpha_fade = alpha_fade

    def update(self, dt_factor=1.0):
        self.x  += self.vx  * dt_factor
        self.y  += self.vy  * dt_factor
        self.vy += self.gravity * dt_factor
        self.life -= dt_factor
        self.vx  *= 0.98

    def draw(self, surf):
        if self.life <= 0:
            return
        t = self.life / self.max_life
        alpha = int(255 * t) if self.alpha_fade else 255
        size  = max(1, int(self.size * t))
        s = pygame.Surface((size*2, size*2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*self.color[:3], alpha), (size, size), size)
        surf.blit(s, (int(self.x) - size, int(self.y) - size))

    @property
    def alive(self):
        return self.life > 0


class ParticleManager:
    """Manages all particles globally."""
    def __init__(self):
        self.particles: List[Particle] = []

    def burst(self, x, y, color, count=12, speed_range=(1.5, 4.0), life=50):
        for _ in range(count):
            angle = random.uniform(0, math.tau)
            spd   = random.uniform(*speed_range)
            self.particles.append(Particle(
                x, y, color,
                vx=math.cos(angle)*spd,
                vy=math.sin(angle)*spd - 1.0,
                life=life,
                size=random.uniform(2, 5)
            ))

    def sparkle(self, x, y, count=6):
        colors = [C_GOLD, C_WHITE, C_CYAN, C_PINK]
        for _ in range(count):
            angle = random.uniform(0, math.tau)
            spd   = random.uniform(0.5, 2.5)
            self.particles.append(Particle(
                x, y, random.choice(colors),
                vx=math.cos(angle)*spd,
                vy=math.sin(angle)*spd - 0.5,
                life=40, size=3, gravity=0.05
            ))

    def trail(self, x, y, color):
        self.particles.append(Particle(
            x + random.randint(-5,5),
            y + random.randint(-3,3),
            color,
            vx=random.uniform(-0.3, 0.3),
            vy=random.uniform(-0.5, 0.2),
            life=25, size=3, gravity=0.0
        ))

    def update(self, dt_factor=1.0):
        for p in self.particles:
            p.update(dt_factor)
        self.particles = [p for p in self.particles if p.alive]

    def draw(self, surf):
        for p in self.particles:
            p.draw(surf)


# ─────────────────────────────────────────────
#  FLOATING SCORE TEXT
# ─────────────────────────────────────────────

class FloatText:
    def __init__(self, x, y, text, color=C_GOLD, font_size=26):
        self.x, self.y = float(x), float(y)
        self.text  = text
        self.color = color
        self.life  = 80
        self.max_life = 80
        self.vy = -1.2
        _fn = None
        for _fn_name in ["comicsansms", "segoeui", "arial", None]:
            try:
                _fn = pygame.font.SysFont(_fn_name, font_size, bold=True)
                break
            except Exception:
                pass
        self._font = _fn or pygame.font.Font(None, font_size)

    def update(self):
        self.y   += self.vy
        self.vy  *= 0.96
        self.life -= 1

    def draw(self, surf):
        t = self.life / self.max_life
        alpha = int(255 * t)
        scale = 1.0 + (1 - t) * 0.3
        tx = self._font.render(self.text, True, self.color)
        w, h = tx.get_size()
        s2 = pygame.transform.scale(tx, (int(w*scale), int(h*scale)))
        s2.set_alpha(alpha)
        surf.blit(s2, (int(self.x) - s2.get_width()//2, int(self.y) - s2.get_height()//2))

    @property
    def alive(self):
        return self.life > 0


# ─────────────────────────────────────────────
#  CLOUDS
# ─────────────────────────────────────────────

class Cloud:
    def __init__(self, x=None, y=None, speed=None, scale=None):
        self.x     = x if x is not None else random.randint(-200, SCREEN_W+100)
        self.y     = y if y is not None else random.randint(20, 200)
        self.speed = speed if speed is not None else random.uniform(0.15, 0.50)
        self.scale = scale if scale is not None else random.uniform(0.7, 1.6)
        self.alpha = random.randint(170, 230)

    def update(self, dt_factor=1.0):
        self.x += self.speed * dt_factor
        if self.x > SCREEN_W + 300:
            self.x = -300
            self.y = random.randint(20, 200)

    def draw(self, surf):
        w, h = int(140*self.scale), int(60*self.scale)
        s = pygame.Surface((w, h), pygame.SRCALPHA)
        # Draw puffy cloud shape
        for cx, cy, r in [(w//3, h//2, h//3), (w//2, h//3, h//2),
                          (2*w//3, h//2, h//3), (w//2, h//2, h//3)]:
            pygame.draw.circle(s, (255,255,255, self.alpha), (cx, cy), r)
        surf.blit(s, (int(self.x), int(self.y)))


# ─────────────────────────────────────────────
#  FALLING OBJECT DEFINITIONS
# ─────────────────────────────────────────────

class ObjType(Enum):
    # Good
    APPLE       = auto()
    STRAWBERRY  = auto()
    FLOWER      = auto()
    STAR        = auto()
    GOLDEN_FRUIT= auto()
    CRYSTAL     = auto()
    # Bad
    ROCK        = auto()
    THORN       = auto()
    DARK_SPIRIT = auto()
    POISON_SHROOM=auto()
    # Power-ups
    MAGNET      = auto()
    TIME_SLOW   = auto()
    DOUBLE_SCORE= auto()
    SHIELD      = auto()
    RAINBOW     = auto()

GOOD_OBJECTS = [ObjType.APPLE, ObjType.STRAWBERRY, ObjType.FLOWER,
                ObjType.STAR, ObjType.GOLDEN_FRUIT, ObjType.CRYSTAL]
BAD_OBJECTS  = [ObjType.ROCK, ObjType.THORN, ObjType.DARK_SPIRIT, ObjType.POISON_SHROOM]
POWER_UPS    = [ObjType.MAGNET, ObjType.TIME_SLOW, ObjType.DOUBLE_SCORE,
                ObjType.SHIELD, ObjType.RAINBOW]

OBJECT_DATA: Dict[ObjType, dict] = {
    ObjType.APPLE:        {"points": 10, "color": (230, 60, 60),   "label": "Apple  +10"},
    ObjType.STRAWBERRY:   {"points": 15, "color": (220, 50, 100),  "label": "Berry  +15"},
    ObjType.FLOWER:       {"points": 20, "color": (255, 150, 200), "label": "Flower +20"},
    ObjType.STAR:         {"points": 30, "color": (255, 215, 0),   "label": "Star   +30"},
    ObjType.GOLDEN_FRUIT: {"points": 50, "color": (255, 180, 0),   "label": "Gold   +50"},
    ObjType.CRYSTAL:      {"points": 80, "color": (100, 220, 255), "label": "Gem    +80"},
    ObjType.ROCK:         {"points":-15, "color": (130, 120, 110), "label": "Rock   -15"},
    ObjType.THORN:        {"points":-20, "color": ( 80, 140,  50), "label": "Thorn  -20"},
    ObjType.DARK_SPIRIT:  {"points":-30, "color": ( 60,  30,  80), "label": "Spirit -30"},
    ObjType.POISON_SHROOM:{"points":-25, "color": (180,  60, 180), "label": "Shroom -25"},
    ObjType.MAGNET:       {"points":  0, "color": (255,  80,  80), "label": "[M] MAGNET"},
    ObjType.TIME_SLOW:    {"points":  0, "color": ( 80, 160, 255), "label": "[T] SLOW"},
    ObjType.DOUBLE_SCORE: {"points":  0, "color": (255, 215,   0), "label": "[x2] DBL"},
    ObjType.SHIELD:       {"points":  0, "color": (100, 230, 100), "label": "[S] SHIELD"},
    ObjType.RAINBOW:      {"points":  0, "color": (200, 100, 255), "label": "[R] FRENZY"},
}


def _draw_object(surf: pygame.Surface, ot: ObjType, x: int, y: int,
                 radius: int, t: float):
    """Procedurally draw each object type on the surface."""
    c = OBJECT_DATA[ot]["color"]
    cx, cy = x, y
    r = radius

    if ot == ObjType.APPLE:
        pygame.draw.circle(surf, c, (cx, cy), r)
        pygame.draw.circle(surf, (200,30,30), (cx, cy), r, 2)
        pygame.draw.line(surf, (60, 120, 40), (cx, cy-r), (cx, cy-r-8), 3)
        pygame.draw.circle(surf, (255,120,120), (cx-r//3, cy-r//3), r//4)

    elif ot == ObjType.STRAWBERRY:
        pts = [(cx, cy+r), (cx-r, cy-r//2), (cx+r, cy-r//2)]
        pygame.draw.polygon(surf, c, pts)
        pygame.draw.circle(surf, (255,255,255), (cx-r//3, cy-r//4), r//5)
        pygame.draw.line(surf, (60,120,40), (cx, cy-r//2), (cx, cy-r//2-8), 3)

    elif ot == ObjType.FLOWER:
        for i in range(6):
            a = math.tau * i / 6 + t * 0.5
            px = cx + int(math.cos(a) * r * 0.7)
            py = cy + int(math.sin(a) * r * 0.7)
            pygame.draw.circle(surf, c, (px, py), r//2)
        pygame.draw.circle(surf, (255, 240, 100), (cx, cy), r//3)

    elif ot == ObjType.STAR:
        pts = []
        for i in range(10):
            a = math.pi/2 + math.pi * i / 5 + t * 0.8
            rr = r if i % 2 == 0 else r // 2
            pts.append((cx + int(math.cos(a)*rr), cy - int(math.sin(a)*rr)))
        if len(pts) >= 3:
            pygame.draw.polygon(surf, c, pts)
            pygame.draw.polygon(surf, (255,255,200), pts, 2)

    elif ot == ObjType.GOLDEN_FRUIT:
        pygame.draw.circle(surf, c, (cx, cy), r)
        pygame.draw.circle(surf, (255,255,150), (cx, cy), r, 3)
        pygame.draw.circle(surf, (255,255,200), (cx-r//3, cy-r//3), r//4)
        glow_s = pygame.Surface((r*4, r*4), pygame.SRCALPHA)
        pygame.draw.circle(glow_s, (255,215,0, 60), (r*2, r*2), r*2)
        surf.blit(glow_s, (cx-r*2, cy-r*2))

    elif ot == ObjType.CRYSTAL:
        pts = [(cx, cy-r), (cx+r//2, cy-r//4), (cx+r//2, cy+r//2),
               (cx, cy+r), (cx-r//2, cy+r//2), (cx-r//2, cy-r//4)]
        pygame.draw.polygon(surf, c, pts)
        pygame.draw.polygon(surf, (200, 255, 255), pts, 2)
        pygame.draw.line(surf, (255,255,255), (cx-r//4, cy-r//2), (cx+r//4, cy+r//3), 2)

    elif ot == ObjType.ROCK:
        pygame.draw.circle(surf, c, (cx, cy), r)
        pygame.draw.circle(surf, (100,90,80), (cx, cy), r, 3)
        pygame.draw.circle(surf, (160,150,140), (cx-r//3, cy-r//3), r//4)

    elif ot == ObjType.THORN:
        pygame.draw.circle(surf, c, (cx, cy), r)
        for i in range(8):
            a = math.tau * i / 8
            ex = cx + int(math.cos(a)*(r+5))
            ey = cy + int(math.sin(a)*(r+5))
            pygame.draw.line(surf, (50,100,30), (cx+int(math.cos(a)*r),
                                                  cy+int(math.sin(a)*r)), (ex, ey), 2)

    elif ot == ObjType.DARK_SPIRIT:
        ghost_s = pygame.Surface((r*2+4, r*2+4), pygame.SRCALPHA)
        gc = (60, 20, 80, 200)
        pygame.draw.circle(ghost_s, gc, (r+2, r), r)
        pts_g = [(2, r), (r//2, r+r//2), (r, r), (r+r//2, r+r//2), (r*2+2, r)]
        pygame.draw.polygon(ghost_s, gc, [(p[0], p[1]+r//2) for p in pts_g])
        # eyes
        pygame.draw.circle(ghost_s, (200,100,255), (r-r//3+2, r-r//5), r//5)
        pygame.draw.circle(ghost_s, (200,100,255), (r+r//3+2, r-r//5), r//5)
        surf.blit(ghost_s, (cx-r-2, cy-r))

    elif ot == ObjType.POISON_SHROOM:
        pygame.draw.circle(surf, c, (cx, cy-r//4), int(r*0.9))
        pygame.draw.rect(surf, (200,180,150),
                         (cx-r//3, cy-r//4, r*2//3, r))
        for dx, dy in [(-r//2, -r//4), (r//2, -r//4), (0, r//5)]:
            pygame.draw.circle(surf, (255,255,200), (cx+dx, cy+dy), r//6)

    elif ot == ObjType.MAGNET:
        pygame.draw.arc(surf, c, (cx-r, cy-r, r*2, r*2), 0, math.pi, r//2)
        pygame.draw.rect(surf, (255,60,60), (cx-r, cy-2, r//2, r//2+2))
        pygame.draw.rect(surf, (60,60,255), (cx+r//2, cy-2, r//2, r//2+2))

    elif ot == ObjType.TIME_SLOW:
        pygame.draw.circle(surf, (200,230,255), (cx, cy), r, 3)
        pygame.draw.circle(surf, c, (cx, cy), r-3, 2)
        for i in range(12):
            a = math.tau * i / 12
            llen = r//3 if i % 3 == 0 else r//5
            pygame.draw.line(surf, c,
                             (cx+int(math.cos(a)*(r-3)), cy+int(math.sin(a)*(r-3))),
                             (cx+int(math.cos(a)*(r-3-llen)), cy+int(math.sin(a)*(r-3-llen))), 1)
        # clock hands
        pygame.draw.line(surf, c, (cx, cy), (cx, cy-int(r*0.6)), 2)
        a2 = math.tau * (t % 1.0) - math.pi/2
        pygame.draw.line(surf, c, (cx, cy),
                         (cx+int(math.cos(a2)*r*0.4), cy+int(math.sin(a2)*r*0.4)), 2)

    elif ot == ObjType.DOUBLE_SCORE:
        font = pygame.font.SysFont("comicsansms", r, bold=True)
        tx = font.render("x2", True, c)
        glow = pygame.Surface((r*4, r*4), pygame.SRCALPHA)
        pygame.draw.circle(glow, (*c, 60), (r*2, r*2), r*2)
        surf.blit(glow, (cx-r*2, cy-r*2))
        surf.blit(tx, tx.get_rect(center=(cx, cy)))

    elif ot == ObjType.SHIELD:
        pts = [(cx, cy-r), (cx+r, cy-r//2), (cx+r, cy+r//3),
               (cx, cy+r), (cx-r, cy+r//3), (cx-r, cy-r//2)]
        pygame.draw.polygon(surf, c, pts)
        pygame.draw.polygon(surf, (200,255,200), pts, 3)
        pygame.draw.line(surf, (200,255,200), (cx, cy-r//2), (cx, cy+r//2), 3)

    elif ot == ObjType.RAINBOW:
        for i, rc in enumerate([(255,80,80),(255,180,60),(255,255,80),
                                  (80,220,80),(80,180,255),(180,80,255)]):
            pygame.draw.arc(surf, rc,
                            (cx-r+i*2, cy-r+i*2, (r-i*2)*2, (r-i*2)*2),
                            math.pi*0.1, math.pi*0.9, max(1, r//6))


# ─────────────────────────────────────────────
#  FALLING OBJECT CLASS
# ─────────────────────────────────────────────

class FallingObject:
    """A single falling item in the game world."""

    def __init__(self, obj_type: ObjType, x: float, speed: float, level: int):
        self.obj_type = obj_type
        self.x = x
        self.y = -30.0
        self.base_speed = speed
        self.speed = speed
        self.radius = 20 if obj_type not in POWER_UPS else 22
        self.alive  = True
        self.caught  = False
        self.missed  = False
        self.t = random.uniform(0, math.tau)        # phase for animations
        self.wobble  = random.uniform(-0.4, 0.4)    # horizontal drift
        self.spin    = random.uniform(-0.05, 0.05)
        self.wind_effect = 0.0
        self._surf_cache: Optional[pygame.Surface] = None

    def update(self, dt_factor: float, wind: float = 0.0):
        self.t += 0.05 * dt_factor
        self.y += self.speed * dt_factor
        self.x += (self.wobble + self.wind_effect + wind) * dt_factor
        self.x  = clamp(self.x, self.radius, SCREEN_W - self.radius)
        if self.y > SCREEN_H + 50:
            self.missed = True
            self.alive  = False

    def draw(self, surf: pygame.Surface):
        if not self.alive:
            return
        s = pygame.Surface((self.radius*2+10, self.radius*2+10), pygame.SRCALPHA)
        _draw_object(s, self.obj_type, self.radius+5, self.radius+5, self.radius, self.t)
        # wobble bob
        bob = int(math.sin(self.t * 1.5) * 3)
        surf.blit(s, (int(self.x)-self.radius-5, int(self.y)-self.radius-5+bob))

    def get_rect(self):
        return pygame.Rect(int(self.x)-self.radius, int(self.y)-self.radius,
                           self.radius*2, self.radius*2)


# ─────────────────────────────────────────────
#  BASKET (PLAYER)
# ─────────────────────────────────────────────

BASKET_SKINS = [
    {"name": "Willow",  "color": (180, 120, 60),  "rim": (220, 160, 80), "cost": 0},
    {"name": "Crystal", "color": (100, 200, 255), "rim": (200, 240, 255), "cost": 200},
    {"name": "Golden",  "color": (220, 180, 40),  "rim": (255, 240, 100), "cost": 350},
    {"name": "Shadow",  "color": ( 60,  40,  90), "rim": (160,  80, 220), "cost": 500},
    {"name": "Rose",    "color": (220,  80, 130), "rim": (255, 160, 200), "cost": 600},
]

class Basket:
    """Player-controlled basket."""
    W, H = 90, 40

    def __init__(self, skin_idx: int = 0):
        self.x = SCREEN_W // 2
        self.y = SCREEN_H - 80
        self.speed = 380.0       # px/sec
        self.skin  = BASKET_SKINS[skin_idx % len(BASKET_SKINS)]
        self.shake_t = 0
        self.scale   = 1.0
        self.shield  = False
        self.magnet_active = False
        self.t = 0.0

    def update(self, keys, dt: float):
        self.t += dt * 2
        dx = 0
        if keys[pygame.K_LEFT]  or keys[pygame.K_a]: dx -= 1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]: dx += 1
        self.x += dx * self.speed * dt
        self.x  = clamp(self.x, self.W//2, SCREEN_W - self.W//2)

        if self.shake_t > 0:
            self.shake_t -= dt
        # gentle bob
        self.scale = 1.0 + math.sin(self.t) * 0.02

    def get_rect(self):
        return pygame.Rect(int(self.x) - self.W//2, self.y,
                           self.W, self.H)

    def draw(self, surf: pygame.Surface):
        sx = int(self.x)
        sy = self.y + (random.randint(-2,2) if self.shake_t > 0 else 0)
        c  = self.skin["color"]
        rc = self.skin["rim"]
        bw = int(self.W * self.scale)
        bh = int(self.H * self.scale)

        # shadow
        shadow_s = pygame.Surface((bw+20, 20), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow_s, (0,0,0,50), (0,0,bw+20,20))
        surf.blit(shadow_s, (sx-bw//2-10, sy+bh-5))

        # basket body
        basket_s = pygame.Surface((bw, bh), pygame.SRCALPHA)
        pts = [(0, 0), (bw, 0), (bw-10, bh), (10, bh)]
        pygame.draw.polygon(basket_s, c, pts)
        # weave lines
        for i in range(1, 4):
            yy = bh * i // 4
            pygame.draw.line(basket_s, (*rc, 120), (0, yy), (bw, yy), 1)
        for i in range(1, 6):
            xx = bw * i // 6
            pygame.draw.line(basket_s, (*rc, 80), (xx, 0), (xx-5, bh), 1)
        # rim
        pygame.draw.rect(basket_s, rc, (0, 0, bw, 8), border_radius=4)
        surf.blit(basket_s, (sx-bw//2, sy))

        # handles
        pygame.draw.arc(surf, rc, (sx-bw//2-8, sy-20, 24, 32), 0, math.pi, 4)
        pygame.draw.arc(surf, rc, (sx+bw//2-16, sy-20, 24, 32), 0, math.pi, 4)

        # shield glow
        if self.shield:
            glow_s = pygame.Surface((bw+40, bh+40), pygame.SRCALPHA)
            alpha = int(120 + 80*math.sin(self.t*3))
            pygame.draw.ellipse(glow_s, (100, 255, 100, alpha), (0, 0, bw+40, bh+40), 4)
            surf.blit(glow_s, (sx-bw//2-20, sy-20))

        # magnet glow
        if self.magnet_active:
            mg_s = pygame.Surface((bw+60, bh+60), pygame.SRCALPHA)
            ma = int(80 + 60*math.sin(self.t*4))
            pygame.draw.ellipse(mg_s, (255, 80, 80, ma), (0,0, bw+60, bh+60), 3)
            surf.blit(mg_s, (sx-bw//2-30, sy-30))


# ─────────────────────────────────────────────
#  SOUND MANAGER (pure pygame.sndarray / generated tones)
# ─────────────────────────────────────────────

class SoundManager:
    """Generates and plays simple synthesised sounds."""
    RATE = 22050

    def __init__(self):
        pygame.mixer.pre_init(self.RATE, -16, 1, 512)
        pygame.mixer.init()
        self.enabled = True
        self._cache: Dict[str, pygame.sndarray.make_sound] = {}
        self._channel_bg: Optional[pygame.mixer.Channel] = None
        self._bg_key: Optional[str] = None

    def _synth(self, key: str, freq: float, dur: float, wave="sine",
               attack=0.01, decay=0.3, amp=0.25) -> Optional[pygame.mixer.Sound]:
        if key in self._cache:
            return self._cache[key]
        try:
            import numpy as np
            n = int(self.RATE * dur)
            t = np.linspace(0, dur, n, False)
            if wave == "sine":
                mono = np.sin(2*np.pi*freq*t)
            elif wave == "square":
                mono = np.sign(np.sin(2*np.pi*freq*t))
            elif wave == "chirp":
                mono = np.sin(2*np.pi*(freq + 200*t/dur)*t)
            else:
                mono = np.sin(2*np.pi*freq*t)
            # envelope
            env = np.ones(n)
            ai = int(attack * self.RATE)
            di = int(decay * self.RATE)
            if ai > 0: env[:ai] = np.linspace(0, 1, ai)
            if di > 0: env[max(0, n-di):] = np.linspace(1, 0, min(di, n))
            mono = (mono * env * amp * 32767).astype(np.int16)
            # Detect mixer channels (1=mono, 2=stereo) and shape array accordingly
            mixer_info = pygame.mixer.get_init()
            channels = mixer_info[2] if mixer_info else 1
            if channels == 2:
                data = np.column_stack((mono, mono))
            else:
                data = mono
            snd = pygame.sndarray.make_sound(data)
            self._cache[key] = snd
            return snd
        except Exception:
            return None

    def play(self, name: str):
        if not self.enabled: return
        configs = {
            "catch_good":  (523, 0.12, "sine",   0.01, 0.1,  0.3),
            "catch_bad":   (180, 0.20, "square", 0.01, 0.15, 0.2),
            "combo":       (659, 0.18, "chirp",  0.01, 0.12, 0.35),
            "powerup":     (880, 0.30, "sine",   0.01, 0.2,  0.3),
            "level_up":    (1047,0.40, "sine",   0.02, 0.3,  0.3),
            "miss":        (150, 0.25, "square", 0.01, 0.2,  0.2),
            "game_over":   (120, 0.50, "square", 0.02, 0.4,  0.25),
            "click":       (440, 0.08, "sine",   0.01, 0.06, 0.2),
        }
        if name in configs:
            freq, dur, wave, atk, dec, amp = configs[name]
            snd = self._synth(name, freq, dur, wave, atk, dec, amp)
            if snd: snd.play()

    def play_bg(self, key: str):
        """Play looping background tone (distinct per level)."""
        if not self.enabled or key == self._bg_key: return
        self._bg_key = key
        freqs = {"L1":220,"L2":196,"L3":174,"L4":147,"L5":110,"menu":261}
        freq = freqs.get(key, 220)
        snd = self._synth(f"bg_{key}", freq, 2.0, "sine", 0.05, 0.1, 0.04)
        if snd:
            if self._channel_bg:
                self._channel_bg.stop()
            self._channel_bg = snd.play(-1)

    def stop_bg(self):
        if self._channel_bg:
            self._channel_bg.stop()
            self._channel_bg = None
            self._bg_key = None

    def toggle(self):
        self.enabled = not self.enabled
        if not self.enabled:
            self.stop_bg()


# ─────────────────────────────────────────────
#  LEVEL MANAGER
# ─────────────────────────────────────────────

@dataclass
class LevelConfig:
    number: int
    name: str
    sky_top: Tuple
    sky_bot: Tuple
    base_speed: float
    speed_variance: float
    spawn_rate: float      # seconds between spawns
    bad_weight: float      # probability of bad object
    powerup_weight: float  # probability of power-up
    wind: float            # constant wind
    wind_variance: float   # random wind gusts
    required_score: int    # score to advance

LEVELS = [
    LevelConfig(1, LEVEL_NAMES[0], *LEVEL_SKIES[0], 2.2, 0.6, 1.20, 0.10, 0.05, 0.0, 0.0, 300),
    LevelConfig(2, LEVEL_NAMES[1], *LEVEL_SKIES[1], 3.0, 0.8, 0.95, 0.18, 0.07, 0.0, 0.0, 700),
    LevelConfig(3, LEVEL_NAMES[2], *LEVEL_SKIES[2], 3.8, 1.0, 0.80, 0.20, 0.10, 0.0, 0.0,1200),
    LevelConfig(4, LEVEL_NAMES[3], *LEVEL_SKIES[3], 4.5, 1.2, 0.65, 0.25, 0.08, 0.8, 0.5,1800),
    LevelConfig(5, LEVEL_NAMES[4], *LEVEL_SKIES[4], 5.5, 1.5, 0.45, 0.30, 0.12, 0.4, 1.0,99999),
]

class LevelManager:
    def __init__(self):
        self.current_index = 0
        self.spawn_timer   = 0.0
        self.gust_timer    = 0.0
        self.current_wind  = 0.0

    @property
    def level(self) -> LevelConfig:
        return LEVELS[min(self.current_index, len(LEVELS)-1)]

    def advance(self):
        if self.current_index < len(LEVELS)-1:
            self.current_index += 1
            return True
        return False

    def update(self, dt: float) -> Optional[FallingObject]:
        self.spawn_timer -= dt
        # wind gusts for L4+
        if self.level.wind_variance > 0:
            self.gust_timer -= dt
            if self.gust_timer <= 0:
                self.gust_timer = random.uniform(3, 7)
                self.current_wind = random.uniform(-self.level.wind_variance,
                                                    self.level.wind_variance)
        total_wind = self.level.wind + self.current_wind

        if self.spawn_timer <= 0:
            self.spawn_timer = self.level.spawn_rate * random.uniform(0.7, 1.3)
            return self._spawn_object(), total_wind
        return None, self.level.wind + self.current_wind

    def _spawn_object(self) -> FallingObject:
        r = random.random()
        lv = self.level
        if r < lv.powerup_weight:
            ot = random.choice(POWER_UPS)
        elif r < lv.powerup_weight + lv.bad_weight:
            ot = random.choice(BAD_OBJECTS)
        else:
            # choose from good objects, higher levels unlock more
            pool = GOOD_OBJECTS[:min(3 + self.current_index, len(GOOD_OBJECTS))]
            ot   = random.choice(pool)
        spd   = lv.base_speed + random.uniform(0, lv.speed_variance)
        x     = random.randint(30, SCREEN_W - 30)
        return FallingObject(ot, x, spd, self.current_index)


# ─────────────────────────────────────────────
#  POWER-UP STATE
# ─────────────────────────────────────────────

@dataclass
class ActivePowerUp:
    name: str
    duration: float
    remaining: float

    @property
    def fraction(self):
        return self.remaining / self.duration


# ─────────────────────────────────────────────
#  ACHIEVEMENT SYSTEM
# ─────────────────────────────────────────────

ACHIEVEMENTS = [
    {"id": "first_catch",   "name": "First Catch",     "desc": "Catch your first item",       "condition": lambda s: s["total_caught"] >= 1},
    {"id": "combo_5",       "name": "On a Roll",        "desc": "Get a 5x combo",              "condition": lambda s: s.get("max_combo",0) >= 5},
    {"id": "combo_20",      "name": "Legendary",        "desc": "Get a 20x combo",             "condition": lambda s: s.get("max_combo",0) >= 20},
    {"id": "score_1000",    "name": "Thousand Points",  "desc": "Score 1000 in one game",      "condition": lambda s: s.get("game_score",0) >= 1000},
    {"id": "level_3",       "name": "Halfway There",    "desc": "Reach level 3",               "condition": lambda s: s.get("level_reached",0) >= 3},
    {"id": "all_levels",    "name": "Sky Master",       "desc": "Complete all 5 levels",       "condition": lambda s: s.get("level_reached",0) >= 5},
    {"id": "rich",          "name": "Coin Hoarder",     "desc": "Collect 500 coins",           "condition": lambda s: s.get("coins",0) >= 500},
]


# ─────────────────────────────────────────────
#  UI MANAGER — buttons, panels, transitions
# ─────────────────────────────────────────────

class Button:
    def __init__(self, text: str, x: int, y: int, w: int, h: int,
                 color=C_ACCENT, text_color=C_BLACK, font_size=24):
        self.rect       = pygame.Rect(x - w//2, y - h//2, w, h)
        self.text       = text
        self.color      = color
        self.text_color = text_color
        self.font       = pygame.font.SysFont("comicsansms", font_size, bold=True)
        self.hover      = False
        self.scale      = 1.0
        self._scale_vel = 0.0

    def update(self, mouse_pos, dt: float):
        self.hover = self.rect.collidepoint(mouse_pos)
        target = 1.06 if self.hover else 1.0
        self._scale_vel += (target - self.scale) * 18 * dt
        self._scale_vel *= 0.7
        self.scale += self._scale_vel * dt

    def draw(self, surf: pygame.Surface):
        s = self.scale
        w2 = int(self.rect.w * s)
        h2 = int(self.rect.h * s)
        x2 = self.rect.centerx - w2//2
        y2 = self.rect.centery - h2//2
        # shadow
        draw_rounded_rect(surf, (0,0,0), (x2+3, y2+4, w2, h2), 14, 80)
        # fill
        col = lerp_color(self.color, C_WHITE, 0.2) if self.hover else self.color
        draw_rounded_rect(surf, col, (x2, y2, w2, h2), 14)
        # border
        border_s = pygame.Surface((w2, h2), pygame.SRCALPHA)
        pygame.draw.rect(border_s, (255,255,255,80), (0,0,w2,h2), 2, border_radius=14)
        surf.blit(border_s, (x2, y2))
        # text
        tx = self.font.render(self.text, True, self.text_color)
        surf.blit(tx, tx.get_rect(center=(x2+w2//2, y2+h2//2)))

    def is_clicked(self, event) -> bool:
        return (event.type == pygame.MOUSEBUTTONDOWN and
                event.button == 1 and self.rect.collidepoint(event.pos))


class Transition:
    """Screen fade in/out."""
    def __init__(self):
        self.alpha = 0
        self.direction = 0     # 1=fade in (alpha->0), -1=fade out (0->255)
        self.speed = 6
        self.done  = False

    def fade_out(self, speed=6):
        self.direction = -1; self.speed = speed; self.alpha = 0; self.done = False

    def fade_in(self, speed=6):
        self.direction = 1; self.speed = speed; self.alpha = 255; self.done = False

    def update(self):
        if self.direction == 0: return
        self.alpha -= self.direction * self.speed
        self.alpha  = clamp(self.alpha, 0, 255)
        if self.direction == 1  and self.alpha <= 0:   self.done = True; self.direction = 0
        if self.direction == -1 and self.alpha >= 255: self.done = True; self.direction = 0

    def draw(self, surf):
        if self.alpha > 0:
            s = pygame.Surface((SCREEN_W, SCREEN_H))
            s.set_alpha(self.alpha)
            surf.blit(s, (0,0))


# ─────────────────────────────────────────────
#  GAME STATES
# ─────────────────────────────────────────────

class State(Enum):
    LOADING    = auto()
    MAIN_MENU  = auto()
    LEVEL_SEL  = auto()
    SHOP       = auto()
    HIGH_SCORES= auto()
    SETTINGS   = auto()
    PLAYING    = auto()
    PAUSED     = auto()
    GAME_OVER  = auto()
    VICTORY    = auto()
    STATS      = auto()
    ACHIEVEMENTS=auto()


# ─────────────────────────────────────────────
#  MAIN GAME CLASS
# ─────────────────────────────────────────────

class Game:
    """Top-level game orchestrator."""

    def __init__(self):
        pygame.init()
        self.screen  = pygame.display.set_mode((SCREEN_W, SCREEN_H))
        pygame.display.set_caption("Sky Harvest: Ghibli Dreams")

        self.clock   = pygame.time.Clock()
        self.running = True
        self.state   = State.LOADING

        # ── Fonts (with fallback chain for all platforms) ──
        def _font(size, bold=False):
            for name in ["comicsansms", "segoeui", "arial", "freesansbold", None]:
                try:
                    f = pygame.font.SysFont(name, size, bold=bold)
                    if f: return f
                except Exception:
                    pass
            return pygame.font.Font(None, size)
        self.font_title  = _font(52, bold=True)
        self.font_big    = _font(34, bold=True)
        self.font_med    = _font(24, bold=True)
        self.font_small  = _font(18)
        self.font_hud    = _font(22, bold=True)

        # ── Systems ──
        self.particles  = ParticleManager()
        self.sounds     = SoundManager()
        self.level_mgr  = LevelManager()
        self.transition = Transition()
        self.save_data  = load_save()

        # ── Game state ──
        self.basket: Optional[Basket] = None
        self.objects: List[FallingObject] = []
        self.float_texts: List[FloatText] = []
        self.clouds: List[Cloud] = []
        self.active_powers: List[ActivePowerUp] = []

        self.score      = 0
        self.coins_earned = 0
        self.lives      = 3
        self.combo      = 0
        self.max_combo  = 0
        self.multiplier = 1
        self.shake_time = 0.0
        self.screen_shake = 0

        # ── Loading animation ──
        self.load_timer = 0.0
        self.load_done  = False

        # ── Background tween ──
        self.bg_top = list(LEVEL_SKIES[0][0])
        self.bg_bot = list(LEVEL_SKIES[0][1])
        self.t_global = 0.0

        # ── UI ──
        self._build_menus()
        self._spawn_clouds(10)

        # ── Daily reward ──
        today = time.strftime("%Y-%m-%d")
        if self.save_data.get("daily_claimed") != today:
            self.save_data["daily_claimed"] = today
            self.save_data["coins"] = self.save_data.get("coins", 0) + 30
            self._daily_notice = "Daily Reward: +30 Coins!"
        else:
            self._daily_notice = ""

        # ── Notification queue ──
        self._notifs: List[FloatText] = []
        self._achievement_queue: List[str] = []

        # start loading
        self.sounds.play_bg("menu")

    # ──────────────────────────────────────────
    #  BUILD UI
    # ──────────────────────────────────────────

    def _build_menus(self):
        cx = SCREEN_W // 2
        self.btn_play      = Button("  PLAY",       cx, 290, 220, 52, C_GREEN,  C_BLACK, 26)
        self.btn_levels    = Button("LEVELS",      cx, 355, 220, 52, C_CYAN,   C_BLACK, 24)
        self.btn_shop      = Button("SHOP",        cx, 420, 220, 52, C_ACCENT, C_BLACK, 24)
        self.btn_scores    = Button("HIGH SCORES", cx, 485, 220, 52, C_PURPLE, C_WHITE, 22)
        self.btn_stats     = Button("STATS",       cx, 550, 220, 52, (80,160,200), C_WHITE, 22)
        self.btn_settings  = Button("SETTINGS",   cx, 615, 200, 48, (140,140,160), C_WHITE, 22)
        self.btn_exit      = Button("EXIT",        cx, 672, 200, 44, C_RED,    C_WHITE, 22)
        self.menu_buttons  = [self.btn_play, self.btn_levels, self.btn_shop,
                               self.btn_scores, self.btn_stats, self.btn_settings, self.btn_exit]

        self.btn_resume    = Button("RESUME",     cx, 280, 220, 52, C_GREEN,  C_BLACK, 26)
        self.btn_restart   = Button("RESTART",    cx, 350, 220, 52, C_ACCENT, C_BLACK, 26)
        self.btn_main_menu = Button("MENU",        cx, 420, 220, 52, C_CYAN,   C_BLACK, 26)
        self.pause_buttons = [self.btn_resume, self.btn_restart, self.btn_main_menu]

        self.btn_go_restart = Button("PLAY AGAIN",  cx, 470, 220, 52, C_GREEN,  C_BLACK, 26)
        self.btn_go_menu    = Button("MAIN MENU",  cx, 540, 220, 52, C_ACCENT, C_BLACK, 26)
        self.gameover_btns  = [self.btn_go_restart, self.btn_go_menu]

        self.btn_next_level = Button("NEXT LEVEL", cx, 470, 220, 52, C_GOLD,   C_BLACK, 26)
        self.btn_v_menu     = Button("MAIN MENU",  cx, 540, 220, 52, C_ACCENT, C_BLACK, 26)
        self.victory_btns   = [self.btn_next_level, self.btn_v_menu]

        self.btn_back       = Button("< BACK",        cx, 650, 180, 46, (100,100,130), C_WHITE, 22)

        # Shop
        self.shop_buy_btns = []
        for i, sk in enumerate(BASKET_SKINS):
            bx = SCREEN_W//2
            by = 230 + i * 80
            self.shop_buy_btns.append(
                Button(f"UNLOCK  {sk['cost']} coins", bx+80, by, 200, 42,
                       C_GOLD if sk["cost"] > 0 else C_GREEN, C_BLACK, 18)
            )

        # Level select
        self.level_sel_btns = []
        for i, lv in enumerate(LEVELS):
            bx = 200 + (i % 3) * 200
            by = 250 + (i // 3) * 130
            self.level_sel_btns.append(
                Button(f"L{lv.number}\n{lv.name}", bx, by, 170, 80, C_CYAN, C_BLACK, 18)
            )

        # Settings
        self.btn_toggle_sound = Button("SOUND: ON",  cx, 300, 240, 52, (80,180,120), C_BLACK, 24)
        self.settings_buttons = [self.btn_toggle_sound, self.btn_back]

    def _spawn_clouds(self, n: int):
        self.clouds = [Cloud() for _ in range(n)]

    # ──────────────────────────────────────────
    #  START A NEW GAME
    # ──────────────────────────────────────────

    def _start_game(self, level_index: int = 0):
        self.level_mgr = LevelManager()
        self.level_mgr.current_index = level_index
        self.basket = Basket(self.save_data.get("active_skin", 0))
        self.objects.clear()
        self.float_texts.clear()
        self.particles.particles.clear()
        self.active_powers.clear()
        self.score        = 0
        self.coins_earned = 0
        self.lives        = 3
        self.combo        = 0
        self.max_combo    = 0
        self.multiplier   = 1
        self.save_data["stats"]["games_played"] += 1
        self.sounds.play_bg(f"L{level_index+1}")
        self.state = State.PLAYING
        self.transition.fade_in()

    # ──────────────────────────────────────────
    #  MAIN LOOP
    # ──────────────────────────────────────────

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            dt = min(dt, 0.05)  # cap delta

            events = pygame.event.get()
            for e in events:
                if e.type == pygame.QUIT:
                    self.running = False
                self._handle_event(e)

            self._update(dt)
            self._draw()
            pygame.display.flip()

        write_save(self.save_data)
        pygame.quit()
        sys.exit()

    # ──────────────────────────────────────────
    #  EVENT HANDLING
    # ──────────────────────────────────────────

    def _handle_event(self, e: pygame.event.Event):
        if e.type == pygame.KEYDOWN:
            if e.key == pygame.K_ESCAPE:
                if self.state == State.PLAYING:
                    self.state = State.PAUSED
                elif self.state == State.PAUSED:
                    self.state = State.PLAYING
                elif self.state in (State.LEVEL_SEL, State.SHOP, State.HIGH_SCORES,
                                    State.SETTINGS, State.STATS, State.ACHIEVEMENTS):
                    self.state = State.MAIN_MENU
            if e.key == pygame.K_p and self.state == State.PLAYING:
                self.state = State.PAUSED

        mp = pygame.mouse.get_pos()

        # ── LOADING ──
        if self.state == State.LOADING:
            if self.load_done:
                self.state = State.MAIN_MENU

        # ── MAIN MENU ──
        elif self.state == State.MAIN_MENU:
            for btn in self.menu_buttons:
                if btn.is_clicked(e):
                    self.sounds.play("click")
                    if btn is self.btn_play:       self._start_game(0)
                    elif btn is self.btn_levels:   self.state = State.LEVEL_SEL
                    elif btn is self.btn_shop:     self.state = State.SHOP
                    elif btn is self.btn_scores:   self.state = State.HIGH_SCORES
                    elif btn is self.btn_stats:    self.state = State.STATS
                    elif btn is self.btn_settings: self.state = State.SETTINGS
                    elif btn is self.btn_exit:     self.running = False

        # ── PAUSE ──
        elif self.state == State.PAUSED:
            for btn in self.pause_buttons:
                if btn.is_clicked(e):
                    self.sounds.play("click")
                    if btn is self.btn_resume:    self.state = State.PLAYING
                    elif btn is self.btn_restart: self._start_game(self.level_mgr.current_index)
                    elif btn is self.btn_main_menu:
                        self.state = State.MAIN_MENU
                        self.sounds.play_bg("menu")

        # ── GAME OVER ──
        elif self.state == State.GAME_OVER:
            for btn in self.gameover_btns:
                if btn.is_clicked(e):
                    self.sounds.play("click")
                    if btn is self.btn_go_restart: self._start_game(self.level_mgr.current_index)
                    elif btn is self.btn_go_menu:
                        self.state = State.MAIN_MENU
                        self.sounds.play_bg("menu")

        # ── VICTORY ──
        elif self.state == State.VICTORY:
            for btn in self.victory_btns:
                if btn.is_clicked(e):
                    self.sounds.play("click")
                    if btn is self.btn_next_level:
                        next_i = self.level_mgr.current_index + 1
                        if next_i < len(LEVELS):
                            self._start_game(next_i)
                        else:
                            self.state = State.MAIN_MENU
                    elif btn is self.btn_v_menu:
                        self.state = State.MAIN_MENU
                        self.sounds.play_bg("menu")

        # ── LEVEL SELECT ──
        elif self.state == State.LEVEL_SEL:
            if self.btn_back.is_clicked(e):
                self.state = State.MAIN_MENU
                self.sounds.play("click")
            for i, btn in enumerate(self.level_sel_btns):
                if btn.is_clicked(e):
                    unlocked = self.save_data.get("unlocked_levels", 1)
                    if i < unlocked:
                        self.sounds.play("click")
                        self._start_game(i)

        # ── SHOP ──
        elif self.state == State.SHOP:
            if self.btn_back.is_clicked(e):
                self.state = State.MAIN_MENU
                self.sounds.play("click")
            for i, btn in enumerate(self.shop_buy_btns):
                if btn.is_clicked(e):
                    self.sounds.play("click")
                    sk = BASKET_SKINS[i]
                    unlocked = self.save_data.get("unlocked_skins", [0])
                    if i in unlocked:
                        self.save_data["active_skin"] = i
                        write_save(self.save_data)
                    elif self.save_data.get("coins", 0) >= sk["cost"]:
                        self.save_data["coins"] -= sk["cost"]
                        unlocked.append(i)
                        self.save_data["unlocked_skins"] = unlocked
                        self.save_data["active_skin"] = i
                        write_save(self.save_data)
                        self._push_notif(f"{sk['name']} Skin Unlocked!")

        # ── SETTINGS ──
        elif self.state == State.SETTINGS:
            if self.btn_back.is_clicked(e):
                self.state = State.MAIN_MENU
                self.sounds.play("click")
            if self.btn_toggle_sound.is_clicked(e):
                self.sounds.toggle()
                lbl = "ON" if self.sounds.enabled else "OFF"
                self.btn_toggle_sound.text = f"SOUND: {lbl}"

        # ── HIGH SCORES / STATS / ACHIEVEMENTS ──
        elif self.state in (State.HIGH_SCORES, State.STATS, State.ACHIEVEMENTS):
            if self.btn_back.is_clicked(e):
                self.state = State.MAIN_MENU

    # ──────────────────────────────────────────
    #  UPDATE
    # ──────────────────────────────────────────

    def _update(self, dt: float):
        self.t_global += dt
        mouse_pos = pygame.mouse.get_pos()
        self.transition.update()

        # update clouds always
        for c in self.clouds:
            c.update()

        # update float texts and notifs
        for ft in self.float_texts + self._notifs:
            ft.update()
        self.float_texts = [f for f in self.float_texts if f.alive]
        self._notifs      = [n for n in self._notifs if n.alive]

        # button hovers
        if self.state == State.LOADING:
            self.load_timer += dt
            if self.load_timer >= 2.5:
                self.load_done = True
                self.transition.fade_in()

        elif self.state == State.MAIN_MENU:
            for btn in self.menu_buttons:
                btn.update(mouse_pos, dt)

        elif self.state == State.PAUSED:
            for btn in self.pause_buttons:
                btn.update(mouse_pos, dt)

        elif self.state == State.GAME_OVER:
            for btn in self.gameover_btns:
                btn.update(mouse_pos, dt)
            self.particles.update()

        elif self.state == State.VICTORY:
            for btn in self.victory_btns:
                btn.update(mouse_pos, dt)
            self.particles.update()
            # confetti
            if random.random() < 0.4:
                self.particles.burst(
                    random.randint(0, SCREEN_W), -10,
                    random.choice([C_GOLD, C_PINK, C_CYAN, C_GREEN, C_PURPLE]),
                    count=3, speed_range=(1,3), life=90
                )

        elif self.state == State.LEVEL_SEL:
            for btn in self.level_sel_btns:
                btn.update(mouse_pos, dt)
            self.btn_back.update(mouse_pos, dt)

        elif self.state == State.SHOP:
            for btn in self.shop_buy_btns:
                btn.update(mouse_pos, dt)
            self.btn_back.update(mouse_pos, dt)

        elif self.state in (State.SETTINGS, State.HIGH_SCORES,
                             State.STATS, State.ACHIEVEMENTS):
            self.btn_back.update(mouse_pos, dt)
            if self.state == State.SETTINGS:
                self.btn_toggle_sound.update(mouse_pos, dt)

        elif self.state == State.PLAYING:
            self._update_gameplay(dt)

    def _update_gameplay(self, dt: float):
        keys = pygame.key.get_pressed()
        lv   = self.level_mgr.level

        # power-up time slow
        slow = any(p.name == "time_slow" for p in self.active_powers)
        dt_factor = 0.45 if slow else 1.0
        rainbow   = any(p.name == "rainbow" for p in self.active_powers)
        double_sc = any(p.name == "double_score" for p in self.active_powers)
        magnet    = any(p.name == "magnet" for p in self.active_powers)

        self.basket.magnet_active = magnet

        # update basket
        self.basket.update(keys, dt)

        # screen shake
        if self.shake_time > 0:
            self.shake_time -= dt
            self.screen_shake = random.randint(-5, 5)
        else:
            self.screen_shake = 0

        # spawn new objects
        obj, wind = self.level_mgr.update(dt)
        if obj:
            self.objects.append(obj)

        # magnet attraction
        bx = self.basket.x
        if magnet:
            for o in self.objects:
                if o.obj_type in GOOD_OBJECTS:
                    dist = o.x - bx
                    if abs(dist) < 220:
                        o.x -= dist * 0.04

        # update objects
        for o in self.objects:
            o.update(dt_factor, wind * 0.3)

        # collision detection
        basket_rect = self.basket.get_rect()
        for o in self.objects:
            if not o.alive: continue
            if o.get_rect().colliderect(basket_rect):
                o.alive = False
                o.caught = True
                self._on_catch(o, rainbow, double_sc)

        # missed objects
        for o in self.objects:
            if o.missed and not o.caught:
                if o.obj_type in GOOD_OBJECTS or o.obj_type in POWER_UPS:
                    if o.obj_type in POWER_UPS:
                        pass   # missing power-ups doesn't lose life
                    else:
                        self._on_miss(o)
                o.alive = False

        self.objects = [o for o in self.objects if o.alive]

        # update power-up timers
        for p in self.active_powers:
            p.remaining -= dt
        self.active_powers = [p for p in self.active_powers if p.remaining > 0]

        # update particles
        self.particles.update(dt_factor)

        # check level advance
        if self.score >= lv.required_score:
            if self.level_mgr.advance():
                self.sounds.play("level_up")
                self.sounds.play_bg(f"L{self.level_mgr.current_index+1}")
                self._push_notif(f"** LEVEL {self.level_mgr.level.number}: {self.level_mgr.level.name}!")
                # unlock next level in save
                unlocked = self.save_data.get("unlocked_levels", 1)
                if self.level_mgr.current_index + 1 > unlocked:
                    self.save_data["unlocked_levels"] = self.level_mgr.current_index + 1
            else:
                # completed all levels
                self._end_victory()

        # check game over
        if self.lives <= 0:
            self._end_game()

        # update float texts
        for ft in self.float_texts:
            ft.update()
        self.float_texts = [f for f in self.float_texts if f.alive]

        # check achievements
        self._check_achievements()

    def _on_catch(self, obj: FallingObject, rainbow: bool, double_sc: bool):
        """Handle catching an object."""
        cx, cy = int(obj.x), int(obj.y)

        if obj.obj_type in POWER_UPS:
            self._activate_powerup(obj.obj_type)
            self.sounds.play("powerup")
            self.particles.burst(cx, cy, OBJECT_DATA[obj.obj_type]["color"], 16)
            lbl = OBJECT_DATA[obj.obj_type]["label"]
            self.float_texts.append(FloatText(cx, cy - 20, lbl, C_GOLD, 26))
            return

        pts = OBJECT_DATA[obj.obj_type]["points"]
        if obj.obj_type in BAD_OBJECTS:
            if self.basket.shield:
                self.basket.shield = False
                self._push_notif("Shield blocked damage!")
                self.particles.burst(cx, cy, C_GREEN, 14)
                self.sounds.play("catch_good")
                return
            self.combo = 0
            self.multiplier = 1
            if pts < 0:
                self.score = max(0, self.score + pts)
                self.lives -= 1
                self.shake_time = 0.3
                self.sounds.play("catch_bad")
                self.particles.burst(cx, cy, OBJECT_DATA[obj.obj_type]["color"], 12)
                self.float_texts.append(FloatText(cx, cy-20, str(pts), C_RED, 24))
        else:
            # good object
            self.combo += 1
            self.max_combo = max(self.max_combo, self.combo)
            self.save_data["stats"]["total_caught"] += 1

            # combo multiplier
            self.multiplier = 1
            for threshold, mult in COMBO_THRESHOLDS:
                if self.combo >= threshold:
                    self.multiplier = mult

            base  = pts * self.multiplier
            bonus = base * 2 if double_sc else base
            bonus = bonus * 3 if rainbow else bonus
            self.score += bonus
            coins = max(1, bonus // 10)
            self.coins_earned += coins
            self.save_data["coins"] = self.save_data.get("coins",0) + coins

            color = C_GOLD if bonus > pts else OBJECT_DATA[obj.obj_type]["color"]
            lbl   = f"+{bonus}"
            if self.multiplier > 1:
                lbl += f" x{self.multiplier}"
            self.float_texts.append(FloatText(cx, cy - 20, lbl, color, 26))
            self.particles.sparkle(cx, cy, count=8)
            if self.combo in [5, 10, 20]:
                self.particles.burst(cx, cy, C_GOLD, 20, (2,5), 60)
                self.float_texts.append(FloatText(cx, cy-55,
                    f"COMBO x{self.multiplier}!", C_PINK, 28))
                self.sounds.play("combo")
            else:
                self.sounds.play("catch_good")

        # update high score
        if self.score > self.save_data.get("high_score", 0):
            self.save_data["high_score"] = self.score

    def _on_miss(self, obj: FallingObject):
        self.save_data["stats"]["total_missed"] += 1
        self.combo = 0
        self.multiplier = 1
        if obj.obj_type == ObjType.CRYSTAL or obj.obj_type == ObjType.GOLDEN_FRUIT:
            self.lives -= 1
            self.shake_time = 0.2
            self.sounds.play("miss")
            self._push_notif("Rare item missed! -1 Life")

    def _activate_powerup(self, ot: ObjType):
        name_map = {
            ObjType.MAGNET: "magnet", ObjType.TIME_SLOW: "time_slow",
            ObjType.DOUBLE_SCORE: "double_score", ObjType.SHIELD: "shield",
            ObjType.RAINBOW: "rainbow",
        }
        name = name_map[ot]
        dur  = {"magnet":8,"time_slow":7,"double_score":10,"shield":999,"rainbow":6}[name]
        # remove existing same type
        self.active_powers = [p for p in self.active_powers if p.name != name]
        if name == "shield":
            self.basket.shield = True
        else:
            self.active_powers.append(ActivePowerUp(name, dur, dur))
        self._push_notif(f"Power-up: {OBJECT_DATA[ot]['label']} activated!")

    def _end_game(self):
        self.sounds.play("game_over")
        self.sounds.stop_bg()
        write_save(self.save_data)
        self.state = State.GAME_OVER
        # big explosion
        for _ in range(5):
            self.particles.burst(
                random.randint(100, SCREEN_W-100),
                random.randint(100, SCREEN_H-100),
                random.choice([C_RED, C_PURPLE, (200,100,50)]),
                count=18, speed_range=(2,6), life=80
            )

    def _end_victory(self):
        self.sounds.play("level_up")
        write_save(self.save_data)
        self.state = State.VICTORY

    def _push_notif(self, text: str):
        y = SCREEN_H - 120 - len(self._notifs) * 35
        self._notifs.append(FloatText(SCREEN_W//2, y, text, C_CYAN, 22))

    def _check_achievements(self):
        ctx = {
            "total_caught": self.save_data["stats"]["total_caught"],
            "max_combo": self.max_combo,
            "game_score": self.score,
            "level_reached": self.level_mgr.current_index + 1,
            "coins": self.save_data.get("coins", 0),
        }
        earned = self.save_data.get("achievements", [])
        for ach in ACHIEVEMENTS:
            if ach["id"] not in earned:
                try:
                    if ach["condition"](ctx):
                        earned.append(ach["id"])
                        self.save_data["achievements"] = earned
                        self._push_notif(f"ACHIEVEMENT: {ach['name']}!")
                        self.sounds.play("combo")
                except Exception:
                    pass

    # ──────────────────────────────────────────
    #  DRAW
    # ──────────────────────────────────────────

    def _draw(self):
        surf = self.screen
        ox = self.screen_shake if self.state == State.PLAYING else 0

        if self.state == State.LOADING:
            self._draw_loading(surf)
        elif self.state == State.MAIN_MENU:
            self._draw_bg(surf, 0, ox)
            self._draw_menu(surf)
        elif self.state == State.PLAYING:
            self._draw_bg(surf, self.level_mgr.current_index, ox)
            self._draw_game(surf, ox)
        elif self.state == State.PAUSED:
            self._draw_bg(surf, self.level_mgr.current_index, 0)
            self._draw_game(surf, 0)
            self._draw_pause(surf)
        elif self.state == State.GAME_OVER:
            self._draw_bg(surf, self.level_mgr.current_index, 0)
            self.particles.draw(surf)
            self._draw_gameover(surf)
        elif self.state == State.VICTORY:
            self._draw_bg(surf, self.level_mgr.current_index, 0)
            self.particles.draw(surf)
            self._draw_victory(surf)
        elif self.state == State.LEVEL_SEL:
            self._draw_bg(surf, 0, 0)
            self._draw_levelsel(surf)
        elif self.state == State.SHOP:
            self._draw_bg(surf, 0, 0)
            self._draw_shop(surf)
        elif self.state == State.SETTINGS:
            self._draw_bg(surf, 0, 0)
            self._draw_settings(surf)
        elif self.state == State.HIGH_SCORES:
            self._draw_bg(surf, 0, 0)
            self._draw_highscores(surf)
        elif self.state == State.STATS:
            self._draw_bg(surf, 0, 0)
            self._draw_stats(surf)
        elif self.state == State.ACHIEVEMENTS:
            self._draw_bg(surf, 0, 0)
            self._draw_achievements(surf)

        # draw transition overlay last
        self.transition.draw(surf)

    # ── BACKGROUND ──

    def _draw_bg(self, surf, level_idx: int, ox: int = 0):
        """Draw sky gradient + clouds."""
        top = LEVEL_SKIES[min(level_idx, len(LEVEL_SKIES)-1)][0]
        bot = LEVEL_SKIES[min(level_idx, len(LEVEL_SKIES)-1)][1]
        for y in range(SCREEN_H):
            t = y / SCREEN_H
            col = lerp_color(top, bot, t)
            pygame.draw.line(surf, col, (0, y), (SCREEN_W, y))

        # distant mountains / hills
        self._draw_hills(surf, level_idx)

        # clouds
        for c in self.clouds:
            c.draw(surf)

        # ground strip
        gc = [C_GRASS, (60,140,60), (40,100,40), (30,60,80), (20,30,60)][level_idx % 5]
        pygame.draw.rect(surf, gc, (0, SCREEN_H - 45, SCREEN_W, 45))
        pygame.draw.rect(surf, (*gc, 180), (0, SCREEN_H - 50, SCREEN_W, 8))

    def _draw_hills(self, surf, level_idx):
        colors = [
            (150, 210, 150), (120, 190, 120),
            (100, 160, 100), (60, 100, 140),
            (50, 30, 80)
        ]
        col = colors[level_idx % len(colors)]
        alpha = 160
        s = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        # two layers of sinusoidal hills
        for layer, (amplitude, freq, ybase, a) in enumerate([
            (60, 0.008, SCREEN_H-100, 100),
            (40, 0.012, SCREEN_H-80,  80),
        ]):
            pts = [(0, SCREEN_H)]
            for x in range(0, SCREEN_W+2, 4):
                y = ybase - int(amplitude * math.sin(x * freq + layer * 2 + self.t_global*0.02))
                pts.append((x, y))
            pts.append((SCREEN_W, SCREEN_H))
            pygame.draw.polygon(s, (*col, a), pts)
        surf.blit(s, (0,0))

    # ── LOADING ──

    def _draw_loading(self, surf: pygame.Surface):
        surf.fill((20, 20, 40))
        t = self.load_timer / 2.5
        # animated title
        scale = 1.0 + 0.05 * math.sin(self.t_global * 3)
        tx = self.font_title.render("Sky Harvest", True, C_GOLD)
        w2, h2 = int(tx.get_width()*scale), int(tx.get_height()*scale)
        tx2 = pygame.transform.scale(tx, (w2, h2))
        surf.blit(tx2, tx2.get_rect(center=(SCREEN_W//2, SCREEN_H//2 - 60)))
        tx3 = self.font_med.render("Ghibli Dreams", True, C_PINK)
        surf.blit(tx3, tx3.get_rect(center=(SCREEN_W//2, SCREEN_H//2)))

        # progress bar
        bw = 300
        bx = SCREEN_W//2 - bw//2
        by = SCREEN_H//2 + 60
        draw_rounded_rect(surf, (60,60,80), (bx, by, bw, 18), 9)
        fill_w = int(bw * min(t, 1.0))
        if fill_w > 0:
            draw_rounded_rect(surf, C_GOLD, (bx, by, fill_w, 18), 9)
        pct = self.font_small.render(f"Loading... {int(min(t,1)*100)}%", True, C_WHITE)
        surf.blit(pct, pct.get_rect(center=(SCREEN_W//2, by + 35)))

        # floating particles
        if random.random() < 0.3:
            self.particles.sparkle(
                random.randint(0, SCREEN_W),
                random.randint(SCREEN_H//2+80, SCREEN_H),
                count=2
            )
        self.particles.update()
        self.particles.draw(surf)

    # ── MAIN MENU ──

    def _draw_menu(self, surf: pygame.Surface):
        # Logo area
        draw_rounded_rect(surf, (10,10,30), (SCREEN_W//2 - 200, 30, 400, 200), 20, 180)

        # animated title
        s = 1.0 + 0.03*math.sin(self.t_global*2)
        tx = self.font_title.render("Sky Harvest", True, C_GOLD)
        w2 = int(tx.get_width()*s); h2 = int(tx.get_height()*s)
        tx2 = pygame.transform.scale(tx, (w2, h2))
        surf.blit(tx2, tx2.get_rect(center=(SCREEN_W//2, 100)))

        sub = self.font_med.render("Ghibli Dreams", True, C_PINK)
        surf.blit(sub, sub.get_rect(center=(SCREEN_W//2, 160)))

        # high score badge
        hs = self.save_data.get("high_score", 0)
        hs_txt = self.font_small.render(f"Best: {hs}", True, C_GOLD)
        surf.blit(hs_txt, hs_txt.get_rect(center=(SCREEN_W//2, 210)))

        for btn in self.menu_buttons:
            btn.draw(surf)

        # daily notice
        if self._daily_notice:
            dn = self.font_small.render(self._daily_notice, True, C_GOLD)
            surf.blit(dn, dn.get_rect(center=(SCREEN_W//2, SCREEN_H - 20)))

        # coins
        c_txt = self.font_small.render(f"Coins: {self.save_data.get('coins', 0)}", True, C_GOLD)
        surf.blit(c_txt, (SCREEN_W - 110, 12))

        self._draw_notifs(surf)
        self.particles.draw(surf)

    # ── GAME HUD ──

    def _draw_game(self, surf: pygame.Surface, ox: int):
        dx = ox

        # draw objects
        for o in self.objects:
            o.draw(surf)

        # basket
        self.basket.draw(surf)

        # particles & float texts
        self.particles.draw(surf)
        for ft in self.float_texts:
            ft.draw(surf)

        # ── HUD ──
        self._draw_hud(surf)
        self._draw_notifs(surf)

    def _draw_hud(self, surf: pygame.Surface):
        lv = self.level_mgr.level

        # top bar
        draw_rounded_rect(surf, (10,10,30), (0, 0, SCREEN_W, 58), 0, 200)

        # Score
        sc_txt = self.font_hud.render(f"SCORE  {self.score}", True, C_GOLD)
        surf.blit(sc_txt, (20, 10))

        # High score
        hs_txt = self.font_small.render(f"BEST {self.save_data.get('high_score',0)}", True, (200,200,150))
        surf.blit(hs_txt, (20, 36))

        # Level
        lv_txt = self.font_hud.render(f"LEVEL {lv.number}: {lv.name}", True, C_CYAN)
        surf.blit(lv_txt, lv_txt.get_rect(midtop=(SCREEN_W//2, 8)))

        # Progress bar to next level
        prog = min(self.score / max(lv.required_score, 1), 1.0)
        bw   = 200
        bx   = SCREEN_W//2 - bw//2
        draw_rounded_rect(surf, (50,50,70), (bx, 38, bw, 12), 6)
        if prog > 0:
            draw_rounded_rect(surf, C_CYAN, (bx, 38, int(bw*prog), 12), 6)
        prg_lbl = self.font_small.render(f"{self.score}/{lv.required_score}", True, C_WHITE)
        surf.blit(prg_lbl, prg_lbl.get_rect(midtop=(SCREEN_W//2, 52)))

        # Lives (hearts)
        for i in range(3):
            col = C_RED if i < self.lives else (60, 40, 60)
            pygame.draw.circle(surf, col, (SCREEN_W - 120 + i*36, 22), 14)
            pygame.draw.circle(surf, C_WHITE if i < self.lives else (80,60,80),
                               (SCREEN_W - 120 + i*36, 22), 14, 2)

        # Combo
        if self.combo >= 3:
            combo_col = C_PINK if self.multiplier > 1 else C_WHITE
            cm_txt = self.font_hud.render(f"COMBO x{self.combo} [{self.multiplier}x]", True, combo_col)
            surf.blit(cm_txt, cm_txt.get_rect(midtop=(SCREEN_W//2, 60)))

        # Active power-ups panel
        if self.active_powers:
            px = SCREEN_W - 170
            py = 70
            for p in self.active_powers:
                draw_rounded_rect(surf, (30,30,60), (px, py, 155, 26), 8, 200)
                name_map = {"magnet":"[M] Magnet","time_slow":"[T] Slow",
                            "double_score":"[x2] Double","rainbow":"[R] Frenzy"}
                lbl = name_map.get(p.name, p.name)
                tx = self.font_small.render(lbl, True, C_WHITE)
                surf.blit(tx, (px+5, py+4))
                # timer bar
                bw2 = int(140 * p.fraction)
                draw_rounded_rect(surf, C_CYAN, (px+5, py+22, bw2, 4), 2)
                py += 32

        # Coins earned this session
        c_txt = self.font_small.render(f"Coins: {self.coins_earned}", True, C_GOLD)
        surf.blit(c_txt, (SCREEN_W - 80, SCREEN_H - 30))

    # ── PAUSE SCREEN ──

    def _draw_pause(self, surf: pygame.Surface):
        # dim
        dim = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 140))
        surf.blit(dim, (0,0))

        draw_rounded_rect(surf, (15,15,40), (SCREEN_W//2-170, 200, 340, 270), 20, 230)
        draw_text_centered(surf, "  PAUSED", self.font_big, C_WHITE, SCREEN_W//2, 240)
        for btn in self.pause_buttons:
            btn.draw(surf)

    # ── GAME OVER ──

    def _draw_gameover(self, surf: pygame.Surface):
        dim = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        dim.fill((0,0,0,150))
        surf.blit(dim, (0,0))

        draw_rounded_rect(surf, (60,10,20), (SCREEN_W//2-220, 140, 440, 420), 20, 230)
        draw_text_centered(surf, "GAME OVER", self.font_big, C_RED, SCREEN_W//2, 185)

        hs = self.save_data.get("high_score", 0)
        lines = [
            (f"Score:  {self.score}", C_GOLD),
            (f"Best:   {hs}", C_WHITE),
            (f"Coins: +{self.coins_earned}", C_GOLD),
            (f"Combo:  x{self.max_combo}", C_PINK),
            (f"Level reached:  {self.level_mgr.current_index+1}", C_CYAN),
        ]
        for i, (txt, col) in enumerate(lines):
            draw_text_centered(surf, txt, self.font_med, col, SCREEN_W//2, 240 + i*38)

        for btn in self.gameover_btns:
            btn.draw(surf)
        self._draw_notifs(surf)

    # ── VICTORY ──

    def _draw_victory(self, surf: pygame.Surface):
        dim = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        dim.fill((0,0,0,100))
        surf.blit(dim, (0,0))

        draw_rounded_rect(surf, (10,50,20), (SCREEN_W//2-220, 130, 440, 430), 20, 230)

        # animated star burst
        for i in range(8):
            a = math.tau*i/8 + self.t_global
            px = SCREEN_W//2 + int(math.cos(a)*100)
            py = 190 + int(math.sin(a)*40)
            pygame.draw.circle(surf, C_GOLD, (px, py), 4)

        draw_text_centered(surf, "** LEVEL CLEAR! **", self.font_big, C_GOLD, SCREEN_W//2, 185)

        hs = self.save_data.get("high_score", 0)
        lines = [
            (f"Score:  {self.score}", C_GOLD),
            (f"Best:   {hs}", C_WHITE),
            (f"Coins: +{self.coins_earned}", C_GOLD),
            (f"Max Combo:  x{self.max_combo}", C_PINK),
        ]
        for i, (txt, col) in enumerate(lines):
            draw_text_centered(surf, txt, self.font_med, col, SCREEN_W//2, 240 + i*38)

        next_i = self.level_mgr.current_index + 1
        if next_i < len(LEVELS):
            nxt = self.font_small.render(f"Next: {LEVELS[next_i].name}", True, C_CYAN)
            surf.blit(nxt, nxt.get_rect(center=(SCREEN_W//2, 420)))
        else:
            end = self.font_med.render("ALL LEVELS COMPLETE!", True, C_GOLD)
            surf.blit(end, end.get_rect(center=(SCREEN_W//2, 420)))
            # hide next btn
            self.btn_next_level.text = "MAIN MENU"

        for btn in self.victory_btns:
            btn.draw(surf)
        self._draw_notifs(surf)

    # ── LEVEL SELECT ──

    def _draw_levelsel(self, surf: pygame.Surface):
        draw_rounded_rect(surf, (10,10,30), (50, 60, SCREEN_W-100, SCREEN_H-130), 20, 210)
        draw_text_centered(surf, "SELECT LEVEL", self.font_big, C_GOLD, SCREEN_W//2, 100)
        unlocked = self.save_data.get("unlocked_levels", 1)
        for i, (btn, lv) in enumerate(zip(self.level_sel_btns, LEVELS)):
            locked = i >= unlocked
            orig_col = btn.color
            btn.color = (60,60,80) if locked else C_CYAN
            btn.draw(surf)
            btn.color = orig_col
            if locked:
                lk = self.font_small.render("[X]", True, C_WHITE)
                surf.blit(lk, lk.get_rect(center=btn.rect.center))
            else:
                stars = "*" * min(i+1, 3)
                st = self.font_small.render(stars, True, C_GOLD)
                surf.blit(st, st.get_rect(midtop=(btn.rect.centerx, btn.rect.bottom+2)))
        self.btn_back.draw(surf)

    # ── SHOP ──

    def _draw_shop(self, surf: pygame.Surface):
        draw_rounded_rect(surf, (10,10,30), (50, 50, SCREEN_W-100, SCREEN_H-100), 20, 210)
        draw_text_centered(surf, "BASKET SHOP", self.font_big, C_GOLD, SCREEN_W//2, 90)
        coins_txt = self.font_med.render(f"Your Coins: {self.save_data.get('coins',0)} coins", True, C_GOLD)
        surf.blit(coins_txt, coins_txt.get_rect(center=(SCREEN_W//2, 130)))

        unlocked = self.save_data.get("unlocked_skins", [0])
        active   = self.save_data.get("active_skin", 0)

        for i, (sk, btn) in enumerate(zip(BASKET_SKINS, self.shop_buy_btns)):
            by = 205 + i * 80
            # preview circle
            pygame.draw.circle(surf, sk["color"], (130, by+15), 22)
            pygame.draw.circle(surf, sk["rim"],   (130, by+15), 22, 4)

            name_col = C_GOLD if i == active else C_WHITE
            nm = self.font_med.render(sk["name"], True, name_col)
            surf.blit(nm, (165, by))

            if i in unlocked:
                btn.text  = "EQUIPPED" if i == active else "EQUIP"
                btn.color = C_GREEN if i == active else (80,180,130)
            else:
                btn.text  = f"UNLOCK  {sk['cost']} coins"
                btn.color = C_GOLD if self.save_data.get("coins",0) >= sk["cost"] else (100,80,60)
            btn.draw(surf)
        self.btn_back.draw(surf)

    # ── SETTINGS ──

    def _draw_settings(self, surf: pygame.Surface):
        draw_rounded_rect(surf, (10,10,30), (SCREEN_W//2-220, 100, 440, 450), 20, 210)
        draw_text_centered(surf, "SETTINGS", self.font_big, C_WHITE, SCREEN_W//2, 145)
        self.btn_toggle_sound.draw(surf)
        # FPS info
        fps_txt = self.font_small.render(f"FPS: {int(self.clock.get_fps())}", True, C_WHITE)
        surf.blit(fps_txt, fps_txt.get_rect(center=(SCREEN_W//2, 380)))
        ver = self.font_small.render("Sky Harvest v1.0 - Ghibli Dreams", True, (150,150,170))
        surf.blit(ver, ver.get_rect(center=(SCREEN_W//2, 420)))
        self.btn_back.draw(surf)

    # ── HIGH SCORES ──

    def _draw_highscores(self, surf: pygame.Surface):
        draw_rounded_rect(surf, (10,10,30), (SCREEN_W//2-230, 80, 460, 500), 20, 210)
        draw_text_centered(surf, "HIGH SCORES", self.font_big, C_GOLD, SCREEN_W//2, 125)
        hs = self.save_data.get("high_score", 0)
        entries = [("All-time Best", str(hs), C_GOLD),
                   ("Coins Collected", str(self.save_data.get("coins", 0)), C_GOLD),
                   ("Total Caught", str(self.save_data["stats"]["total_caught"]), C_GREEN),
                   ("Games Played",  str(self.save_data["stats"]["games_played"]), C_CYAN)]
        for i, (label, val, col) in enumerate(entries):
            draw_rounded_rect(surf, (30,30,60), (SCREEN_W//2-200, 175+i*80, 400, 60), 12, 180)
            draw_text_centered(surf, label, self.font_med, C_WHITE, SCREEN_W//2-60, 196+i*80)
            draw_text_centered(surf, val,   self.font_big, col,     SCREEN_W//2+100, 193+i*80)
        self.btn_back.draw(surf)

    # ── STATS ──

    def _draw_stats(self, surf: pygame.Surface):
        draw_rounded_rect(surf, (10,10,30), (SCREEN_W//2-230, 80, 460, 540), 20, 210)
        draw_text_centered(surf, "STATISTICS", self.font_big, C_CYAN, SCREEN_W//2, 125)
        st = self.save_data["stats"]
        total = max(1, st["total_caught"] + st["total_missed"])
        acc   = int(st["total_caught"] / total * 100)
        rows = [
            ("Items Caught",   str(st["total_caught"]),  C_GREEN),
            ("Items Missed",   str(st["total_missed"]),  C_RED),
            ("Accuracy",       f"{acc}%",                C_GOLD),
            ("Games Played",   str(st["games_played"]),  C_CYAN),
            ("Coins Owned",    str(self.save_data.get("coins",0)), C_GOLD),
            ("Achievements",   f"{len(self.save_data.get('achievements',[]))}/{len(ACHIEVEMENTS)}", C_PINK),
        ]
        for i, (label, val, col) in enumerate(rows):
            by = 170 + i * 68
            draw_rounded_rect(surf, (30,30,60), (SCREEN_W//2-200, by, 400, 56), 12, 170)
            lbl = self.font_med.render(label, True, C_WHITE)
            surf.blit(lbl, (SCREEN_W//2 - 185, by+14))
            v   = self.font_big.render(val,   True, col)
            surf.blit(v,   v.get_rect(midright=(SCREEN_W//2+195, by+28)))
        self.btn_back.draw(surf)

    # ── ACHIEVEMENTS ──

    def _draw_achievements(self, surf: pygame.Surface):
        draw_rounded_rect(surf, (10, 10, 30), (40, 60, SCREEN_W - 80, SCREEN_H - 110), 20, 215)
        draw_text_centered(surf, "ACHIEVEMENTS", self.font_big, C_GOLD, SCREEN_W // 2, 100)

        earned = self.save_data.get("achievements", [])
        cols   = 2
        card_w = 360
        card_h = 62
        pad_x  = (SCREEN_W - cols * card_w - (cols - 1) * 16) // 2
        for idx, ach in enumerate(ACHIEVEMENTS):
            col_i  = idx % cols
            row_i  = idx // cols
            cx     = pad_x + col_i * (card_w + 16)
            cy     = 140 + row_i * (card_h + 10)
            done   = ach["id"] in earned
            bg_col = (25, 60, 35) if done else (30, 30, 55)
            border = C_GOLD if done else (70, 70, 100)
            draw_rounded_rect(surf, bg_col, (cx, cy, card_w, card_h), 12, 210)
            # border glow
            s2 = pygame.Surface((card_w, card_h), pygame.SRCALPHA)
            pygame.draw.rect(s2, (*border, 180), (0, 0, card_w, card_h), 2, border_radius=12)
            surf.blit(s2, (cx, cy))
            # icon
            icon = "[Y]" if done else "[X]"
            ic   = self.font_med.render(icon, True, C_GOLD if done else (100, 100, 120))
            surf.blit(ic, (cx + 8, cy + card_h // 2 - ic.get_height() // 2))
            # text
            nm = self.font_med.render(ach["name"], True, C_GOLD if done else C_WHITE)
            surf.blit(nm, (cx + 44, cy + 8))
            ds = self.font_small.render(ach["desc"], True, (180, 220, 180) if done else (140, 140, 170))
            surf.blit(ds, (cx + 44, cy + 36))

        count_txt = self.font_small.render(
            f"Earned: {len(earned)} / {len(ACHIEVEMENTS)}", True, C_CYAN)
        surf.blit(count_txt, count_txt.get_rect(center=(SCREEN_W // 2, SCREEN_H - 85)))
        self.btn_back.draw(surf)

    # ── NOTIFS ──

    def _draw_notifs(self, surf: pygame.Surface):
        for n in self._notifs:
            n.draw(surf)

    # ── WEATHER OVERLAY (rain / snow / wind streaks) ──

    def _draw_weather(self, surf: pygame.Surface, level_idx: int):
        """Draw weather effects for levels 4 & 5."""
        if level_idx == 3:
            # Level 4 — rain
            for _ in range(18):
                x  = random.randint(0, SCREEN_W)
                y  = random.randint(0, SCREEN_H)
                ln = random.randint(8, 18)
                s  = pygame.Surface((4, ln + 4), pygame.SRCALPHA)
                pygame.draw.line(s, (180, 200, 255, 80), (2, 0), (0, ln), 1)
                surf.blit(s, (x, y))
        elif level_idx == 4:
            # Level 5 — heavy rain + lightning flash
            for _ in range(40):
                x  = random.randint(0, SCREEN_W)
                y  = random.randint(0, SCREEN_H)
                ln = random.randint(12, 28)
                s  = pygame.Surface((4, ln + 4), pygame.SRCALPHA)
                pygame.draw.line(s, (160, 180, 255, 110), (2, 0), (0, ln), 2)
                surf.blit(s, (x, y))
            # occasional lightning flash
            if random.random() < 0.008:
                fl = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
                fl.fill((255, 255, 255, 40))
                surf.blit(fl, (0, 0))

    # ── WIND INDICATOR ──

    def _draw_wind_indicator(self, surf: pygame.Surface, wind: float):
        """Show wind direction/strength when active."""
        if abs(wind) < 0.05:
            return
        cx, cy = SCREEN_W // 2, SCREEN_H - 28
        strength = clamp(abs(wind) / 1.5, 0, 1.0)
        arrow_len = int(60 * strength)
        direction = 1 if wind > 0 else -1
        col = (150, 200, 255, int(180 * strength))
        s   = pygame.Surface((200, 30), pygame.SRCALPHA)
        mid = 100
        # shaft
        pygame.draw.line(s, col, (mid, 15),
                         (mid + direction * arrow_len, 15), 3)
        # arrowhead
        tip = mid + direction * arrow_len
        pygame.draw.polygon(s, col, [
            (tip, 15),
            (tip - direction * 10, 8),
            (tip - direction * 10, 22),
        ])
        lbl = self.font_small.render(
            f"{'R' if wind > 0 else 'L'} Wind  {abs(wind):.1f}", True, (180, 210, 255))
        s.blit(lbl, lbl.get_rect(center=(mid, 15)))
        surf.blit(s, (cx - 100, cy - 15))

    # ── BOSS RAIN WARNING (Level 5 flavour) ──

    def _draw_boss_rain_warning(self, surf: pygame.Surface):
        """Pulsing 'BOSS RAIN' banner for level 5."""
        if self.level_mgr.current_index < 4:
            return
        alpha = int(128 + 127 * math.sin(self.t_global * 3))
        s = pygame.Surface((320, 40), pygame.SRCALPHA)
        pygame.draw.rect(s, (120, 0, 0, alpha), (0, 0, 320, 40), border_radius=10)
        surf.blit(s, (SCREEN_W // 2 - 160, 62))
        lbl = self.font_hud.render("STARFALL FRENZY - BOSS RAIN!", True,
                                   (255, int(100 + 155 * abs(math.sin(self.t_global * 2))), 80))
        surf.blit(lbl, lbl.get_rect(center=(SCREEN_W // 2, 82)))

    # ── COMBO RING ANIMATION ──

    def _draw_combo_ring(self, surf: pygame.Surface):
        """Expanding ring around basket on high combos."""
        if self.combo < 5 or not self.basket:
            return
        bx, by = self.basket.x, self.basket.y + self.basket.H // 2
        phase  = (self.t_global * 3) % 1.0
        radius = int(50 + phase * 80)
        alpha  = int(200 * (1 - phase))
        col    = {1: C_WHITE, 2: C_GOLD, 3: C_PINK, 5: C_PURPLE}.get(
            self.multiplier, C_CYAN)
        s = pygame.Surface((radius * 2 + 4, radius * 2 + 4), pygame.SRCALPHA)
        pygame.draw.circle(s, (*col, alpha), (radius + 2, radius + 2), radius, 3)
        surf.blit(s, (int(bx) - radius - 2, int(by) - radius - 2))

    # ── STARFIELD (level 5 background) ──

    def _draw_starfield(self, surf: pygame.Surface):
        """Twinkling stars for level 5."""
        if self.level_mgr.current_index < 4:
            return
        random.seed(42)
        for _ in range(60):
            sx  = random.randint(0, SCREEN_W)
            sy  = random.randint(0, SCREEN_H - 160)
            twinkle = abs(math.sin(self.t_global * random.uniform(1, 3) + random.uniform(0, 6)))
            a   = int(50 + 205 * twinkle)
            r   = random.randint(1, 3)
            s2  = pygame.Surface((r * 2 + 2, r * 2 + 2), pygame.SRCALPHA)
            pygame.draw.circle(s2, (255, 255, 200, a), (r + 1, r + 1), r)
            surf.blit(s2, (sx - r, sy - r))
        random.seed()  # restore randomness


# ─────────────────────────────────────────────
#  PATCH: override _draw_bg to inject weather & stars
# ─────────────────────────────────────────────

_orig_draw_bg = Game._draw_bg

def _patched_draw_bg(self, surf, level_idx, ox=0):
    _orig_draw_bg(self, surf, level_idx, ox)
    self._draw_starfield(surf)
    if self.state == State.PLAYING:
        self._draw_weather(surf, level_idx)

Game._draw_bg = _patched_draw_bg

# ─────────────────────────────────────────────
#  PATCH: override _draw_game to add extras
# ─────────────────────────────────────────────

_orig_draw_game = Game._draw_game

def _patched_draw_game(self, surf, ox):
    _orig_draw_game(self, surf, ox)
    # wind indicator
    if self.level_mgr.level.wind != 0 or self.level_mgr.current_wind != 0:
        total_wind = self.level_mgr.level.wind + self.level_mgr.current_wind
        self._draw_wind_indicator(surf, total_wind)
    # boss rain banner
    self._draw_boss_rain_warning(surf)
    # combo ring
    self._draw_combo_ring(surf)

Game._draw_game = _patched_draw_game

# ─────────────────────────────────────────────
#  PATCH: wire Achievements screen into event handler
# ─────────────────────────────────────────────

_orig_handle_event = Game._handle_event

def _patched_handle_event(self, e):
    _orig_handle_event(self, e)
    # Add achievements button to stats screen
    if self.state == State.STATS:
        if hasattr(self, '_btn_ach') and self._btn_ach.is_clicked(e):
            self.state = State.ACHIEVEMENTS
            self.sounds.play("click")

Game._handle_event = _patched_handle_event

# ─────────────────────────────────────────────
#  PATCH: add achievements button to stats screen
# ─────────────────────────────────────────────

_orig_build_menus = Game._build_menus

def _patched_build_menus(self):
    _orig_build_menus(self)
    self._btn_ach = Button("ACHIEVEMENTS", SCREEN_W // 2, 620, 240, 48,
                           C_PURPLE, C_WHITE, 22)

Game._build_menus = _patched_build_menus

# ─────────────────────────────────────────────
#  PATCH: draw achievements button on stats screen
# ─────────────────────────────────────────────

_orig_draw_stats = Game._draw_stats

def _patched_draw_stats(self, surf):
    _orig_draw_stats(self, surf)
    if hasattr(self, '_btn_ach'):
        self._btn_ach.update(pygame.mouse.get_pos(), 1 / FPS)
        self._btn_ach.draw(surf)

Game._draw_stats = _patched_draw_stats

# ─────────────────────────────────────────────
#  PATCH: fix _draw — route ACHIEVEMENTS state
# ─────────────────────────────────────────────

_orig_draw = Game._draw

def _patched_draw(self, *args, **kwargs):
    surf = self.screen
    ox   = self.screen_shake if self.state == State.PLAYING else 0
    if self.state == State.ACHIEVEMENTS:
        self._draw_bg(surf, 0, 0)
        self._draw_achievements(surf)
        self.transition.draw(surf)
    else:
        _orig_draw(self, *args, **kwargs)

Game._draw = _patched_draw

# ─────────────────────────────────────────────
#  PATCH: rainbow frenzy — burst extra objects
# ─────────────────────────────────────────────

_orig_update_gameplay = Game._update_gameplay

def _patched_update_gameplay(self, dt):
    _orig_update_gameplay(self, dt)
    # during rainbow frenzy, occasionally spawn bonus gold stars
    if any(p.name == "rainbow" for p in self.active_powers):
        if random.random() < 0.04:
            from_x = random.randint(30, SCREEN_W - 30)
            bonus  = FallingObject(ObjType.STAR, from_x,
                                   self.level_mgr.level.base_speed * 0.7,
                                   self.level_mgr.current_index)
            self.objects.append(bonus)
            self.particles.sparkle(from_x, 0, count=5)

Game._update_gameplay = _patched_update_gameplay

# ─────────────────────────────────────────────
#  PATCH: main menu — add achievements shortcut
# ─────────────────────────────────────────────

_orig_draw_menu = Game._draw_menu

def _patched_draw_menu(self, surf):
    _orig_draw_menu(self, surf)
    # small label in corner linking to achievements
    ach_earned = len(self.save_data.get("achievements", []))
    ach_lbl = self.font_small.render(f"Achievements: {ach_earned}/{len(ACHIEVEMENTS)}", True, C_PURPLE)
    surf.blit(ach_lbl, (12, SCREEN_H - 40))

Game._draw_menu = _patched_draw_menu

# ─────────────────────────────────────────────
#  PATCH: on-catch — emit trail from basket rim
# ─────────────────────────────────────────────

_orig_on_catch = Game._on_catch

def _patched_on_catch(self, obj, rainbow, double_sc):
    _orig_on_catch(self, obj, rainbow, double_sc)
    # sparkle trail from basket position
    if obj.obj_type in GOOD_OBJECTS:
        col = OBJECT_DATA[obj.obj_type]["color"]
        for _ in range(4):
            self.particles.trail(self.basket.x + random.randint(-20, 20),
                                 self.basket.y + 5, col)

Game._on_catch = _patched_on_catch

# ─────────────────────────────────────────────
#  PATCH: game-over coins → save immediately
# ─────────────────────────────────────────────

_orig_end_game = Game._end_game

def _patched_end_game(self):
    self.save_data["stats"]["total_missed"] = self.save_data["stats"].get("total_missed", 0)
    write_save(self.save_data)
    _orig_end_game(self)

Game._end_game = _patched_end_game

# ─────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────

if __name__ == "__main__":
    import traceback
    try:
        game = Game()
        game.run()
    except KeyboardInterrupt:
        pygame.quit()
        sys.exit(0)
    except Exception as _fatal:
        # Keep window open so user can read the error
        print("\n" + "="*60)
        print("FATAL ERROR - Sky Harvest crashed:")
        print("="*60)
        traceback.print_exc()
        print("="*60)
        print("Press ENTER to exit...")
        try:
            input()
        except Exception:
            pass
        try:
            pygame.quit()
        except Exception:
            pass
        sys.exit(1)

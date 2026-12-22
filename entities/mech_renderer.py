"""Articulated shop robots. Joint and cut coordinates use a 260-unit tile."""
import math
from functools import lru_cache

import pygame

import config

V = pygame.Vector2
# Each limb has a pivot, a hinge and an outline. Far limbs are drawn first.
# Order: torso, rear arm, rear leg, front leg, front arm, fist center.
RIGS = {
    "blaze": (
        [(110,0),(171,0),(174,72),(166,114),(148,139),(113,101),(113,46)],
        ((169,56),(180,91),[(161,40),(204,32),(207,142),(175,138),(161,78)]),
        ((155,108),(162,157),[(145,94),(170,105),(177,135),(220,245),(141,243),(136,150)]),
        ((129,103),(111,157),[(113,86),(136,80),(150,109),(128,169),(109,256),(60,256),(77,170),(100,135)]),
        ((102,50),(91,87),[(72,24),(115,22),(133,49),(111,70),(104,109),(113,132),(63,141)]),
        (94,122)),
    "volt": (
        [(80,0),(164,0),(172,63),(153,132),(123,127),(95,59)],
        ((151,54),(159,88),[(142,42),(180,34),(194,143),(167,137),(148,79)]),
        ((144,108),(151,163),[(133,93),(153,105),(159,141),(202,248),(142,245),(126,160)]),
        ((119,104),(102,156),[(107,81),(131,88),(139,116),(109,181),(91,255),(62,255),(72,170)]),
        ((100,48),(85,86),[(56,15),(111,30),(115,58),(94,82),(100,138),(59,141)]),
        (87,121)),
    "titan": (
        [(100,0),(183,0),(182,74),(178,124),(164,153),(104,113),(104,43)],
        ((191,57),(210,94),[(171,28),(217,21),(250,134),(202,160),(180,116),(182,78)]),
        ((166,122),(184,173),[(150,116),(184,112),(209,167),(246,254),(137,254),(151,177)]),
        ((134,119),(105,173),[(116,99),(151,105),(154,142),(123,210),(130,257),(46,257),(64,176),(99,126)]),
        ((93,46),(68,95),[(27,15),(98,0),(129,25),(123,61),(102,87),(108,112),(99,150),(74,163),(20,138)]),
        (86,135)),
    "shade": (
        [(62,5),(149,0),(169,57),(155,136),(109,98),(86,60)],
        ((159,61),(172,96),[(151,41),(201,39),(201,152),(180,149),(149,69)]),
        ((143,113),(155,169),[(133,95),(154,111),(164,163),(218,254),(138,252),(127,165)]),
        ((123,111),(98,166),[(101,91),(132,91),(140,116),(104,203),(98,258),(46,259),(52,186)]),
        ((97,51),(90,91),[(48,47),(113,29),(119,62),(101,90),(100,110),(75,144),(58,140)]),
        (81,127)),
}


@lru_cache(maxsize=1)
def _sheet():
    return pygame.image.load(str(config.ASSETS_DIR / "images/ui/shop_mechs.png")).convert_alpha()


@lru_cache(maxsize=4)
def _parts(key):
    row, col = divmod(tuple(RIGS).index(key), 2)
    side = _sheet().get_width() // 2
    tile = _sheet().subsurface((col * side, row * side, side, side))
    ratio = side / 260

    def cut(outline, top=0, bottom=260):
        mask = pygame.Surface(tile.get_size(), pygame.SRCALPHA)
        mask.set_clip((0, round(top * ratio), side, round((bottom - top) * ratio)))
        pygame.draw.polygon(mask, "white", [V(p) * ratio for p in outline])
        mask.set_clip(None)
        mask.blit(tile, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        # Exclude disconnected shards from neighbouring armour plates.
        solid = pygame.mask.from_surface(mask, 45)
        main = solid.connected_component()
        for offset in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            main.draw(main.copy(), offset)
        mask.blit(main.to_surface(setcolor="white", unsetcolor=(0, 0, 0, 0)),
                  (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        rect = mask.get_bounding_rect(min_alpha=30)
        return mask.subsurface(rect).copy(), V(rect.center) / ratio

    torso, *limbs, fist = RIGS[key]
    parts = []
    for pivot, hinge, outline in limbs:
        parts.append((V(pivot), V(hinge), cut(outline, bottom=hinge[1]+9),
                      cut(outline, top=hinge[1]-9)))
    return cut(torso), parts, V(fist), ratio


@lru_cache(maxsize=128)
def _frame(key, action, phase, strike, weapon, height):
    torso, limbs, fist, ratio = _parts(key)
    scale = height / 250
    canvas = pygame.Surface((round(460 * scale), round(330 * scale)), pygame.SRCALPHA)
    origin = V(94, 32)
    wave = math.sin(phase * math.tau / 20)
    stride = wave if action == "run" else 0
    tuck = math.sin(phase * math.pi / 20) if action == "jump" else 0
    breath = wave if action == "idle" else 0
    # A short wind-up, extension, contact and recovery.
    punch = (0, -0.12, 0.35, 0.86, 1, 0.92, 0.63, 0.28, 0.08)[strike]
    lean = 7 * (action == "run") + 6 * punch + 4 * tuck
    hip = V(132, 111)
    lift = V(0, -2.8 * breath)

    def place(part, pivot, anchor, angle):
        image, center = part
        pos = (origin + anchor + (center - pivot).rotate(angle)) * scale
        image = pygame.transform.rotozoom(image, -angle, scale / ratio)
        canvas.blit(image, image.get_rect(center=(round(pos.x), round(pos.y))))

    def limb(index, upper_angle, lower_angle):
        pivot, hinge, upper, lower = limbs[index]
        anchor = pivot
        if index in (0, 3):
            anchor = hip + (pivot - hip).rotate(lean) + lift
        if index == 3 and weapon != "gun":
            anchor += V(42, 18) * punch
        joint = anchor + (hinge - pivot).rotate(upper_angle)
        place(upper, pivot, anchor, upper_angle)
        place(lower, hinge, joint, lower_angle)
        return joint + (fist - hinge).rotate(lower_angle)

    # Knees fold on the back swing and tuck asymmetrically while airborne.
    if action == "run":
        limb(1, 27 * stride + 7, 20 * stride + 18 + 22 * max(0, stride))
        limb(2, -27 * stride - 21, -20 * stride - 8 + 24 * max(0, -stride))
    else:
        limb(1, 12 * tuck, 47 * tuck)
        limb(2, -65 * tuck, -11 * tuck)
    baseline = canvas.get_bounding_rect(min_alpha=100).bottom
    limb(0, -28 * stride + 20 * punch - 32 * tuck, -40 * stride - 30 * tuck)
    place(torso, hip, hip + lift, lean)
    upper = 31 * stride + 18 * tuck + 3 * breath
    lower = upper - 24 * abs(stride) - 34 * tuck
    if weapon == "gun":
        upper, lower = -45 + 8 * punch, -92 + 8 * punch
    elif strike:
        upper = upper * (1 - punch) - 68 * punch
        lower = lower * (1 - punch) - 86 * punch
    hand = (origin + limb(3, upper, lower)) * scale
    anchor = V((origin.x + hip.x) * scale, baseline + round(20 * tuck * scale))
    bounds = canvas.get_bounding_rect()
    return canvas.subsurface(bounds).copy(), anchor - bounds.topleft, hand - anchor


def draw_mech(surface, key, feet, height, t, facing=1, action="idle", jump=0,
              attack=None, weapon="fist", flash=False):
    phase = int(t * (34 if action == "run" else 9)) % 20
    if action == "jump":
        phase = max(0, min(20, round(jump * 20)))
    strike = 0 if attack is None else min(8, 1 + int(attack * 8))
    sprite, anchor, hand = _frame(key, action, phase, strike, weapon, round(height))
    x, y = feet
    if facing < 0:
        sprite = pygame.transform.flip(sprite, True, False)
    if flash:
        sprite = sprite.copy()
        sprite.fill((85, 65, 40), special_flags=pygame.BLEND_RGB_ADD)
    offset = anchor.x if facing > 0 else sprite.get_width() - anchor.x
    surface.blit(sprite, (round(x - offset), round(y - anchor.y)))
    return x + hand.x * facing, y + hand.y

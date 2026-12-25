import asyncio
import pygame
import math
import random

pygame.init()

# ============================================================
# V19 - WARM PIXEL CHRISTMAS ROOM + SOFTER, MORE BOTANICAL LILIES
# ============================================================
WIDTH, HEIGHT = 405, 720
FPS = 30
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("TNZ | LOVE | YOU - Christmas Gift V19")
clock = pygame.time.Clock()

# ASCII/pixel-like rendering
# Finer character grid preserves lily petals, cat features, and paper folds.
CELL_W, CELL_H = 3, 5
COLS, ROWS = WIDTH // CELL_W, HEIGHT // CELL_H
ASCII_CHARS = " .,:;irsXA253hMHGS#9B&@"
def load_font(candidates, size, bold=False, italic=False):
    # Prefer common Windows Unicode fonts; Arial/Segoe UI cover Vietnamese accents.
    import os
    roots = [os.path.dirname(os.path.abspath(__file__)), r"C:\Windows\Fonts", "/usr/share/fonts/truetype/dejavu", "/usr/share/fonts/truetype/liberation"]
    for root in roots:
        for name in candidates:
            path = os.path.join(root, name)
            if os.path.isfile(path):
                try:
                    return pygame.font.Font(path, size)
                except pygame.error:
                    pass
    return pygame.font.SysFont("Arial", size, bold=bold, italic=italic)

ASCII_FONT = load_font(["consolab.ttf", "DejaVuSansMono-Bold.ttf", "LiberationMono-Bold.ttf"], 6, bold=True)
# Segoe UI/Arial have broad Vietnamese Unicode coverage on Windows.
TITLE_FONT = load_font(["NotoSans-Bold.ttf", "segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"], 21, bold=True)
SMALL_FONT = load_font(["NotoSans-Italic.ttf", "segoeuii.ttf", "ariali.ttf", "DejaVuSans-Oblique.ttf", "LiberationSans-Italic.ttf"], 12, italic=True)
LETTER_FONT = load_font(["NotoSans-Regular.ttf", "segoeui.ttf", "arial.ttf", "DejaVuSans.ttf", "LiberationSans-Regular.ttf"], 13)

BLACK = (5, 7, 15)
CREAM = (247, 229, 205)
PINK = (244, 151, 190)
DARK_PINK = (161, 66, 105)
GREEN = (45, 135, 82)
GOLD = (255, 207, 105)

scene = pygame.Surface((WIDTH, HEIGHT))
random.seed(12)

# Persistent particles
snow = [[random.randint(0, WIDTH), random.uniform(0, HEIGHT),
         random.uniform(0.7, 2.0), random.choice([1, 1, 2])]
        for _ in range(95)]
stars = [[random.randint(0, WIDTH), random.randint(80, 300),
          random.uniform(0.5, 1.5)] for _ in range(35)]
sparkles = []

# Vietnamese letter text - preserved from the previous version
LETTER_TEXT = [
    "Gửi yêu dấu của tớ,",
    "",
    "Mùa đông là mùa mà tớ mong chờ nhất trong năm.",
    "Năm nay lại càng háo hức hơn nữa, vì tớ được",
    "đón Giáng Sinh cùng với người tớ yêu thương nhất.",
    "",
    "Chúc em một mùa Giáng Sinh thật an lành và ấm áp",
    "bên cạnh tớ nhé! Liệu em có đồng ý cùng tớ đón",
    "thêm thật nhiều mùa Giáng Sinh nữa không?",
    "",
    "Cảm ơn em vì đã xuất hiện trong cuộc đời của tớ.",
    "Yêu thương em, bạn nhỏ nhà tớ.",
    "",
    "- TNZ -"
]


def draw_pixel_tree(surface, t):
    """Layered Christmas tree with a clearly illuminated spiral of bulbs."""
    cx = 66
    pygame.draw.rect(surface, (91, 52, 32), (cx - 6, 438, 12, 56))

    # Five overlapping evergreen tiers form a full, tapered silhouette.
    layers = [(154, 27), (218, 38), (282, 49), (346, 59), (410, 68)]
    for idx, (top, halfw) in enumerate(layers):
        shade = (19 + idx * 2, 72 + idx * 3, 42 + idx * 2)
        pygame.draw.polygon(surface, shade,
            [(cx, top), (cx - halfw, top + 83), (cx + halfw, top + 83)])
        # Branch tips and a few lighter needles.
        for j in range(7):
            yy = top + 28 + j * 9
            span = int(halfw * (yy - top) / 83)
            rng = random.Random(idx * 47 + j)
            xx = cx + rng.randint(-span, span)
            pygame.draw.line(surface, (39, 105, 59),
                             (xx - 6, yy), (xx + 7, yy + 2), 2)

    # Bright star with a soft golden halo.
    star_glow = pygame.Surface((54, 54), pygame.SRCALPHA)
    pygame.draw.circle(star_glow, (255, 194, 65, 48), (27, 27), 24)
    pygame.draw.circle(star_glow, (255, 222, 104, 75), (27, 27), 15)
    surface.blit(star_glow, (cx-27, 110))
    points = []
    for i in range(10):
        angle = -math.pi / 2 + i * math.pi / 5
        radius = 18 if i % 2 == 0 else 7
        points.append((cx + math.cos(angle)*radius,
                       137 + math.sin(angle)*radius))
    pygame.draw.polygon(surface, (255, 218, 83), points)
    pygame.draw.circle(surface, (255, 250, 196), (cx, 137), 5)

    # Two staggered spirals of large bulbs. Their glow is drawn first so
    # the colored cores remain crisp after conversion to the ASCII display.
    bulb_palette = [
        (255, 55, 48),   # red
        (45, 255, 115),  # vivid green
        (255, 205, 55),  # warm gold
        (80, 175, 255),  # blue
    ]
    glow_layer = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    bulb_positions = []
    for i in range(43):
        yy = 170 + i * 7
        # Match the widening silhouette, including the lowest skirt of branches.
        half = max(7, min(67, int((yy - 145) * 0.205)))
        xx = cx + int(math.sin(i * 0.67) * half * 0.78)
        bulb_positions.append((xx, yy, i))
        # A second offset strand fills the opposite side of the tree.
        if i % 2 == 0:
            xx2 = cx - int(math.sin(i * 0.67 + 1.18) * half * 0.78)
            bulb_positions.append((xx2, min(486, yy+3), i+1))

    # A final low garland arc makes the tree skirt visibly illuminated.
    for j, offset in enumerate((-54, -36, -18, 0, 18, 36, 54)):
        bulb_positions.append((cx + offset, 479 + int(abs(offset)*.055), 90+j))

    for xx, yy, i in bulb_positions:
        color = bulb_palette[(i + int(t * 1.4)) % len(bulb_palette)]
        pulse = 0.82 + 0.18 * math.sin(t * 3.0 + i * 0.7)
        alpha = int(48 * pulse)
        pygame.draw.circle(glow_layer, (*color, alpha), (xx, yy), 9)
    surface.blit(glow_layer, (0, 0))

    for xx, yy, i in bulb_positions:
        color = bulb_palette[(i + int(t * 1.4)) % len(bulb_palette)]
        pulse = 0.88 + 0.12 * math.sin(t * 3.0 + i * 0.7)
        core = tuple(min(255, int(c * pulse + (255-c)*0.12)) for c in color)
        pygame.draw.circle(surface, color, (xx, yy), 4)
        pygame.draw.circle(surface, core, (xx, yy), 2)
        pygame.draw.circle(surface, (255, 244, 211), (xx, yy), 1)


def draw_window(surface, t):
    # Recessed window, deep red curtains and layered timber frame.
    pygame.draw.rect(surface, (31, 19, 17), (137, 108, 134, 309))
    pygame.draw.rect(surface, (88, 28, 30), (143, 115, 122, 300))
    pygame.draw.line(surface, (139, 82, 59), (145, 117), (263, 117), 3)
    pygame.draw.line(surface, (42, 22, 22), (145, 405), (263, 405), 4)
    pygame.draw.rect(surface, (20, 34, 65), (153, 128, 102, 270))
    # night sky gradient bands
    for i in range(9):
        col = (27 + i * 3, 48 + i * 6, 86 + i * 9)
        pygame.draw.rect(surface, col, (155, 130 + i * 29, 98, 29))
    # moon
    pygame.draw.circle(surface, (255, 247, 220), (226, 178), 17)
    pygame.draw.circle(surface, (24, 42, 76), (235, 171), 16)
    # distant snowy rooftops
    pygame.draw.polygon(surface, (185, 205, 225), [(155, 330), (178, 295), (198, 322), (218, 285), (253, 330), (253, 398), (155, 398)])
    pygame.draw.rect(surface, (45, 66, 94), (158, 342, 92, 56))
    pygame.draw.polygon(surface, (225, 235, 245), [(155, 345), (180, 320), (198, 342), (218, 313), (253, 346)])
    # snow outside window
    for x, y, speed in stars:
        sy = 135 + ((y - 135 + t * 24 * speed) % 255)
        sx = x % 100 + 154
        pygame.draw.circle(surface, (242, 247, 255), (int(sx), int(sy)), 1 if speed < 1 else 2)
    # window crossbars and sill
    pygame.draw.rect(surface, (126, 82, 63), (201, 128, 6, 270))
    pygame.draw.rect(surface, (126, 82, 63), (153, 263, 102, 7))
    pygame.draw.rect(surface, (145, 96, 73), (140, 395, 128, 13))
    # curtains
    pygame.draw.polygon(surface, (105, 31, 34), [(143, 115), (164, 115), (163, 390), (145, 370)])
    pygame.draw.polygon(surface, (105, 31, 34), [(244, 115), (265, 115), (263, 370), (246, 390)])
    pygame.draw.line(surface, (137, 48, 43), (149, 133), (151, 365), 2)
    pygame.draw.line(surface, (70, 20, 24), (159, 128), (158, 374), 2)
    pygame.draw.line(surface, (137, 48, 43), (258, 133), (256, 365), 2)
    pygame.draw.line(surface, (70, 20, 24), (248, 128), (249, 374), 2)
    pygame.draw.rect(surface, (139, 91, 55), (143, 276, 21, 6))
    pygame.draw.rect(surface, (139, 91, 55), (244, 276, 21, 6))


def draw_fireplace(surface, t):
    """Brick fireplace with a broad mantel and layered, lively golden fire."""
    pygame.draw.rect(surface, (133, 61, 43), (274, 365, 125, 180))
    # Alternating brick courses and staggered joints.
    for row, y in enumerate(range(371, 541, 22)):
        pygame.draw.line(surface, (171, 91, 62), (276, y), (398, y), 2)
        offset = 0 if row % 2 == 0 else 27
        for x in range(282 + offset, 398, 53):
            pygame.draw.line(surface, (103, 48, 37), (x, y), (x, y + 21), 2)
    # Dark arched firebox and warm inner glow.
    pygame.draw.rect(surface, (48, 25, 23), (290, 399, 96, 129), border_radius=21)
    pygame.draw.rect(surface, (16, 13, 16), (297, 407, 82, 115), border_radius=17)
    glow = pygame.Surface((100, 130), pygame.SRCALPHA)
    pygame.draw.ellipse(glow, (255, 105, 24, 92), (0, 14, 100, 116))
    surface.blit(glow, (288, 398))
    # Two dark logs at the base.
    pygame.draw.line(surface, (82, 43, 30), (306, 512), (369, 516), 7)
    pygame.draw.line(surface, (112, 59, 33), (314, 518), (365, 507), 5)
    # Three overlapping tongues of fire, with bright yellow cores.
    for i in range(9):
        x = 307 + i * 8
        sway = int(3 * math.sin(t * 3.1 + i))
        h = 43 + int(27 * abs(math.sin(t * 4.1 + i * 1.23)))
        base = 511 - (i % 3) * 2
        outer = (255, 82 + (i % 3) * 18, 14)
        mid = (255, 176 + (i % 2) * 22, 48)
        pygame.draw.polygon(surface, outer,
            [(x-8, base), (x-5+sway, base-h//2), (x+1+sway, base-h), (x+8, base)])
        pygame.draw.polygon(surface, mid,
            [(x-4, base), (x-2+sway, base-h//2), (x+1+sway, base-h*3//4), (x+5, base)])
    pygame.draw.polygon(surface, (255, 232, 130),
        [(326, 510), (332, 466), (340, 485), (348, 447), (356, 510)])
    # Stone hearth and heavy wooden mantel.
    pygame.draw.rect(surface, (165, 111, 76), (267, 525, 137, 18))
    pygame.draw.line(surface, (224, 163, 111), (270, 527), (400, 527), 2)
    pygame.draw.line(surface, (255, 184, 92), (296, 543), (380, 543), 2)
    pygame.draw.line(surface, (161, 82, 42), (284, 550), (390, 550), 2)
    pygame.draw.rect(surface, (105, 59, 43), (267, 355, 138, 14))
    pygame.draw.rect(surface, (156, 99, 67), (267, 354, 138, 4))
    # Candles on the mantel.
    for x in (283, 385):
        pygame.draw.rect(surface, (232, 211, 170), (x, 317, 7, 38))
        pygame.draw.line(surface, (93, 57, 42), (x+3, 317), (x+3, 312), 1)
        pygame.draw.ellipse(surface, (255, 193, 77), (x-2, 306, 11, 17))
        pygame.draw.ellipse(surface, (255, 239, 174), (x+1, 309, 4, 9))
    # One evergreen wreath on the wall, with a distinct red bow below.
    wcx, wcy = 337, 260
    wreath_rng = random.Random(2025)
    # Dark inner shadow makes the wreath opening read as a true hole.
    pygame.draw.circle(surface, (9, 25, 18), (wcx, wcy), 42, 13)
    # Individual overlapping leaves create an irregular natural outline.
    for i in range(30):
        angle = i * math.tau / 30
        radius = 41 + wreath_rng.randint(-2, 2)
        px = int(wcx + math.cos(angle) * radius)
        py = int(wcy + math.sin(angle) * radius)
        leaf_color = [(17, 66, 37), (24, 88, 47),
                      (31, 98, 52), (13, 54, 33)][i % 4]
        leaf = pygame.Rect(px-8, py-5, 15, 10)
        leaf_surface = pygame.Surface((19, 14), pygame.SRCALPHA)
        pygame.draw.ellipse(leaf_surface, (*leaf_color, 235), (2, 2, 15, 10))
        pygame.draw.line(leaf_surface, (77, 130, 70, 190),
                         (5, 8), (14, 5), 1)
        surface.blit(leaf_surface, (leaf.x-2, leaf.y-2))
    # Tiny warm fairy lights are distributed around the foliage ring.
    wreath_lights = []
    for i in range(12):
        angle = i * math.tau / 12 - math.pi/2
        px = int(wcx + math.cos(angle) * 43)
        py = int(wcy + math.sin(angle) * 43)
        wreath_lights.append((px, py, i))
    wreath_glow = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    for px, py, i in wreath_lights:
        pulse = .82 + .18 * math.sin(t*3.2 + i*.8)
        light_color = [(255, 69, 48), (255, 207, 91),
                       (74, 235, 126)][i % 3]
        pygame.draw.circle(wreath_glow,
                           (*light_color, int(65*pulse)), (px, py), 8)
    surface.blit(wreath_glow, (0, 0))
    for px, py, i in wreath_lights:
        light_color = [(255, 78, 54), (255, 214, 111),
                       (89, 245, 137)][i % 3]
        pygame.draw.circle(surface, light_color, (px, py), 3)
        pygame.draw.circle(surface, (255, 246, 211), (px, py), 1)

    # Small red and gold ornaments sit on the foliage, not in the center.
    for i in (1, 5, 9, 13, 17, 21, 25, 29):
        angle = i * math.tau / 30
        px = int(wcx + math.cos(angle) * 42)
        py = int(wcy + math.sin(angle) * 42)
        color = (206, 43, 37) if i % 2 else (245, 190, 73)
        pygame.draw.circle(surface, color, (px, py), 2)

    # Bow is clearly separated below the circular wreath: two loops and two tails.
    bow_y = 309
    pygame.draw.polygon(surface, (112, 25, 31),
        [(wcx, bow_y), (wcx-19, bow_y-13), (wcx-29, bow_y-10),
         (wcx-25, bow_y+3), (wcx, bow_y+5)])
    pygame.draw.polygon(surface, (151, 32, 38),
        [(wcx, bow_y), (wcx+19, bow_y-13), (wcx+29, bow_y-10),
         (wcx+25, bow_y+3), (wcx, bow_y+5)])
    pygame.draw.polygon(surface, (178, 39, 43),
        [(wcx-3, bow_y+2), (wcx-13, bow_y+13),
         (wcx-11, bow_y+35), (wcx, bow_y+23)])
    pygame.draw.polygon(surface, (178, 39, 43),
        [(wcx+3, bow_y+2), (wcx+13, bow_y+13),
         (wcx+11, bow_y+35), (wcx, bow_y+23)])
    pygame.draw.ellipse(surface, (211, 65, 59), (wcx-6, bow_y-5, 12, 12))
    pygame.draw.ellipse(surface, (238, 105, 88), (wcx-3, bow_y-3, 4, 4))



def draw_tv(surface, t):
    """Small retro television beneath the window, matching the pixel-room reference."""
    x, y, w, h = 166, 414, 92, 67
    # wooden TV cabinet and bevel
    pygame.draw.rect(surface, (58, 35, 28), (x-7, y-7, w+14, h+14), border_radius=6)
    pygame.draw.rect(surface, (151, 103, 73), (x, y, w, h), border_radius=5)
    pygame.draw.rect(surface, (184, 132, 91), (x+2, y+2, w-4, h-4), 2, border_radius=4)
    pygame.draw.rect(surface, (30, 35, 47), (x+7, y+6, 78, 46), border_radius=3)
    pygame.draw.rect(surface, (8, 15, 30), (x+10, y+9, 72, 40))
    # snowy pixel landscape on the screen
    for i in range(7):
        yy = y + 14 + i*6
        col = (28+i*4, 48+i*7, 86+i*9)
        pygame.draw.rect(surface, col, (x+11, yy, 70, 5))
    pygame.draw.polygon(surface, (205, 220, 235), [(x+11,y+39),(x+27,y+27),(x+40,y+37),(x+56,y+24),(x+81,y+40),(x+81,y+46),(x+11,y+46)])
    # tiny snowy dots
    for i in range(18):
        sx=x+16+(i*19)%72
        sy=y+13+(i*13)%39
        pygame.draw.rect(surface,(230,239,248),(sx,sy,2,2))
    pygame.draw.circle(surface,(90,210,125),(x+78,y+58),3)
    pygame.draw.circle(surface,(55,45,37),(x+86,y+20),4)
    pygame.draw.circle(surface,(55,45,37),(x+86,y+34),4)
    # two tiny antenna prongs complete the nostalgic television silhouette
    pygame.draw.line(surface,(105,78,58),(x+46,y-7),(x+36,y-15),2)
    pygame.draw.line(surface,(105,78,58),(x+46,y-7),(x+58,y-15),2)
    pygame.draw.line(surface,(110,75,57),(x+31,y+72),(x+26,y+78),3)
    pygame.draw.line(surface,(110,75,57),(x+65,y+72),(x+71,y+78),3)


def draw_clock(surface, t):
    pygame.draw.rect(surface, (67, 39, 32), (151, 493, 124, 57), border_radius=4)
    pygame.draw.rect(surface, (12, 23, 23), (158, 500, 110, 43))
    digits = pygame.font.SysFont("consolas", 27, bold=True).render("12:00", True, (55, 225, 100))
    surface.blit(digits, (177, 500))
    for i in range(7):
        pygame.draw.rect(surface, [(190,65,48),(215,155,55),(225,190,105)][i%3], (160+i*15, 544, 9, 8))


def draw_cat(surface, t):
    """A readable curled ginger cat with separated ears, face, paws and tail."""
    fur=(205,119,55); light=(242,174,105); dark=(105,57,35)
    cream=(255,224,185); inner=(178,82,67)
    pygame.draw.arc(surface,dark,(298,590,92,70),math.radians(195),math.radians(520),13)
    pygame.draw.arc(surface,fur,(302,593,85,63),math.radians(195),math.radians(520),9)
    pygame.draw.ellipse(surface,dark,(292,600,98,48))
    pygame.draw.ellipse(surface,fur,(295,596,92,44))
    pygame.draw.ellipse(surface,light,(309,610,62,25))
    pygame.draw.polygon(surface,dark,[(302,613),(306,585),(321,598),(340,583),(356,613)])
    pygame.draw.polygon(surface,fur,[(307,610),(310,590),(322,601),(339,589),(351,610)])
    pygame.draw.polygon(surface,inner,[(312,600),(312,594),(320,602)])
    pygame.draw.polygon(surface,inner,[(338,601),(346,593),(346,604)])
    pygame.draw.ellipse(surface,light,(310,598,40,26))
    pygame.draw.ellipse(surface,(35,29,25),(319,607,4,6))
    pygame.draw.ellipse(surface,(35,29,25),(337,607,4,6))
    pygame.draw.circle(surface,(255,232,178),(321,608),1)
    pygame.draw.circle(surface,(255,232,178),(339,608),1)
    pygame.draw.polygon(surface,(125,54,48),[(323,613),(330,613),(327,616)])
    pygame.draw.line(surface,dark,(327,616),(327,620),2)
    for yy in (612,618):
        pygame.draw.line(surface,cream,(314,yy),(301,yy-3),1)
        pygame.draw.line(surface,cream,(343,yy),(356,yy-3),1)
    pygame.draw.ellipse(surface,light,(301,628,34,12))
    pygame.draw.ellipse(surface,light,(337,628,32,12))
    for x in (307,321,335):
        pygame.draw.line(surface,dark,(x+5,600),(x+8,606),3)
    breathe=int(1.5*math.sin(t*2.0))
    pygame.draw.arc(surface,(255,211,157),(308,610+breathe,58,24),0.2,2.7,1)


def draw_room(surface, t):
    # Deep, low-lit timber room. The original reference is intentionally dark;
    # firelight is the key light, with cool moonlight only around the window.
    surface.fill((13, 10, 12))
    pygame.draw.rect(surface, (61, 39, 30), (0, 0, WIDTH, 545))
    # Broad, subtly alternating timber boards read more like a cabin wall than a grid.
    for band, top in enumerate(range(0, 545, 46)):
        tone = (58 + (band % 2) * 5, 36 + (band % 2) * 4, 28 + (band % 2) * 3)
        pygame.draw.rect(surface, tone, (0, top, WIDTH, 44))
        pygame.draw.line(surface, (35, 23, 20), (0, top + 44), (WIDTH, top + 44), 2)
        pygame.draw.line(surface, (91, 59, 42), (0, top + 46), (WIDTH, top + 46), 1)
    for x in range(0, WIDTH, 34):
        pygame.draw.rect(surface, (43, 28, 24), (x, 0, 3, 545))
        pygame.draw.line(surface, (83, 54, 40), (x+5, 0), (x+5, 545), 1)
    for y in (92, 185, 278, 371, 464):
        pygame.draw.line(surface, (43, 27, 23), (0, y), (WIDTH, y), 3)
        pygame.draw.line(surface, (91, 58, 42), (0, y+3), (WIDTH, y+3), 1)
    # Subtle irregular wood grain and knots keep the wall from reading as a flat grid.
    grain_rng = random.Random(24)
    for row_y in (112, 204, 296, 388, 480):
        for _ in range(12):
            gx = grain_rng.randrange(0, WIDTH-24)
            gy = row_y + grain_rng.randrange(-13, 14)
            gw = grain_rng.randrange(5, 19)
            pygame.draw.line(surface, (54, 34, 27), (gx, gy), (gx+gw, gy), 1)
        gx = grain_rng.randrange(20, 385)
        pygame.draw.ellipse(surface, (48, 30, 25), (gx, row_y+8, 7, 3), 1)

    # Dark baseboard and nearly unlit floor; only the fireplace warms the boards.
    pygame.draw.rect(surface, (30, 19, 17), (0, 535, WIDTH, 18))
    pygame.draw.line(surface, (76, 45, 31), (0, 536), (WIDTH, 536), 1)
    pygame.draw.rect(surface, (45, 29, 23), (0, 553, WIDTH, 167))
    for y in range(560, 720, 28):
        pygame.draw.line(surface, (76, 48, 34), (0, y), (WIDTH, y), 1)
        pygame.draw.line(surface, (33, 21, 18), (0, y+3), (WIDTH, y+3), 1)
    for x in range(-30, WIDTH, 72):
        pygame.draw.line(surface, (34, 22, 18), (x, 553), (x + 24, 720), 2)
        pygame.draw.line(surface, (82, 51, 34), (x+3, 553), (x + 27, 720), 1)

    # Localized amber spill from the hearth: no ceiling-wide warm overlay.
    glow = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    for rect, alpha in [
        ((235, 340, 190, 250), 13),
        ((260, 390, 145, 205), 19),
        ((285, 425, 95, 145), 25),
        ((305, 455, 55, 90), 32),
    ]:
        pygame.draw.ellipse(glow, (255, 119, 43, alpha), rect)
    surface.blit(glow, (0, 0))

    # Small colored bulbs drape in a shallow double sag, like the reference.
    wire_points = []
    for i in range(41):
        x = i * 10
        y = 63 + 12 * math.sin(i / 40 * math.tau * 2 - .35)
        wire_points.append((x, int(y)))
    pygame.draw.lines(surface, (12, 10, 10), False, wire_points, 3)
    for i in range(17):
        x = i*25-2
        y = int(63 + 12*math.sin((x/400)*math.tau*2-.35))
        col=[(210,42,37),(34,135,66),(220,166,53)][(i+int(t*2))%3]
        pygame.draw.line(surface,(18,15,14),(x,y),(x,y+9),2)
        pygame.draw.circle(surface,tuple(min(255,c+20) for c in col),(x,y+12),5)
        pygame.draw.circle(surface,col,(x,y+12),3)

    # Warm wooden panel accents remain visible in the dark areas.
    for px in (18, 118, 276, 389):
        pygame.draw.line(surface, (78, 49, 37), (px, 78), (px, 520), 1)
        pygame.draw.line(surface, (38, 25, 22), (px+3, 78), (px+3, 520), 1)

    draw_window(surface,t)
    draw_pixel_tree(surface,t)
    draw_fireplace(surface,t)

    # Mantel garland stays dark green; only a few ornaments catch the firelight.
    pygame.draw.line(surface, (18, 54, 32), (278, 369), (395, 369), 5)
    for i in range(9):
        gx = 281 + i * 14
        gy = 370 + int(4 * math.sin(i * .8))
        pygame.draw.circle(surface, (25, 76, 42), (gx, gy), 5)
        if i % 2 == 0:
            pygame.draw.circle(surface, (160, 39, 31), (gx, gy+4), 2)

    # Three little stockings hanging from the mantel, as in the reference.
    for sx, sy, col in [(294, 382, (151, 37, 37)),
                        (329, 383, (28, 91, 55)),
                        (363, 382, (151, 37, 37))]:
        pygame.draw.rect(surface, col, (sx, sy, 12, 28))
        pygame.draw.rect(surface, (222, 197, 155), (sx-1, sy, 14, 5))
        pygame.draw.polygon(surface, col,
            [(sx, sy+24), (sx+12, sy+24), (sx+16, sy+31), (sx+5, sy+31)])

    # Gifts are subdued shapes at the foot of the tree.
    gifts=[((8,520),(92,29,34)),((57,555),(25,43,76)),((111,565),(116,81,39))]
    for (x,y),col in gifts:
        pygame.draw.rect(surface,col,(x,y,47,47))
        pygame.draw.rect(surface,(150,112,65),(x+20,y,5,47))
        pygame.draw.rect(surface,(150,112,65),(x,y+20,47,5))
        pygame.draw.ellipse(surface, (205, 157, 91), (x+11, y-5, 13, 9))
        pygame.draw.ellipse(surface, (205, 157, 91), (x+23, y-5, 13, 9))
        pygame.draw.circle(surface, (230, 191, 123), (x+23, y-1), 3)

    draw_tv(surface,t)
    draw_clock(surface,t)

    # Rug, cat and furniture remain readable mainly through reflected firelight.
    pygame.draw.ellipse(surface,(72,27,31),(55,590,300,115))
    pygame.draw.ellipse(surface,(121,75,62),(67,600,276,94),3)
    pygame.draw.ellipse(surface,(23,27,42),(145,628,115,51))
    draw_cat(surface,t)

    # Firelight actually spills into the room: strongest on the hearth,
    # then softly fading across nearby floorboards and the right wall.
    # The corners stay dark so decorations remain visible without flattening
    # the night-time atmosphere of the reference.
    flicker = 0.88 + 0.12 * math.sin(t * 7.2) + 0.06 * math.sin(t * 11.7)
    fire_spill = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    for rect, alpha in [
        ((155, 285, 285, 360), int(7 * flicker)),
        ((205, 330, 235, 305), int(11 * flicker)),
        ((245, 380, 185, 245), int(16 * flicker)),
        ((270, 420, 145, 190), int(22 * flicker)),
        ((292, 462, 100, 130), int(31 * flicker)),
        ((306, 488, 72, 92), int(42 * flicker)),
    ]:
        pygame.draw.ellipse(fire_spill, (255, 116, 43, alpha), rect)
    surface.blit(fire_spill, (0, 0))

    # Tiny reflected amber highlights on nearby floor and the cat's side.
    pygame.draw.line(surface, (104, 55, 29), (274, 555), (398, 555), 2)
    pygame.draw.line(surface, (121, 65, 34), (286, 579), (397, 579), 1)

    for flake in snow:
        flake[1] += flake[2]
        flake[0] += math.sin(t + flake[1]*.025)*.35
        if flake[1] > HEIGHT:
            flake[1]=random.randint(-35,-5); flake[0]=random.randint(145,255)
        if 140 < flake[0] < 270 and 115 < flake[1] < 405:
            pygame.draw.circle(surface,(225,235,250),(int(flake[0]),int(flake[1])),flake[3])

def render_ascii(source):
    """Convert each small image region to one colored glyph, avoiding noisy single-pixel sampling."""
    screen.fill(BLACK)
    for row in range(ROWS):
        y0 = row * CELL_H
        for col in range(COLS):
            x0 = col * CELL_W
            sample_points = (
                (x0, y0), (min(x0 + CELL_W - 1, WIDTH - 1), y0),
                (x0, min(y0 + CELL_H - 1, HEIGHT - 1)),
                (min(x0 + CELL_W - 1, WIDTH - 1), min(y0 + CELL_H - 1, HEIGHT - 1)),
                (min(x0 + 1, WIDTH - 1), min(y0 + 2, HEIGHT - 1))
            )
            samples = [source.get_at(pos)[:3] for pos in sample_points]
            r = sum(p[0] for p in samples) // len(samples)
            g = sum(p[1] for p in samples) // len(samples)
            b = sum(p[2] for p in samples) // len(samples)
            brightness = 0.299 * r + 0.587 * g + 0.114 * b
            brightness = min(255, brightness * 1.08 + 3)
            if brightness < 13:
                continue
            idx = min(len(ASCII_CHARS) - 1, int(brightness / 255 * (len(ASCII_CHARS) - 1)))
            color = (min(255, int(r * 1.04)), min(255, int(g * 1.04)), min(255, int(b * 1.04)))
            ch = ASCII_FONT.render(ASCII_CHARS[idx], True, color)
            screen.blit(ch, (x0, y0))

def wrap_text(text, font, max_width):
    if not text:
        return [""]
    words, lines, current = text.split(), [], ""
    for word in words:
        candidate = word if not current else current + " " + word
        if font.size(candidate)[0] <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_envelope(surface, t):
    p = min(1.0, max(0.0, (t - 7.5) / 2.5))
    if p <= 0:
        return
    x, y = WIDTH // 2, 360
    w, h = int(105 * p), int(70 * p)
    rect = pygame.Rect(x - w, y - h // 2, 2 * w, h)
    pygame.draw.rect(surface, (238, 190, 174), rect, border_radius=7)
    pygame.draw.polygon(surface, (255, 218, 205), [(x-w, y-h//2), (x, y+int(h*.28)), (x+w, y-h//2)])
    pygame.draw.polygon(surface, (224, 160, 157), [(x-w, y+h//2), (x, y), (x+w, y+h//2)])
    pygame.draw.circle(surface, (158, 55, 83), (x, y+2), max(2, int(8*p)))


def draw_letter(t):
    """Compact letter card sized to its actual wrapped message."""
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((5, 7, 15, 112))
    screen.blit(overlay, (0, 0))

    # Measure the complete letter first, then size the paper around it.
    content_width = WIDTH - 86
    lines = []
    for para in LETTER_TEXT:
        wrapped = wrap_text(para, LETTER_FONT, content_width)
        lines.extend(wrapped if para else [""])

    line_h = 17
    title_y, subtitle_y, divider_y = 18, 47, 72
    body_y = 91
    body_height = max(line_h, len(lines) * line_h)
    signature_gap = 25
    paper_h = body_y + body_height + signature_gap + 17
    paper_w = WIDTH - 38
    paper = pygame.Rect((WIDTH-paper_w)//2, (HEIGHT-paper_h)//2,
                        paper_w, paper_h)

    # Paper shadow, warm ivory stock, and a fine inset edge.
    shadow = pygame.Surface((paper_w+18, paper_h+18), pygame.SRCALPHA)
    pygame.draw.rect(shadow, (0, 0, 0, 105), (8, 9, paper_w, paper_h),
                     border_radius=9)
    screen.blit(shadow, (paper.x-8, paper.y-5))
    pygame.draw.rect(screen, (250, 239, 220), paper, border_radius=8)
    pygame.draw.rect(screen, (202, 157, 126), paper, 2, border_radius=8)
    inner = paper.inflate(-9, -9)
    pygame.draw.rect(screen, (235, 216, 194), inner, 1, border_radius=6)

    title = TITLE_FONT.render("Lá thư gửi nàng", True, (128, 57, 76))
    screen.blit(title, (WIDTH//2-title.get_width()//2, paper.y+title_y))
    subtitle = SMALL_FONT.render("Mùa đông không lạnh", True, (151, 99, 86))
    screen.blit(subtitle, (WIDTH//2-subtitle.get_width()//2,
                           paper.y+subtitle_y))
    pygame.draw.line(screen, (197, 147, 122),
                     (paper.x+19, paper.y+divider_y),
                     (paper.right-19, paper.y+divider_y), 1)
    heart_x, heart_y = WIDTH//2, paper.y+divider_y
    pygame.draw.circle(screen, (183, 75, 99), (heart_x-5, heart_y), 3)
    pygame.draw.circle(screen, (183, 75, 99), (heart_x+5, heart_y), 3)
    pygame.draw.polygon(screen, (183, 75, 99),
                        [(heart_x-8, heart_y+1), (heart_x+8, heart_y+1),
                         (heart_x, heart_y+9)])

    full = "\\n".join(lines)
    elapsed = max(0, t-11.5)
    visible = min(len(full), int(elapsed*58))
    shown = full[:visible].split("\\n")
    y = paper.y + body_y
    for line in shown:
        if line:
            rendered = LETTER_FONT.render(line, True, (76, 48, 48))
            screen.blit(rendered, (paper.x+23, y))
        y += line_h

    if visible >= len(full):
        sign = SMALL_FONT.render("♡  I'm in lovw with you  ♡", True, (163, 69, 96))
        screen.blit(sign, (WIDTH//2-sign.get_width()//2,
                           paper.y+paper_h-27))


def _mix_color(a, b, amount):
    amount = max(0.0, min(1.0, amount))
    return tuple(int(a[i] * (1 - amount) + b[i] * amount) for i in range(3))


def draw_lily_petal(surface, cx, cy, angle, length, width, base_color, phase=0):
    """Soft, recurved lily tepal with a broad shoulder, pointed tip and fine veins."""
    a = math.radians(angle)
    dx, dy = math.cos(a), math.sin(a)
    px, py = -dy, dx

    left, right, centerline = [], [], []
    # A gently cupped profile: narrow at the throat, broad through the shoulder,
    # then tapering into a slightly curled point.
    for step in range(33):
        u = step / 32
        # Full shoulder, gently pinched throat, and tapered recurved tip.
        profile = (math.sin(math.pi * (u ** 0.78)) ** 0.66) * (0.72 + 0.34 * math.sin(math.pi*u))
        profile *= (1.0 - 0.12*u)
        bend = length * (0.095 * math.sin(math.pi * u) - 0.052 * u * u)
        bow = length * 0.026 * math.sin(2 * math.pi * u + phase * 0.7)
        mx = cx + dx * length * u + px * (bend + bow)
        my = cy + dy * length * u + py * (bend + bow)
        half = width * profile
        left.append((round(mx + px * half), round(my + py * half)))
        right.append((round(mx - px * half), round(my - py * half)))
        centerline.append((round(mx), round(my)))

    # Slightly darker underside gives each overlapping tepal its own volume.
    shadow = _mix_color(base_color, (91, 34, 66), 0.20)
    pygame.draw.polygon(surface, shadow, left + right[::-1])
    pygame.draw.polygon(surface, base_color, [
        (round(cx + dx * length * u + px * (length * 0.026 * math.sin(2*math.pi*u+phase*.7)) +
               px * width * (math.sin(math.pi*(u**.82))**.72) * (0.78+0.24*u) * .88),
         round(cy + dy * length * u + py * (length * 0.026 * math.sin(2*math.pi*u+phase*.7)) +
               py * width * (math.sin(math.pi*(u**.82))**.72) * (0.78+0.24*u) * .88))
        for u in [i/32 for i in range(33)]
    ] + [
        (round(cx + dx * length * u + px * (length * 0.026 * math.sin(2*math.pi*u+phase*.7)) -
               px * width * (math.sin(math.pi*(u**.82))**.72) * (0.78+0.24*u) * .88),
         round(cy + dy * length * u + py * (length * 0.026 * math.sin(2*math.pi*u+phase*.7)) -
               py * width * (math.sin(math.pi*(u**.82))**.72) * (0.78+0.24*u) * .88))
        for u in [i/32 for i in range(32, -1, -1)]
    ])

    # Soft side shading gives each petal a rounded, fleshy surface.
    shade_left, shade_right = [], []
    for i in range(5, 28):
        u = i / 32
        profile = (math.sin(math.pi * (u ** .78)) ** .66) * (0.72 + .34*math.sin(math.pi*u))
        profile *= (1.0 - .12*u)
        bend = length * (.095*math.sin(math.pi*u) - .052*u*u)
        bow = length * .026 * math.sin(2*math.pi*u + phase*.7)
        mx = cx + dx*length*u + px*(bend+bow)
        my = cy + dy*length*u + py*(bend+bow)
        shade_left.append((round(mx+px*width*profile*.72), round(my+py*width*profile*.72)))
        shade_right.append((round(mx-px*width*profile*.72), round(my-py*width*profile*.72)))
    if shade_left:
        pygame.draw.lines(surface, _mix_color(base_color, (111, 38, 72), .20),
                          False, shade_left, 2)
        pygame.draw.lines(surface, _mix_color(base_color, (255, 226, 235), .28),
                          False, shade_right, 2)

    # A translucent-looking central blush, kept narrow so the flower is not striped.
    inner_left, inner_right = [], []
    for i in range(3, 29):
        u = i / 32
        profile = (math.sin(math.pi * (u ** .82)) ** .72) * (0.78 + .24*u) * .34
        bend = length * (0.055 * math.sin(math.pi*u) - .035*u*u)
        bow = length * .026 * math.sin(2*math.pi*u + phase*.7)
        mx, my = cx + dx*length*u + px*(bend+bow), cy + dy*length*u + py*(bend+bow)
        inner_left.append((round(mx+px*width*profile), round(my+py*width*profile)))
        inner_right.append((round(mx-px*width*profile), round(my-py*width*profile)))
    if inner_left:
        wash = _mix_color(base_color, (255, 220, 232), .34)
        pygame.draw.polygon(surface, wash, inner_left + inner_right[::-1])

    # Fine, tapered-looking edges and one subtle midrib (not a heavy cartoon outline).
    edge = _mix_color(base_color, (255, 238, 241), .56)
    pygame.draw.aalines(surface, edge, False, left[2:-1])
    pygame.draw.aalines(surface, edge, False, right[2:-1])
    vein = _mix_color(base_color, (255, 229, 235), .48)
    pygame.draw.aalines(surface, vein, False, centerline[5:27])

    # Small wine-pink freckles near the throat, characteristic of oriental lilies.
    for j in range(3):
        u = .19 + j * .075
        side = -1 if (j + phase) % 2 else 1
        off = width * (.16 + .06 * (j % 2)) * side
        fx = cx + dx*length*u + px*off
        fy = cy + dy*length*u + py*off
        pygame.draw.circle(surface, (139, 48, 83), (round(fx), round(fy)), 1)

def draw_lily(surface, cx, cy, size, rotation=0):
    """Six broad, overlapping oriental-lily tepals with a natural open throat."""
    # Soft shadow beneath the bloom separates it from neighboring flowers.
    halo = pygame.Surface((int(size*2.8), int(size*2.8)), pygame.SRCALPHA)
    pygame.draw.ellipse(halo, (35, 10, 23, 28),
                        (size*.25, size*.55, size*2.25, size*1.55))
    surface.blit(halo, (int(cx-size*1.4), int(cy-size*1.4)))

    # Three outer tepals and three broader inner tepals. The alternating
    # lengths/angles make the familiar six-point lily silhouette less mechanical.
    outer = [
        (-90, .91, .245, (198, 69, 128)),
        (30, .94, .245, (211, 82, 139)),
        (150, .90, .245, (190, 62, 121)),
    ]
    inner = [
        (-31, 1.02, .295, (235, 133, 170)),
        (89, 1.00, .292, (225, 105, 153)),
        (209, 1.03, .290, (239, 145, 180)),
    ]
    for idx, (offset, scale, width_scale, color) in enumerate(outer):
        draw_lily_petal(surface, cx, cy, rotation+offset, size*scale,
                        size*width_scale, color, idx)
    for idx, (offset, scale, width_scale, color) in enumerate(inner):
        draw_lily_petal(surface, cx, cy, rotation+offset, size*scale,
                        size*width_scale, color, idx+3)

    # Deep pink throat with a pale rim, rather than a flat central dot.
    pygame.draw.ellipse(surface, (145, 48, 88),
                        (int(cx-size*.16), int(cy-size*.115), int(size*.32), int(size*.24)))
    pygame.draw.ellipse(surface, (225, 133, 165),
                        (int(cx-size*.115), int(cy-size*.08), int(size*.23), int(size*.17)))
    pygame.draw.ellipse(surface, (111, 37, 71),
                        (int(cx-size*.055), int(cy-size*.04), int(size*.11), int(size*.08)))

    # Five slender arched filaments and elongated amber anthers.
    for i in range(6):
        ang = math.radians(rotation + i*60 - 82)
        sx, sy = cx + math.cos(ang)*size*.055, cy + math.sin(ang)*size*.045
        ex, ey = cx + math.cos(ang)*size*.53, cy + math.sin(ang)*size*.53
        mx, my = (sx+ex)*.52 - math.sin(ang)*size*.055, (sy+ey)*.52 + math.cos(ang)*size*.055
        pygame.draw.aalines(surface, (246, 218, 185), False,
                            [(round(sx),round(sy)),(round(mx),round(my)),(round(ex),round(ey))])
        pygame.draw.ellipse(surface, (126, 65, 39),
                            (round(ex-3), round(ey-2), 7, 4))
        pygame.draw.ellipse(surface, (236, 166, 76),
                            (round(ex-2), round(ey-1), 5, 2))

def draw_leaf(surface, x, y, angle, length=70, width=10):
    """Long lance-shaped lily foliage with a brighter central vein."""
    a = math.radians(angle)
    dx, dy = math.cos(a), math.sin(a)
    px, py = -dy, dx
    points = []
    for i in range(13):
        u = i / 12
        w = width * (math.sin(math.pi * u) ** 0.8) * (1.0 - 0.25 * u)
        points.append((int(x + dx * length * u + px * w), int(y + dy * length * u + py * w)))
    for i in range(12, -1, -1):
        u = i / 12
        w = width * (math.sin(math.pi * u) ** 0.8) * (1.0 - 0.25 * u)
        points.append((int(x + dx * length * u - px * w), int(y + dy * length * u - py * w)))
    pygame.draw.polygon(surface, (25, 91, 52), points)
    pygame.draw.lines(surface, (75, 150, 83), False,
                      [(int(x + dx * length * u), int(y + dy * length * u)) for u in (0, .25, .5, .75, 1)], 2)
    pygame.draw.lines(surface, (117, 177, 104), False,
                      [(int(x + dx * length * u + px * 1.5), int(y + dy * length * u + py * 1.5)) for u in (.18, .42, .68, .9)], 1)


def draw_bud(surface, x, y, angle, length=37):
    a = math.radians(angle)
    dx, dy = math.cos(a), math.sin(a)
    pygame.draw.line(surface, (55, 128, 68), (x, y), (int(x + dx * length), int(y + dy * length)), 3)
    tipx, tipy = int(x + dx * length), int(y + dy * length)
    pygame.draw.ellipse(surface, (139, 55, 99), (tipx - 7, tipy - 15, 14, 27))
    pygame.draw.ellipse(surface, (225, 130, 168), (tipx - 3, tipy - 12, 6, 20))
    pygame.draw.line(surface, (92, 145, 67), (tipx, tipy + 8), (tipx + 8, tipy + 17), 2)


def draw_bouquet(surface, t):
    """Full lily bouquet: blooms sit inside a layered wrap, not in front of it."""
    progress = min(1.0, max(0.0, (t - 33) / 4.5))
    if progress <= 0:
        return
    lift = int(30 * (1 - progress))

    # Ground shadow anchors the bouquet to the floor.
    pygame.draw.ellipse(surface, (12, 8, 10), (124, 653, 158, 13))

    flowers = [
        (137, 350, 39, -18), (181, 329, 42, 7), (225, 332, 41, -9),
        (267, 352, 38, 17),
        (119, 389, 39, 11), (160, 382, 42, -11), (204, 380, 43, 4),
        (246, 386, 41, -13), (281, 394, 38, 14)
    ]
    neck = (203, 588)

    # BACK of the wrapping paper: a visible fan behind the flowers.
    back = [
        (82, 431 + lift), (101, 408 + lift), (137, 421 + lift),
        (169, 439 + lift), (203, 447 + lift), (237, 439 + lift),
        (270, 421 + lift), (305, 408 + lift), (324, 431 + lift),
        (299, 485 + lift), (263, 532), (229, 570),
        (203, 590), (177, 570), (143, 532), (107, 485 + lift)
    ]
    pygame.draw.polygon(surface, (157, 127, 111), back)
    pygame.draw.lines(surface, (213, 187, 164), False, back[:9], 2)
    pygame.draw.lines(surface, (113, 85, 76), False, back[8:], 1)

    # Stems and foliage are placed inside the rear sheet.
    for x, y, size, rot in flowers:
        start_pt = (int(x), int(y + size * .55 + lift))
        pygame.draw.line(surface, (23, 76, 43), start_pt, neck, 3)
        pygame.draw.line(surface, (68, 124, 68),
                         (start_pt[0] + 1, start_pt[1]), (neck[0] + 1, neck[1]), 1)

    leaf_specs = [
        (145, 438, -137, 104, 12), (174, 447, -111, 112, 13),
        (204, 448, -82, 113, 13), (236, 444, -48, 108, 12),
        (126, 470, -154, 94, 11), (265, 469, -27, 94, 11),
        (158, 484, -132, 92, 11), (245, 486, -47, 92, 11),
        (184, 501, -108, 78, 10), (222, 501, -72, 78, 10),
        (173, 520, -122, 65, 9), (233, 520, -58, 65, 9)
    ]
    for x, y, angle, length, width in leaf_specs:
        draw_leaf(surface, x, y + lift, angle, length, width)

    # Flower heads sit over the rear paper, with their lower ends entering
    # the opening. Their original V2 shape, size, colors and arrangement remain.
    for x, y, size, rot in flowers:
        draw_lily(surface, x, int(y + lift), size, rot)

    # FRONT wrap: this is intentionally drawn AFTER the blooms and leaves.
    # Its curved mouth overlaps the lower petal bases and gathers the stems,
    # making the flowers look held by the paper rather than floating above it.
    front = [
        (91, 430 + lift), (116, 439 + lift), (145, 447 + lift),
        (174, 452 + lift), (203, 454 + lift), (232, 452 + lift),
        (261, 447 + lift), (290, 439 + lift), (315, 430 + lift),
        (296, 477 + lift), (269, 520 + lift), (239, 555),
        (216, 579), (203, 588), (190, 579), (167, 555),
        (137, 520 + lift), (110, 477 + lift)
    ]
    pygame.draw.polygon(surface, (225, 211, 194), front)
    pygame.draw.lines(surface, (247, 235, 218), False,
                      front[:9], 2)
    pygame.draw.lines(surface, (166, 139, 121), False,
                      [front[8], front[9], front[10], front[11],
                       front[12], front[13]], 1)

    # Folded side wings overlap the front panel and cradle the outer stems.
    pygame.draw.polygon(surface, (241, 228, 210), [
        (94, 432 + lift), (125, 447 + lift), (153, 492 + lift),
        (181, 548), (198, 583), (181, 568), (148, 525 + lift),
        (116, 474 + lift)
    ])
    pygame.draw.polygon(surface, (235, 220, 200), [
        (312, 432 + lift), (281, 447 + lift), (253, 492 + lift),
        (225, 548), (208, 583), (225, 568), (258, 525 + lift),
        (290, 474 + lift)
    ])

    # Central folded plane: a soft V-shaped crease leading to the tied neck.
    pygame.draw.polygon(surface, (207, 187, 166), [
        (143, 454 + lift), (174, 467 + lift), (203, 480 + lift),
        (232, 467 + lift), (263, 454 + lift), (242, 510 + lift),
        (222, 552), (203, 583), (184, 552), (164, 510 + lift)
    ])
    pygame.draw.lines(surface, (249, 239, 222), False,
                      [(105, 438 + lift), (139, 482 + lift),
                       (171, 536), (198, 582)], 2)
    pygame.draw.lines(surface, (250, 239, 222), False,
                      [(301, 438 + lift), (267, 482 + lift),
                       (235, 536), (208, 582)], 2)
    pygame.draw.lines(surface, (158, 128, 111), False,
                      [(145, 458 + lift), (177, 503 + lift),
                       (198, 565)], 1)
    pygame.draw.lines(surface, (158, 128, 111), False,
                      [(261, 458 + lift), (229, 503 + lift),
                       (208, 565)], 1)

    # Narrow gathered neck, then the ribbon is drawn last so it sits on top.
    pygame.draw.polygon(surface, (145, 105, 91), [
        (184, 574), (222, 574), (216, 603), (203, 612), (190, 603)
    ])
    pygame.draw.polygon(surface, (194, 153, 135), [
        (188, 581), (218, 581), (212, 600), (203, 606), (194, 600)
    ])
    pygame.draw.polygon(surface, (177, 87, 106),
                        [(199, 590), (180, 581), (167, 588), (174, 601), (198, 601)])
    pygame.draw.polygon(surface, (190, 104, 123),
                        [(207, 590), (226, 581), (239, 588), (232, 601), (208, 601)])
    pygame.draw.ellipse(surface, (112, 58, 67), (196, 588, 17, 14))
    pygame.draw.ellipse(surface, (218, 151, 157), (196, 586, 15, 13))
    pygame.draw.ellipse(surface, (246, 202, 193), (199, 589, 8, 6))
    pygame.draw.aaline(surface, (255, 220, 207), (190, 585), (199, 590))
    pygame.draw.aaline(surface, (255, 220, 207), (216, 585), (208, 590))
    pygame.draw.polygon(surface, (151, 66, 89),
                        [(195, 599), (203, 599), (184, 653), (175, 651)])
    pygame.draw.polygon(surface, (151, 66, 89),
                        [(205, 599), (213, 599), (237, 649), (228, 653)])
    pygame.draw.line(surface, (230, 173, 177), (181, 606), (176, 649), 1)
    pygame.draw.line(surface, (230, 173, 177), (232, 606), (235, 645), 1)

def add_sparkles(t):
    if t > 34 and random.random() < 0.32:
        sparkles.append([random.randint(60, 345), random.randint(210, 620), random.uniform(0.6, 1.8), random.randint(18, 42)])
    for p in sparkles[:]:
        p[1] -= p[2]
        p[3] -= 1
        if p[3] <= 0:
            sparkles.remove(p)
        else:
            pygame.draw.circle(scene, (255, 220, 235), (int(p[0]), int(p[1])), 2)


# ----------------------------- BROWSER-FRIENDLY ASYNC MAIN LOOP -----------------------------
async def main():
    start_time = pygame.time.get_ticks() / 1000.0
    running = True
    while running:
        clock.tick(FPS)
        t = pygame.time.get_ticks() / 1000.0 - start_time

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

        # The Christmas room remains the background throughout the entire scene.
        draw_room(scene, t)
        if 7.5 <= t < 10.5:
            draw_envelope(scene, t)

        # Bouquet is drawn into the room only after the letter sequence.
        if t >= 33:
            draw_bouquet(scene, t)
        add_sparkles(t)

        render_ascii(scene)

        # Letter overlays the room; the room remains visible around the paper.
        if 10 <= t < 33:
            draw_letter(t)

        # Final message remains above the bouquet.
        if t >= 38:
            msg = TITLE_FONT.render("Merry Christmas", True, (255, 208, 220))
            screen.blit(msg, (WIDTH // 2 - msg.get_width() // 2, 64))

        pygame.display.flip()
        await asyncio.sleep(0)


asyncio.run(main())

# Battle map di Cucina e Cappella: immagini in build/mappe, qui solo muri, porte, token e segnaposto.
# Ogni mappa ha le sue unità di coordinata: "scale" le porta in px di scena, "grid" sono i px per quadretto.

# Cucina: piano terra di "Blackbriar Manor" (Dread Maps), ritagliato da x 7 a 19 e da y 1 a 17 quadretti.
# Coordinate in quadretti della mappa intera (140 px ciascuno); OX, OY tolgono il ritaglio.
OX, OY = 7, 1

def kitchen():
    def q(*v):  # quadretti della mappa intera -> quadretti del ritaglio
        return tuple(c - (OX if i % 2 == 0 else OY) for i, c in enumerate(v))
    segs = [q(7.8, 1.7, 18, 1.7), q(7.8, 1.7, 7.8, 15.35), q(18, 1.7, 18, 9.55),            # sala da pranzo
            q(7.8, 9.95, 9.8, 9.95), q(10.8, 9.95, 14.95, 9.95), q(14.95, 9.95, 14.95, 9.55),  # sala | cucina
            q(14.95, 9.55, 19, 9.55),                                                       # sala | dispensa
            q(7.8, 15.35, 12, 15.35), q(13, 15.35, 14.95, 15.35),                          # cucina, lato sud
            q(14.95, 9.95, 14.95, 12), q(14.95, 13, 14.95, 15.35),                          # cucina | dispensa
            q(14.95, 15.35, 15.9, 15.35), q(15.9, 15.35, 15.9, 16.35), q(15.9, 16.35, 19, 16.35)]
    doors = [q(9.8, 9.95, 10.8, 9.95),     # cucina <-> sala da pranzo
             q(12, 15.35, 13, 15.35),      # cucina <-> corridoio verso l'Atrio (ingresso)
             q(14.95, 12, 14.95, 13)]      # dispensa (trappola di cardi)
    tokens = ([("Torta Stregata", *q(11.5, 12.5))] +
              [("Utensile Stregato", *q(x, y)) for y in (10.7, 14.6) for x in (8.7, 9.7, 10.7, 11.7, 12.7, 13.7)] +
              [("Arla", *q(17.36, 14.43))])  # PNG: chiusa nella dispensa
    return {"key": "cucina", "name": "Cucina del Maniero", "img": "cucina-blackbriar.jpg", "files": ["cucina-blackbriar.jpg"],
            "w": 12, "h": 16, "scale": 140, "grid": 140, "segs": segs, "doors": doors, "tokens": tokens,
            "note": ("Il Maniero: Cucina", *q(12.5, 16.3))}

# Cappella: mappa "Cursed Chapel" (immagini in build/mappe, 2000x1500, griglia 50 px = 40x30 quadretti).
# Coordinate in px dell'immagine, misurate sui centri dei muri.
CHAPEL_VARIANTS = ["notte-festa", "giorno", "notte", "notte-fuochi", "neve", "neve-notte"]  # la prima è lo sfondo

def chapel():
    segs = [(688, 622, 472, 622), (472, 622, 472, 822), (472, 822, 688, 822),              # nartece
            (688, 488, 688, 622), (688, 822, 688, 960), (688, 488, 1413, 488),            # navata: ovest, nord
            (1413, 488, 1413, 615), (1413, 615, 1425, 615), (1480, 615, 1557, 615),       # presbiterio, lato nord
            (1593, 615, 1765, 615), (1765, 615, 1765, 840), (1765, 840, 1413, 840),
            (1413, 840, 1413, 960), (1413, 960, 1000, 960), (1000, 960, 1000, 1050),      # navata sud e portico
            (900, 1050, 900, 960), (900, 960, 688, 960),
            (1489, 487, 1489, 615), (1489, 487, 1500, 487), (1555, 487, 1712, 487),       # sagrestia
            (1712, 487, 1712, 615)]
    doors = [(900, 1050, 1000, 1050),   # ingresso principale (portico)
             (1425, 615, 1480, 615),    # porta laterale del presbiterio
             (1557, 615, 1593, 615),    # presbiterio <-> sagrestia
             (1500, 487, 1555, 487)]    # sagrestia <-> esterno
    tokens = [("Zia Fatata", 1715, 655), ("Zio Fatato", 1715, 800),  # ai lati dell'altare
              ("Merrin", 1630, 700), ("Drayna", 1630, 760)]  # PNG: gli sposi congelati sul tappeto rosso
    return {"key": "cappella", "name": "Cappella di Hopkirk", "img": f"cursed-chapel-{CHAPEL_VARIANTS[0]}.jpg",
            "files": [f"cursed-chapel-{v}.jpg" for v in CHAPEL_VARIANTS],
            "w": 2000, "h": 1500, "scale": 1, "grid": 50, "segs": segs, "doors": doors, "tokens": tokens,
            "note": ("Cappella di Hopkirk", 950, 1110)}

# Arena: "Arena — Colosseum Battlemap Set" di THET1ME, livello superiore (6400x6400, 128 px = 50x50 quadretti).
# Il muro del podio è un cerchio attorno alla sabbia: poligono a 72 lati; i lati sui cancelli nord e sud sono porte.
import math

def arena():
    cx = cy = 3200; r = 1860; step = 5
    pts = [(round(cx + r * math.cos(math.radians(a))), round(cy + r * math.sin(math.radians(a)))) for a in range(0, 360, step)]
    segs, doors = [], []
    for i, a in enumerate(range(0, 360, step)):
        seg = (*pts[i], *pts[(i + 1) % len(pts)])
        mid = a + step / 2
        (doors if min(abs(mid - 90), abs(mid - 270)) < step else segs).append(seg)  # cancello sud (90°) e nord (270°)
    # ostacoli alti che bloccano la vista (misurati sull'immagine); casse e pedane sono basse e restano aperte
    def ring(x, y, rad, n, rot=0):
        p = [(round(x + rad * math.cos(math.radians(rot + 360 * k / n))), round(y + rad * math.sin(math.radians(rot + 360 * k / n)))) for k in range(n)]
        return [(*p[k], *p[(k + 1) % n]) for k in range(n)]
    def poly(*p):
        return [(*p[k], *p[(k + 1) % len(p)]) for k in range(len(p))]
    segs += ring(3200, 3190, 465, 8, 22.5)                                  # torre centrale ottagonale
    segs += [w for x in (2520, 3880) for y in (2510, 3870) for w in ring(x, y, 160, 12)]  # 4 torrette rotonde
    segs += poly((1669, 2328), (1869, 2328), (1869, 3034), (1669, 3034))      # colonna a ovest
    segs += poly((4531, 3450), (4671, 3460), (4598, 4165), (4451, 4158))      # colonna a est
    names = ["Fata", "Fata Burlona"] * 4
    tokens = [(n, round(cx + 1450 * math.cos(math.radians(22.5 + 45 * k))),
               round(cy + 1450 * math.sin(math.radians(22.5 + 45 * k)))) for k, n in enumerate(names)]
    tokens[0] = (tokens[0][0], 4731, 3034); tokens[4] = (tokens[4][0], 2068, 2368)  # fuori dalle due colonne
    tokens.append(("Tarwin", 3200, 4400))  # PNG: tra i paesani nell'arena, sulla sabbia vicino al cancello sud
    return {"key": "arena", "name": "L'Arena", "img": "arena-sera.png", "files": ["arena-sera.png", "arena-notte.png"],
            "w": 6400, "h": 6400, "scale": 1, "grid": 128, "segs": segs, "doors": doors, "tokens": tokens,
            "note": ("L'Arena", 3200, 1250)}

# Luci: (tipo, x, y) in px di scena, sulle fonti già disegnate nelle mappe; tipi e oscurità in build.py (LIGHT).
LIGHTS = {
    "cucina": ([("fuoco", 1400, 689), ("fuoco", 211, 1611), ("fuoco", 1218, 1700), ("magia", 756, 111)] +
               [("candela", x, y) for x, y in ((478, 700), (667, 700), (1044, 667), (1071, 200), (1351, 211), (173, 933),
                                               (1378, 1582), (1089, 1489), (1200, 2033), (322, 2089))], 0.5),
    "cappella": ([("candela", x, y) for x, y in ((630, 656), (566, 810), (1200, 610), (1200, 830), (1330, 640), (1500, 630),
                                                 (1530, 820), (1720, 660), (1724, 790), (1620, 544))] +
                 [("lanterna", x, 1265) for x in (1360, 1560, 1760)] +
                 [("fata", x, y) for x, y in ((240, 360), (790, 420), (1240, 430), (570, 560), (80, 1030), (690, 1110),
                                              (1360, 1024), (1920, 630))], 0.7),
    # lampioni sul bordo del podio (appena dentro il muro, se no la luce non entra sulla sabbia), palchi e braciere in cima alla torre
    "arena": ([("lampada", round(3200 + 1830 * math.cos(math.radians(11.25 + 22.5 * k))),
                round(3200 + 1830 * math.sin(math.radians(11.25 + 22.5 * k)))) for k in range(16)] +
              [("lampada", 640, 3200), ("lampada", 5760, 3200), ("braciere", 3200, 3190)], 0.35),
}

MAPS = [kitchen(), chapel(), arena()]
for m in MAPS:
    m["lights"], m["darkness"] = LIGHTS[m["key"]]
    assert all(0 <= x <= m["w"] * m["scale"] and 0 <= y <= m["h"] * m["scale"] for _, x, y in m["lights"]), m["key"]
for m in MAPS:  # i token devono stare dentro la mappa
    assert all(0 < x < m["w"] and 0 < y < m["h"] for _, x, y in m["tokens"]), m["key"]

# L'Arena di notte: stessa geometria, token, luci e suoni; cambia sfondo (variante night-combat) e oscurità
MAPS.append({**MAPS[2], "key": "arena-notte", "name": "L'Arena (notte)", "img": "arena-notte.png", "darkness": 0.6, "base": "arena"})

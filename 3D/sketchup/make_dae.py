"""Erxan Mebel — колонна бұрышындағы жұмыс үстелін SketchUp-қа импорттау үшін .dae (Collada) файлына жазады.
Өлшемдер zhumys_ustel.rb скриптіндегімен бірдей (мм).
Іске қосу:  python3 3D/sketchup/make_dae.py  →  3D/sketchup/zhumys_ustel.dae
"""
from pathlib import Path

L, D, H, T, S, CH = 900, 600, 750, 25, 16, 300
NW, ND, STEP2, COL_W = 150, 150, 350, 440
LEFT_WALL, BACK_WALL, WALL_H = 2000, 3000, 2700
X0, X1 = -COL_W, L

MATERIALS = {
    "ldsp_dub": ("ЛДСП дуб", (205, 170, 120), 1.0),
    "ldsp_ak": ("ЛДСП ақ", (240, 240, 236), 1.0),
    "kabyrga": ("Қабырға", (200, 198, 192), 1.0),
    "tutqa": ("Тұтқа", (90, 90, 95), 1.0),
}
DR_H, DR_LEN, RUN = 100, 400, 13  # суырма қуысының биіктігі, бағыттауыш, саңылау
UP_D, UP_Z, UP_H = 250, 1250, 700  # верхний шкаф: тереңдігі, еденнен биіктігі, өз биіктігі
FL_W, FL_P, FL_D, FL_M = 8, 24, 3, 40  # рифленый: ойық ені, қадамы, тереңдігі, жиегі

zt = H - T
PARTS = [  # (атауы, материал, табан нүктелері (x, y), z0, биіктік)
    ("Үстел беті", "ldsp_dub", [(NW, 0), (X1, 0), (X1, D), (0, D), (0, ND), (NW, ND)], zt, T),
    ("Сол бүйір", "ldsp_ak", [(0, ND), (S, ND), (S, D), (0, D)], 0, zt),
    ("Оң бүйір", "ldsp_ak", [(X1 - S, 0), (X1, 0), (X1, D), (X1 - S, D)], 0, zt),
    ("Артқы царга", "ldsp_ak", [(NW, 0), (X1 - S, 0), (X1 - S, S), (NW, S)], zt - CH, CH),
    ("Ұзын қабырға 3 м", "kabyrga", [(NW, -100), (NW + BACK_WALL, -100), (NW + BACK_WALL, 0), (NW, 0)], 0, WALL_H),
    ("Колонна 15x15", "kabyrga", [(0, -100), (NW, -100), (NW, ND), (0, ND)], 0, WALL_H),
    ("Колонна беті 44", "kabyrga", [(X0, -100), (0, -100), (0, STEP2), (X0, STEP2)], 0, WALL_H),
    ("Сол жақ қабырға", "kabyrga",
     [(X0 - 100, -100), (X0, -100), (X0, STEP2 + LEFT_WALL), (X0 - 100, STEP2 + LEFT_WALL)], 0, WALL_H),
]


def rect(name, mat, xa, xb, ya, yb, za, zb):
    return (name, mat, [(xa, ya), (xb, ya), (xb, yb), (xa, yb)], za, zb - za)


def drawer_parts():
    xl, xr, zb = S, X1 - S, zt - DR_H
    xm = (xl + xr) / 2
    out = [
        rect("Суырма: ортаңғы қабырғаша", "ldsp_ak", xm - S / 2, xm + S / 2, S, D, zb, zt),
        ("Суырма: түбі (полка)", "ldsp_ak", [(NW, S), (xr, S), (xr, D), (xl, D), (xl, ND), (NW, ND)], zb - S, S),
    ]
    for n, (a, b) in enumerate([(xl, xm - S / 2), (xm + S / 2, xr)], 1):
        hx = (a + b) / 2
        ca, cb, y1 = a + RUN, b - RUN, D - S
        y0, cz0, cz1 = y1 - DR_LEN, zb + 8, zt - 20
        out += [
            rect(f"Фасад {n}", "ldsp_dub", a + 2, b - 2, D - S, D, zb + 2, zt - 2),
            rect(f"Тұтқа {n}", "tutqa", hx - 64, hx + 64, D, D + 12, zt - DR_H / 2 - 5, zt - DR_H / 2 + 5),
            rect(f"Қорап {n}: сол", "ldsp_ak", ca, ca + S, y0, y1, cz0, cz1),
            rect(f"Қорап {n}: оң", "ldsp_ak", cb - S, cb, y0, y1, cz0, cz1),
            rect(f"Қорап {n}: арты", "ldsp_ak", ca + S, cb - S, y0, y0 + S, cz0, cz1),
            rect(f"Қорап {n}: алды", "ldsp_ak", ca + S, cb - S, y1 - S, y1, cz0, cz1),
            rect(f"Қорап {n}: түбі ДВП", "ldsp_ak", ca, cb, y0, y1, cz0 - 4, cz0),
        ]
    return out


def fluted(name, mat, xa, xb, ya, yb, za, zb):
    """Рифленый фасад: артқы тақта + алдыңғы қабат (рамка мен қырлар), ойықтар арасында бос."""
    yc = yb - FL_D
    out = [rect(name, mat, xa, xb, ya, yc, za, zb)]
    w = (xb - xa) - 2 * FL_M
    n = int((w + FL_P - FL_W) // FL_P)
    if n < 1:
        return out + [rect(name + " (беті)", mat, xa, xb, yc, yb, za, zb)]
    total = n * FL_P - (FL_P - FL_W)
    g0 = xa + ((xb - xa) - total) / 2
    out += [
        rect(name + " (рамка асты)", mat, xa, xb, yc, yb, za, za + FL_M),
        rect(name + " (рамка үсті)", mat, xa, xb, yc, yb, zb - FL_M, zb),
        rect(name + " (рамка сол)", mat, xa, g0, yc, yb, za + FL_M, zb - FL_M),
        rect(name + " (рамка оң)", mat, g0 + total, xb, yc, yb, za + FL_M, zb - FL_M),
    ]
    for i in range(n - 1):
        x = g0 + i * FL_P + FL_W
        out.append(rect(f"{name} (қыр {i + 1})", mat, x, x + FL_P - FL_W, yc, yb, za + FL_M, zb - FL_M))
    return out


def upper_parts():
    xa, xb, za, zb, yb = NW, X1, UP_Z, UP_Z + UP_H, UP_D - S
    zm = (za + zb) / 2
    xm = (xa + xb) / 2
    out = [
        rect("Шкаф: сол бүйір", "ldsp_ak", xa, xa + S, 0, yb, za, zb),
        rect("Шкаф: оң бүйір", "ldsp_ak", xb - S, xb, 0, yb, za, zb),
        rect("Шкаф: қақпағы", "ldsp_ak", xa + S, xb - S, 4, yb, zb - S, zb),
        rect("Шкаф: түбі", "ldsp_ak", xa + S, xb - S, 4, yb, za, za + S),
        rect("Шкаф: полка", "ldsp_ak", xa + S, xb - S, 4, yb - 20, zm - S / 2, zm + S / 2),
        rect("Шкаф: артқы ДВП", "ldsp_ak", xa + S, xb - S, 0, 4, za + S, zb - S),
    ]
    for n, (a, b) in enumerate([(xa + 2, xm - 1.5), (xm + 1.5, xb - 2)], 1):
        hx = b - 30 if n == 1 else a + 30
        out += [
            *fluted(f"Шкаф: есік {n} (МДФ, рифленый)", "ldsp_dub", a, b, yb, UP_D, za + 2, zb - 2),
            rect(f"Шкаф: тұтқа {n}", "tutqa", hx - 5, hx + 5, UP_D, UP_D + 12, za + 40, za + 168),
        ]
    out += fluted("Апшивка (колонна жағы, МДФ, рифленый)", "ldsp_dub", 0, xa, yb, UP_D, za, zb)
    out += [
        rect("Планка: апшивканың асты", "ldsp_dub", 0, xa, ND, yb, za, za + S),
        rect("Планка: апшивканың үсті", "ldsp_dub", 0, xa, ND, yb, zb - S, zb),
    ]
    return out


N_DESK = 4
PARTS[N_DESK:N_DESK] = drawer_parts() + upper_parts()
N_DESK += len(drawer_parts()) + len(upper_parts())


def area(poly):
    return sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1])) / 2


def triangulate(poly):
    """Қарапайым көпбұрышты үшбұрыштарға бөлу (ear clipping), сағат тіліне қарсы ретпен."""
    idx = list(range(len(poly)))
    if area(poly) < 0:
        idx.reverse()
    tris = []

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    def inside(p, a, b, c):
        return cross(a, b, p) >= 0 and cross(b, c, p) >= 0 and cross(c, a, p) >= 0

    while len(idx) > 3:
        for k in range(len(idx)):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            a, b, c = poly[i0], poly[i1], poly[i2]
            if cross(a, b, c) <= 0:
                continue
            if any(inside(poly[j], a, b, c) for j in idx if j not in (i0, i1, i2)):
                continue
            tris.append((i0, i1, i2))
            idx.pop(k)
            break
        else:
            raise ValueError("triangulation failed")
    tris.append(tuple(idx))
    return tris


def prism(poly, z0, h):
    n = len(poly)
    verts = [(x, y, z0) for x, y in poly] + [(x, y, z0 + h) for x, y in poly]
    tris = []
    for a, b, c in triangulate(poly):
        tris.append((a, c, b))              # асты (төмен қарайды)
        tris.append((a + n, b + n, c + n))  # үсті
    ccw = area(poly) > 0
    for i in range(n):
        j = (i + 1) % n
        if ccw:
            tris += [(i, j, j + n), (i, j + n, i + n)]
        else:
            tris += [(j, i, i + n), (j, i + n, j + n)]
    return verts, tris


def build():
    lib_mat, lib_eff, lib_geo, nodes = [], [], [], []
    for mid, (name, (r, g, b), _a) in MATERIALS.items():
        lib_eff.append(
            f'<effect id="{mid}-fx"><profile_COMMON><technique sid="c"><lambert><diffuse>'
            f'<color>{r/255:.4f} {g/255:.4f} {b/255:.4f} 1</color></diffuse></lambert></technique></profile_COMMON></effect>')
        lib_mat.append(f'<material id="{mid}" name="{name}"><instance_effect url="#{mid}-fx"/></material>')
    for k, (name, mid, poly, z0, h) in enumerate(PARTS):
        # SketchUp-та жасыл ось (Y) көзден алысқа қарайды: бөлме −Y жақта болуы үшін Y-ті аударамыз
        verts, tris = prism([(x, -y) for x, y in poly], z0, h)
        gid = f"g{k}"
        pos = " ".join(f"{v:g}" for p in verts for v in p)
        ids = " ".join(str(i) for t in tris for i in t)
        lib_geo.append(
            f'<geometry id="{gid}" name="{name}"><mesh>'
            f'<source id="{gid}-p"><float_array id="{gid}-pa" count="{len(verts)*3}">{pos}</float_array>'
            f'<technique_common><accessor source="#{gid}-pa" count="{len(verts)}" stride="3">'
            f'<param name="X" type="float"/><param name="Y" type="float"/><param name="Z" type="float"/>'
            f'</accessor></technique_common></source>'
            f'<vertices id="{gid}-v"><input semantic="POSITION" source="#{gid}-p"/></vertices>'
            f'<triangles material="m" count="{len(tris)}"><input semantic="VERTEX" source="#{gid}-v" offset="0"/>'
            f'<p>{ids}</p></triangles></mesh></geometry>')
        nodes.append(
            f'<node id="n{k}" name="{name}"><instance_geometry url="#{gid}"><bind_material><technique_common>'
            f'<instance_material symbol="m" target="#{mid}"/></technique_common></bind_material>'
            f'</instance_geometry></node>')
    desk = "".join(nodes[:N_DESK])
    walls = "".join(nodes[N_DESK:])
    return (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<COLLADA xmlns="http://www.collada.org/2005/11/COLLADASchema" version="1.4.1">'
        '<asset><unit name="millimeter" meter="0.001"/><up_axis>Z_UP</up_axis></asset>'
        f'<library_effects>{"".join(lib_eff)}</library_effects>'
        f'<library_materials>{"".join(lib_mat)}</library_materials>'
        f'<library_geometries>{"".join(lib_geo)}</library_geometries>'
        '<library_visual_scenes><visual_scene id="s" name="Erxan Mebel">'
        f'<node id="desk" name="Жұмыс үстелі {L}x{D}x{H}">{desk}</node>'
        f'<node id="walls" name="Қабырға мен колонна">{walls}</node>'
        '</visual_scene></library_visual_scenes>'
        '<scene><instance_visual_scene url="#s"/></scene></COLLADA>\n')


if __name__ == "__main__":
    out = Path(__file__).with_name("zhumys_ustel.dae")
    out.write_text(build(), encoding="utf-8")
    import json, sys
    if len(sys.argv) > 1:  # алдын ала көрініс үшін бөлшектер тізімі
        Path(sys.argv[1]).write_text(json.dumps(
            [{"name": n, "color": MATERIALS[m][1], "poly": p, "z0": z, "h": h} for n, m, p, z, h in PARTS]))
    print(out)

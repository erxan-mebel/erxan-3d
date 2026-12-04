# encoding: UTF-8
# Erxan Mebel — колоннаның баспалдағынан басталатын түзу жұмыс үстелі, 2 суырмамен.
# SketchUp: Расширения → Разработчик → Консоль Ruby → осы мәтінді түгел қойып, Enter.
# Өлшемдер миллиметрмен. x = 0 — колоннаның 20-лық қыры, y — 3 метрлік қабырғадан бөлмеге қарай.
module ErxanDesk
  COL_W = 440   # колоннаның беті (сол жақ қабырғадан 20-лық қырға дейін)
  STEP2 = 350   # колоннаның 3 м қабырғадан шығып тұрғаны: 20 + 15
  NW = 150; ND = 150 # кіші баспалдақ 15x15
  L  = 900      # үстелдің ұзындығы: колоннаның 20-лық қырынан оң жақ шетіне дейін
  D  = 600      # тереңдігі 3 м қабырғадан (колоннаның бетінен D - STEP2 = 250 алға шығады)
  H  = 750; T = 25; S = 16; CH = 300
  LEFT_WALL = 2000; BACK_WALL = 3000
  WALLS = true  # қабырғаны да салу
  # Суырмалар (үстел бетінің астында, 3 м қабырға жағында, 2 дана қатар)
  DR_H   = 100  # суырма қуысының биіктігі (фасад ≈ 96)
  DR_LEN = 400  # бағыттауыштың (направляющая) ұзындығы (колоннаға тимеуі үшін 400)
  RUN    = 13   # шарикті бағыттауышқа әр жақтан саңылау

  def self.part(parent, name, xy, z0, h, mat)
    g = parent.entities.add_group
    g.name = name
    # SketchUp-та жасыл ось (Y) көзден алысқа қарайды: бөлме −Y жақта
    f = g.entities.add_face(xy.map { |x, y| Geom::Point3d.new(x.mm, -y.mm, z0.mm) })
    f.reverse! if f.normal.z < 0
    f.pushpull(h.mm)
    g.material = mat
  end

  def self.box(parent, name, xa, xb, ya, yb, za, zb, mat)
    part(parent, name, [[xa, ya], [xb, ya], [xb, yb], [xa, yb]], za, zb - za, mat)
  end

  # Үстел бетінің астындағы 2 суырма: сол жақ қабырғашасы, ортаңғы қабырғаша, түбі, фасадтар, қораптар
  def self.drawers(desk, x1, zt, body, front, metal)
    g = desk.entities.add_group
    g.name = 'Суырмалар 2 дана'
    xl = S; xr = x1 - S             # сол және оң бүйірдің ішкі беті
    zb = zt - DR_H                  # қуыстың асты
    xm = (xl + xr) / 2.0
    box(g, 'Суырма: ортаңғы қабырғаша', xm - S / 2.0, xm + S / 2.0, S, D, zb, zt, body)
    # полка колоннаның 15x15 баспалдағына кесілген
    part(g, 'Суырма: түбі (полка)', [[NW, S], [xr, S], [xr, D], [xl, D], [xl, ND], [NW, ND]], zb - S, S, body)
    [[xl, xm - S / 2.0], [xm + S / 2.0, xr]].each_with_index do |(a, b), i|
      n = i + 1
      box(g, "Фасад #{n}", a + 2, b - 2, D - S, D, zb + 2, zt - 2, front)
      hx = (a + b) / 2.0
      box(g, "Тұтқа #{n}", hx - 64, hx + 64, D, D + 12, zt - DR_H / 2.0 - 5, zt - DR_H / 2.0 + 5, metal)
      ca = a + RUN; cb = b - RUN; y1 = D - S; y0 = y1 - DR_LEN
      cz0 = zb + 8; cz1 = zt - 20
      box(g, "Қорап #{n}: сол", ca, ca + S, y0, y1, cz0, cz1, body)
      box(g, "Қорап #{n}: оң", cb - S, cb, y0, y1, cz0, cz1, body)
      box(g, "Қорап #{n}: арты", ca + S, cb - S, y0, y0 + S, cz0, cz1, body)
      box(g, "Қорап #{n}: алды", ca + S, cb - S, y1 - S, y1, cz0, cz1, body)
      box(g, "Қорап #{n}: түбі ДВП", ca, cb, y0, y1, cz0 - 4, cz0, body)
    end
  end

  def self.mat(model, name, rgb)
    m = model.materials[name] || model.materials.add(name)
    m.color = Sketchup::Color.new(*rgb)
    m
  end

  def self.build
    model = Sketchup.active_model
    model.start_operation('Жұмыс үстелі', true)
    oak = mat(model, 'ЛДСП дуб', [205, 170, 120])
    white = mat(model, 'ЛДСП ақ', [240, 240, 236])
    wallm = mat(model, 'Қабырға', [200, 198, 192])
    x0 = -COL_W; x1 = L; zt = H - T

    desk = model.active_entities.add_group
    desk.name = "Жұмыс үстелі #{L}x#{D}x#{H}"
    part(desk, 'Үстел беті', [[NW, 0], [x1, 0], [x1, D], [0, D], [0, ND], [NW, ND]], zt, T, oak)
    part(desk, 'Сол бүйір', [[0, ND], [S, ND], [S, D], [0, D]], 0, zt, white)
    part(desk, 'Оң бүйір', [[x1 - S, 0], [x1, 0], [x1, D], [x1 - S, D]], 0, zt, white)
    part(desk, 'Артқы царга', [[NW, 0], [x1 - S, 0], [x1 - S, S], [NW, S]], zt - CH, CH, white)
    drawers(desk, x1, zt, white, oak, mat(model, 'Тұтқа', [90, 90, 95]))

    if WALLS
      w = model.active_entities.add_group
      w.name = 'Қабырға мен колонна'
      part(w, 'Ұзын қабырға 3 м', [[NW, -100], [NW + BACK_WALL, -100], [NW + BACK_WALL, 0], [NW, 0]], 0, 2700, wallm)
      part(w, 'Колонна 15x15', [[0, -100], [NW, -100], [NW, ND], [0, ND]], 0, 2700, wallm)
      part(w, 'Колонна беті 44', [[x0, -100], [0, -100], [0, STEP2], [x0, STEP2]], 0, 2700, wallm)
      part(w, 'Сол жақ қабырға', [[x0 - 100, -100], [x0, -100], [x0, STEP2 + LEFT_WALL], [x0 - 100, STEP2 + LEFT_WALL]], 0, 2700, wallm)
    end

    model.commit_operation
    model.active_view.zoom_extents
    puts "Дайын: #{desk.name}"
  end
end

ErxanDesk.build

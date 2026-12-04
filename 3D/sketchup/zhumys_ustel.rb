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
  # Верхний шкаф (үстелдің үстінде, колоннаның баспалдағынан оң шетке дейін)
  UP_D  = 250   # тереңдігі (есікпен бірге)
  UP_Z  = 1250  # еденнен шкафтың астына дейін (үстелден 50 см жоғары)
  UP_H  = 900   # шкафтың биіктігі
  OPEN_H = 250  # астындағы ашық сөренің биіктігі (есіксіз)
  # Фрезамен выборка: фасадтың шетінен ішке қарай рамка тәрізді ойық
  FR_M = 60     # шетінен ойыққа дейін
  FR_W = 8      # ойықтың ені
  FR_D = 3      # ойықтың тереңдігі

  def self.part(parent, name, xy, z0, h, mat)
    g = parent.entities.add_group
    g.name = name
    # SketchUp-та жасыл ось (Y) көзден алысқа қарайды: бөлме −Y жақта
    f = g.entities.add_face(xy.map { |x, y| Geom::Point3d.new(x.mm, -y.mm, z0.mm) })
    f.reverse! if f.normal.z < 0
    f.pushpull(h.mm)
    g.material = mat
    g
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

  # Выборка: фасадтың алдыңғы бетіне рамка тәрізді ойық фрезерлеу
  def self.frame_groove(g, xa, xb, za, zb, yf)
    m = [FR_M, (xb - xa) / 4.0, (zb - za) / 4.0].min
    pt = ->(x, z) { Geom::Point3d.new(x.mm, -yf.mm, z.mm) }
    o = [[xa + m, za + m], [xb - m, za + m], [xb - m, zb - m], [xa + m, zb - m]]
    i = [[xa + m + FR_W, za + m + FR_W], [xb - m - FR_W, za + m + FR_W], [xb - m - FR_W, zb - m - FR_W], [xa + m + FR_W, zb - m - FR_W]]
    g.entities.add_face(o.map { |x, z| pt.(x, z) })
    g.entities.add_face(i.map { |x, z| pt.(x, z) })
    ring = g.entities.grep(Sketchup::Face).select { |f| f.normal.y.abs > 0.99 && f.loops.size == 2 }.min_by(&:area)
    return unless ring
    ring.reverse! if ring.normal.y > 0
    ring.pushpull(-FR_D.mm)
  end

  # Верхний шкаф: 2 есік, 1 полка, артқы ДВП, колонна жағындағы апшивка
  def self.upper(desk_parent, x1, body, front, metal)
    g = desk_parent.add_group
    g.name = "Верхний шкаф #{x1 - NW}x#{UP_D}x#{UP_H}"
    xa = NW; xb = x1; za = UP_Z; zb = UP_Z + UP_H
    yb = UP_D - S                     # корпустың алдыңғы шеті (есік алдында)
    box(g, 'Шкаф: сол бүйір', xa, xa + S, 0, yb, za, zb, body)
    box(g, 'Шкаф: оң бүйір', xb - S, xb, 0, yb, za, zb, body)
    box(g, 'Шкаф: қақпағы', xa + S, xb - S, 4, yb, zb - S, zb, body)
    box(g, 'Шкаф: түбі', xa + S, xb - S, 4, yb, za, za + S, body)
    zo = za + OPEN_H                  # ашық сөренің үсті / есіктердің асты
    box(g, 'Шкаф: ашық сөренің үсті (полка)', xa + S, xb - S, 4, yb, zo, zo + S, body)
    zm = (zo + S + zb) / 2.0
    box(g, 'Шкаф: ішкі полка', xa + S, xb - S, 4, yb - 20, zm - S / 2.0, zm + S / 2.0, body)
    box(g, 'Шкаф: артқы ДВП', xa + S, xb - S, 0, 4, za + S, zb - S, body)
    xm = (xa + xb) / 2.0
    [[xa + 2, xm - 1.5], [xm + 1.5, xb - 2]].each_with_index do |(a, b), i|
      n = i + 1
      door = box(g, "Шкаф: есік #{n} (МДФ, выборка)", a, b, yb, UP_D, zo + 2, zb - 2, front)
      frame_groove(door, a, b, zo + 2, zb - 2, UP_D)
      hx = n == 1 ? b - 30 : a + 30       # тұтқа есіктің ішкі шетінде, төменгі жағында
      box(g, "Шкаф: тұтқа #{n}", hx - 5, hx + 5, UP_D, UP_D + 12, zo + 40, zo + 168, metal)
    end
    # колоннаның алдындағы бос жерді жабатын апшивка (есіктің түсімен, выборка)
    clad = box(g, 'Апшивка (колонна жағы, МДФ, выборка)', 0, xa, yb, UP_D, za, zb, front)
    frame_groove(clad, 0, xa, za, zb, UP_D)
    # апшивканың асты мен үсті: колоннаға дейін жабатын планкалар
    box(g, 'Планка: апшивканың асты', 0, xa, ND, yb, za, za + S, front)
    box(g, 'Планка: апшивканың үсті', 0, xa, ND, yb, zb - S, zb, front)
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
    metal = mat(model, 'Тұтқа', [90, 90, 95])
    drawers(desk, x1, zt, white, oak, metal)
    upper(model.active_entities, x1, white, oak, metal)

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

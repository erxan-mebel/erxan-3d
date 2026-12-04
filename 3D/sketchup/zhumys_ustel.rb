# encoding: UTF-8
# Erxan Mebel — колоннаны айнала өтетін түзу жұмыс үстелі.
# SketchUp: Расширения → Разработчик → Консоль Ruby → осы мәтінді түгел қойып, Enter.
# Өлшемдер миллиметрмен. x = 0 — колоннаның 20-лық қыры, y — 3 метрлік қабырғадан бөлмеге қарай.
module ErxanDesk
  COL_W = 440   # колоннаның беті (сол жақ қабырғадан 20-лық қырға дейін)
  STEP2 = 350   # колоннаның 3 м қабырғадан шығып тұрғаны: 20 + 15
  NW = 150; ND = 150 # кіші баспалдақ 15x15
  L  = 1600     # үстелдің жалпы ұзындығы (сол жақ қабырғадан)
  D  = 600      # тереңдігі 3 м қабырғадан (колоннаның алдында D - STEP2 = 250 қалады)
  H  = 750; T = 25; S = 16; CH = 300
  LEFT_WALL = 2000; BACK_WALL = 3000
  WALLS = true  # қабырғаны да салу

  def self.part(parent, name, xy, z0, h, mat)
    g = parent.entities.add_group
    g.name = name
    # SketchUp-та жасыл ось (Y) көзден алысқа қарайды: бөлме −Y жақта
    f = g.entities.add_face(xy.map { |x, y| Geom::Point3d.new(x.mm, -y.mm, z0.mm) })
    f.reverse! if f.normal.z < 0
    f.pushpull(h.mm)
    g.material = mat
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
    x0 = -COL_W; x1 = x0 + L; zt = H - T

    desk = model.active_entities.add_group
    desk.name = "Жұмыс үстелі #{L}x#{D}x#{H}"
    part(desk, 'Үстел беті', [[x0, STEP2], [0, STEP2], [0, ND], [NW, ND], [NW, 0], [x1, 0], [x1, D], [x0, D]], zt, T, oak)
    part(desk, 'Сол бүйір', [[x0, STEP2], [x0 + S, STEP2], [x0 + S, D], [x0, D]], 0, zt, white)
    part(desk, 'Оң бүйір', [[x1 - S, 0], [x1, 0], [x1, D], [x1 - S, D]], 0, zt, white)
    part(desk, 'Артқы царга', [[NW, 0], [x1 - S, 0], [x1 - S, S], [NW, S]], zt - CH, CH, white)
    part(desk, 'Колонна алдындағы царга', [[x0 + S, STEP2], [0, STEP2], [0, STEP2 + S], [x0 + S, STEP2 + S]], zt - CH, CH, white)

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

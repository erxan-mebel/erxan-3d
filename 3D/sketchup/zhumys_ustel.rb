# encoding: UTF-8
# Erxan Mebel — колонна тұрған бұрыштағы түзу жұмыс үстелі.
# SketchUp: Window → Ruby Console → осы файлдың мәтінін түгел қойып, Enter.
#
# Өлшемдер миллиметрмен. Фото мен жоспардан шамамен алынды — нақты өлшегеннен кейін осы жерді түзетіңіз.
L   = 900   # үстелдің ұзындығы: колоннаның 20-лық қырынан оң жақ шетіне дейін
D   = 350   # тереңдігі (35 = колоннаның бетімен бір сызықта; көбейтсеңіз, колоннадан алға шығады)
D1  = D     # тік төртбұрыш: екі шеті бірдей
D2  = D
H   = 750   # биіктігі (еденнен үстел бетіне дейін)
T   = 25    # үстел бетінің қалыңдығы (ЛДСП 25)
S   = 16    # бүйірлер мен царганың қалыңдығы (ЛДСП 16)
CH  = 300   # артқы царганың биіктігі
NW  = 150   # колоннадағы кіші баспалдақтың ені (15)  — үстел бетінен кесіледі
ND  = 150   # кіші баспалдақтың тереңдігі (15)
STEP2 = 350 # колоннаның негізгі қабырғадан шығып тұрғаны: 20 + 15 = 35
COL_W = 600 # колоннаның алдыңғы беті (60)
LEFT_WALL = 2000 # сол жақтағы ұзын қабырға (шамамен)
BACK_WALL = 3000 # оң жақтағы ұзын қабырға (3 м)
WALLS = true # колонна мен қабырғаны шамамен сызу (керек болмаса — false)

module ErxanDesk
  def self.mm(v)
    v.mm
  end

  def self.depth_at(x)
    D1 + (D2 - D1) * x.to_f / L
  end

  def self.part(parent, name, xy, z0, h, mat)
    g = parent.entities.add_group
    g.name = name
    # SketchUp-та жасыл ось (Y) көзден алысқа қарайды: бөлме −Y жақта, қабырға +Y жақта
    pts = xy.map { |x, y| Geom::Point3d.new(mm(x), -mm(y), mm(z0)) }
    f = g.entities.add_face(pts)
    f.reverse! if f.normal.z < 0
    f.pushpull(mm(h))
    g.material = mat
    g
  end

  def self.mat(model, name, rgb, alpha = 1.0)
    m = model.materials[name] || model.materials.add(name)
    m.color = Sketchup::Color.new(*rgb)
    m.alpha = alpha
    m
  end

  def self.build
    model = Sketchup.active_model
    model.start_operation('Жұмыс үстелі', true)
    oak   = mat(model, 'ЛДСП дуб', [205, 170, 120])
    white = mat(model, 'ЛДСП ақ',  [240, 240, 236])
    wallm = mat(model, 'Қабырға',  [200, 198, 192])

    desk = model.active_entities.add_group
    desk.name = "Жұмыс үстелі #{L}x#{D}x#{H}"
    zt = H - T

    # Үстел беті: тік төртбұрыш, артқы сол бұрышы колоннаның баспалдағына кесілген
    part(desk, 'Үстел беті', [[NW, 0], [L, 0], [L, D2], [0, D1], [0, ND], [NW, ND]], zt, T, oak)
    part(desk, 'Сол бүйір',  [[0, ND], [S, ND], [S, depth_at(S)], [0, D1]], 0, zt, white)
    part(desk, 'Оң бүйір',   [[L - S, 0], [L, 0], [L, D2], [L - S, depth_at(L - S)]], 0, zt, white)
    part(desk, 'Артқы царга', [[NW, 0], [L - S, 0], [L - S, S], [NW, S]], zt - CH, CH, white)

    if WALLS
      w = model.active_entities.add_group
      w.name = 'Қабырға мен колонна (шамамен)'
      hh = 2700
      part(w, 'Ұзын қабырға 3 м',   [[NW, -100], [NW + BACK_WALL, -100], [NW + BACK_WALL, 0], [NW, 0]], 0, hh, wallm)
      part(w, 'Колонна, 15x15 баспалдақ', [[0, -100], [NW, -100], [NW, ND], [0, ND]], 0, hh, wallm)
      part(w, 'Колонна, беті 60',   [[-COL_W, -100], [0, -100], [0, STEP2], [-COL_W, STEP2]], 0, hh, wallm)
      part(w, 'Сол жақ ұзын қабырға', [[-COL_W - 100, -100], [-COL_W, -100], [-COL_W, STEP2 + LEFT_WALL], [-COL_W - 100, STEP2 + LEFT_WALL]], 0, hh, wallm)
    end

    model.commit_operation
    model.active_view.zoom_extents
    puts "Дайын: #{desk.name}"
  end
end

ErxanDesk.build

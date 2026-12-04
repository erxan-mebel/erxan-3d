# encoding: UTF-8
# Erxan Mebel — бұрыштағы жұмыс үстелі (трапеция пішінді).
# SketchUp: Window → Ruby Console, сосын:  load 'C:/жол/zhumys_ustel.rb'
# (немесе файлдың мәтінін түгел Ruby Console-ға көшіріп, Enter басыңыз)
#
# Өлшемдер миллиметрмен. Өзгерту керек болса — тек осы жерді түзетіңіз.
L   = 900   # үстелдің ұзындығы (қабырға бойымен)
D1  = 440   # сол жақтағы тереңдік (сөре / қабырға жағы)
D2  = 600   # оң жақтағы тереңдік (кереует жағы)
H   = 750   # жалпы биіктігі (еденнен үстелдің бетіне дейін)
T   = 25    # үстел бетінің қалыңдығы (ЛДСП 25)
S   = 16    # бүйірлер мен царганың қалыңдығы (ЛДСП 16)
CH  = 300   # артқы царганың биіктігі

module ErxanDesk
  def self.mm(v) = v.mm

  def self.depth_at(x) = D1 + (D2 - D1) * x.to_f / L

  # Табаны (xy нүктелері) z0 биіктікте, h-қа көтерілген бөлшек
  def self.part(parent, name, xy, z0, h, mat)
    g = parent.entities.add_group
    g.name = name
    pts = xy.map { |x, y| Geom::Point3d.new(mm(x), mm(y), mm(z0)) }
    f = g.entities.add_face(pts)
    f.reverse! if f.normal.z < 0
    f.pushpull(mm(h))
    g.material = mat
    g
  end

  def self.build
    model = Sketchup.active_model
    model.start_operation('Жұмыс үстелі', true)
    mats = model.materials
    oak   = mats['ЛДСП дуб'] || mats.add('ЛДСП дуб').tap { |m| m.color = Sketchup::Color.new(205, 170, 120) }
    white = mats['ЛДСП ақ']  || mats.add('ЛДСП ақ').tap  { |m| m.color = Sketchup::Color.new(240, 240, 236) }

    desk = model.active_entities.add_group
    desk.name = "Жұмыс үстелі #{L}x#{D1}/#{D2}x#{H}"
    zt = H - T

    part(desk, 'Үстел беті', [[0, 0], [L, 0], [L, D2], [0, D1]], zt, T, oak)
    part(desk, 'Сол бүйір',  [[0, 0], [S, 0], [S, depth_at(S)], [0, D1]], 0, zt, white)
    part(desk, 'Оң бүйір',   [[L - S, 0], [L, 0], [L, D2], [L - S, depth_at(L - S)]], 0, zt, white)
    part(desk, 'Артқы царга', [[S, 0], [L - S, 0], [L - S, S], [S, S]], zt - CH, CH, white)

    model.commit_operation
    Sketchup.active_model.active_view.zoom_extents
    puts "Дайын: #{desk.name}"
  end
end

ErxanDesk.build

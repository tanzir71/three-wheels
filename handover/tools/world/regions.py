"""One entry per region. This is the file to edit: everything else follows from it.
nodes: name -> (x, z) in metres from the centre, +x east, +z south. links: pairs, the path search finds the road between them.
gates: side -> (the last named place, z of the straight piece of the pass, skin). z must be a multiple of 2.5 and 30 m beside the place, so the road bends.
spurs: three short side tracks, each from the middle of a long road to something worth it. The bake finds the spot.
rim: how high the land rises along the edge of the map, where there is no pass. bankup: how much a forest road runs in a cut.
squash: how many real metres one game metre stands for, sideways. lift: height kept, 0..1."""
R = dict(
 srimangal=dict(lat=24.300, lon=91.770, squash=3, lift=.55, smooth=22, half=2.6, grade=.075, noise=(9, 135, 2), water=None,
  gates=dict(east=('Kamalganj', 250, 'bamboo'), west=('Sreemangal', -590, 'rain')), spurs=('hill', 'stall', 'hill'), rim=20, bankup=1.0,
  nodes=dict(Sreemangal=(-980, -620), TeaResearch=(-420, -760), GrandSultan=(180, -330), Lawachara=(860, -560), Kamalganj=(990, 220), Madhabpur=(420, 760), Nurjahan=(-320, 380), Bhanugach=(-900, 260)),
  links=[('Sreemangal', 'TeaResearch'), ('TeaResearch', 'GrandSultan'), ('GrandSultan', 'Lawachara'), ('Lawachara', 'Kamalganj'), ('Kamalganj', 'Madhabpur'), ('Madhabpur', 'Nurjahan'), ('Nurjahan', 'GrandSultan'), ('Nurjahan', 'Bhanugach'), ('Bhanugach', 'Sreemangal')]),
 haor=dict(lat=24.430, lon=91.050, squash=3, lift=0, smooth=0, half=3.6, grade=.2, noise=(0, 200, 1), water=0.0, bed=-2.2, bank=2.3, mounds=1,
  gates=dict(east=('Bajitpur', -530, 'rain'), west=('Nikli', 790, 'haze')), spurs=('shore', 'stall', 'shore'), rim=0, bankup=0,
  nodes=dict(Itna=(-1000, -900), Mithamain=(-120, -80), Austagram=(820, 860), Nikli=(-860, 820), Bajitpur=(960, -500)),
  links=[('Itna', 'Mithamain'), ('Mithamain', 'Austagram'), ('Mithamain', 'Nikli'), ('Mithamain', 'Bajitpur'), ('Bajitpur', 'Austagram')], curve=140),
 panghmapha=dict(lat=19.560, lon=98.210, squash=3, lift=.34, smooth=26, half=2.9, grade=.13, noise=(6, 90, 2), water=None, karst=1,
  gates=dict(east=('BanYaPaNae', -10, 'cloud'), west=('SopPong', 670, 'bamboo')), spurs=('hill', 'stall', 'hill'), rim=22, bankup=1.1,
  nodes=dict(SopPong=(-940, 640), BanRai=(-420, 180), BanJabo=(80, -420), BanMaeLana=(760, -820), BanYaPaNae=(960, -40), ThamLot=(300, 640)),
  links=[('SopPong', 'BanRai'), ('BanRai', 'BanJabo'), ('BanJabo', 'BanMaeLana'), ('BanMaeLana', 'BanYaPaNae'), ('BanYaPaNae', 'ThamLot'), ('ThamLot', 'SopPong'), ('BanRai', 'ThamLot')]),
 kutch=dict(lat=23.905, lon=69.880, squash=3, lift=.0, smooth=0, half=3.4, grade=.2, noise=(.5, 160, 2), water=-.32, bed=-.12, bank=1.25,
  gates=dict(east=('Dholavira', 650, 'haze'), west=('Khavda', -730, 'dust')), spurs=('shore', 'stall', 'shore'), rim=0, bankup=0,
  nodes=dict(Khavda=(-990, -760), KunariyaJam=(-460, -200), Causeway=(140, 80), Dholavira=(990, 620), Dhrobana=(-820, 620), KalaDungar=(260, -900)),
  links=[('Khavda', 'KunariyaJam'), ('KunariyaJam', 'Causeway'), ('Causeway', 'Dholavira'), ('KunariyaJam', 'Dhrobana'), ('Dhrobana', 'Causeway'), ('Khavda', 'KalaDungar'), ('KalaDungar', 'Causeway')], curve=60),
 magadi=dict(lat=-1.500, lon=36.560, squash=3, lift=.30, smooth=22, half=3.0, grade=.08, noise=(3, 160, 2), water=None,
  gates=dict(east=('KonaBaridi', -830, 'dust'), west=('Olorgesailie', -170, 'rock')), spurs=('hill', 'stall', 'hill'), rim=14, bankup=.35,
  nodes=dict(KonaBaridi=(960, -860), Olepolos=(420, -340), KampiYaBibi=(-180, 160), Oltepesi=(-760, 760), Olorgesailie=(-940, -140), Ngong=(-60, -960)),
  links=[('KonaBaridi', 'Olepolos'), ('Olepolos', 'KampiYaBibi'), ('KampiYaBibi', 'Oltepesi'), ('Oltepesi', 'Olorgesailie'), ('Olorgesailie', 'KampiYaBibi'), ('Olorgesailie', 'Ngong'), ('Ngong', 'KonaBaridi'), ('Ngong', 'Olepolos')]),
 simien=dict(lat=13.235, lon=38.035, squash=3, lift=.36, smooth=18, half=2.7, grade=.14, noise=(5, 120, 3), water=None,
  gates=dict(east=('Ambaras', 190, 'rock'), west=('Debark', 390, 'cloud')), spurs=('hill', 'stall', 'hill'), rim=16, bankup=.45, level=11, lift_at=((-990, 420, 760, 105),),
  nodes=dict(Debark=(-990, 420), BuyitRas=(-380, 60), Sankaber=(320, -160), Ambaras=(980, 160), Michibi=(260, 760), Adisgey=(-420, 860)),
  links=[('Debark', 'BuyitRas'), ('BuyitRas', 'Sankaber'), ('Sankaber', 'Ambaras'), ('Ambaras', 'Michibi'), ('Michibi', 'Sankaber'), ('Michibi', 'Adisgey'), ('Adisgey', 'Debark')]))

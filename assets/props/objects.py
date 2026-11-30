"""Props of the darkroom in the mother's closed photo studio (docs/기획/기획_마스터.md) for the 4-view 3D pipeline
(3d/runtime/tools/prop_pipeline.py). IDs, names and roles: docs/기획/오브젝트_목록.md (updated 2026-11-21 to the master). size = (width, depth, height) in cm, front view = width x height.
desc = the look in detail (real darkroom gear, the mother's old studio, Doyun's traces). Surfaces that must carry readable text stay blank;
the text goes on later as flat document textures.
"""

O = []


def add(oid, name, size, desc, faces=40000):
    O.append({"id": oid, "name": name, "size": size, "desc": desc, "faces": faces})


# ---------- F: furniture and large fixtures ----------
add("F01_chair", "의자 (방 중앙)", (45, 45, 85),
    "One single old plain wooden kitchen chair (exactly one backrest, no second back, no armrests) with a tall back of five vertical spindles under a curved top rail, a flat "
    "square seat worn pale in the middle, four turned legs joined by stretchers; dark brown varnish chipped and "
    "rubbed off on the edges, scratches, dried chemical drips on the seat.")
add("F02_desk", "작업 책상 (계획 벽 아래)", (120, 60, 75),
    "A small old dark-stained wooden writing desk with a single pedestal of three drawers on the right side and "
    "open knee space on the left; small brass drawer pulls, the top drawer has a small keyhole; the top is "
    "scratched with knife marks, ring stains from mugs and a cigarette burn; worn edges showing lighter wood.", 60000)
add("F03_sink_counter", "현상 싱크대 (젖은 쪽)", (200, 70, 90),
    "A long low stainless-steel darkroom sink counter 200 cm long, much longer than high, on a welded steel frame (not a small single sink): a very shallow flat-bottomed sink only "
    "15 cm deep with a raised lip running the full length, wide enough for four developing trays in a row (not a "
    "deep tub), an old chrome mixer tap with a long gooseneck spout at the back, a drain "
    "hole at one end; the steel is dull, water-spotted and stained brown and yellow by developer; under it an open "
    "shelf of grey painted steel. Nothing stands in the sink.", 60000)
add("F04_enlarger_bench", "확대기 작업대 (마른 쪽)", (140, 65, 90),
    "A sturdy old wooden workbench with a thick plank top painted matte black and worn through to bare wood at the "
    "front edge, four square legs, a lower shelf; the top is empty and dusty with a few scratches.", 50000)
add("F05_enlarger", "확대기", (45, 60, 110),
    "A vintage black-and-white photographic enlarger: a heavy flat black baseboard, a tall chrome-plated steel "
    "column rising from its back edge, a black enamel lamp head with cooling fins and a negative carrier slot, a "
    "folding black bellows below it, a lens with a focusing knob and a red swing-away filter; height crank wheel "
    "on the column; chipped enamel and fingerprints on the chrome.", 60000)
add("F06_camp_cot", "간이침대와 침낭", (190, 70, 45),
    "A long low folding military-style camp cot, a full-length bed 190 cm long and only 45 cm high, much longer than wide (not a stool); the front view shows the long side, 190 cm across with an olive-green canvas bed on a dark aluminium X-frame, with a "
    "crumpled dark green sleeping bag half unzipped on it and a flat grey pillow; the canvas is stained and "
    "sagging, worn from many nights of use.", 50000)
add("F07_armchair", "낡은 안락의자", (80, 80, 90),
    "A worn old moss-green fabric armchair with a high back, rounded arms and short dark wooden legs; the fabric "
    "is faded, threadbare on the arms, with a small tear showing yellow foam, and a crumpled grey wool blanket "
    "thrown over one arm.", 50000)
add("F08_low_shelf", "작은 선반 (개인 구석)", (60, 30, 60),
    "A small low two-tier wooden shelf unit, painted off-white long ago and now chipped to bare wood, with a "
    "slightly warped top board; empty.", 30000)
add("F09_crate", "나무 궤짝 (금고 받침)", (50, 40, 40),
    "An old wooden shipping crate made of rough grey-brown slats with gaps between them, nailed corners, faded "
    "blank stencil patches, splinters and dark water stains; two blank official paper notices pasted on one side, "
    "curling at the corners (the studio closure notice and a redevelopment notice, text added later).", 30000)
add("F10_flat_file", "도면함 (사슬로 잠김)", (110, 80, 75),
    "A tall grey steel flat-file cabinet with five wide shallow map drawers, each with a long recessed handle and a "
    "blank label holder; a heavy rusty steel chain wrapped around the whole cabinet twice and locked with a big "
    "brass padlock at the front; scuffed paint, rust at the bottom edge.", 60000)
add("F11_large_format_camera", "대형 카메라와 삼각대", (60, 70, 160),
    "A vintage wooden large-format studio camera of varnished brown wood and brass fittings with a long black "
    "pleated bellows and a brass lens on the front standard, mounted on a heavy wooden studio tripod with three "
    "legs; a black focusing cloth is draped over its back; thick dust on top.", 60000)
add("F12_studio_light", "사진관 조명 (우산)", (90, 90, 180),
    "An old photo-studio flash light on a tall black three-legged metal stand, with a round silver reflector head "
    "and a large white shoot-through umbrella mounted on it, the umbrella yellowed and torn at one edge, a coiled "
    "black cable hanging from the head; dusty.", 50000)
add("F13_backdrop_roll", "말아 둔 배경지", (40, 40, 220),
    "A tall roll of painted canvas photo backdrop, rolled up and standing on end, mottled grey-blue painted "
    "canvas showing on the outer turn, frayed edges at the top, tied with a dirty cloth strap in the middle.", 30000)
add("F14_safelight", "안전등", (25, 15, 25),
    "A classic darkroom safelight lamp: a black metal box housing with a square glowing red glass filter on the "
    "front, a ventilated top, an adjustable wall-mount bracket with a wing nut, and a cloth-covered power cord; "
    "worn black paint.", 20000)
add("F15_in_use_lamp", "'사용 중' 경고등", (30, 12, 12),
    "A small flat, wide and low darkroom warning lamp box (30 cm wide, only 12 cm high and 12 cm deep, a horizontal bar shape, not a cube) for above a door: a black metal housing with a red translucent "
    "glass panel on the front, blank with no lettering, two mounting screws, a short cable.", 10000)
add("F16_covered_mirror", "검은 천으로 덮은 거울", (50, 5, 70),
    "A rectangular wall mirror in a thin chipped wooden frame, completely covered with a black cloth that is "
    "fastened at the edges with strips of silver gaffer tape; the cloth is wrinkled and one corner of the frame "
    "shows.", 20000)
add("F17_bucket", "그을린 양동이", (30, 30, 30),
    "A dented old galvanized tin bucket with a wire handle, blackened by fire on the inside rim and outside, "
    "holding grey ash and charred paper scraps.", 20000)
add("F18_folding_chair", "접이식 철제 의자", (45, 45, 80),
    "A rusty grey metal folding chair with a slatted seat and back, scuffed paint, rubber feet worn away.", 30000)

# ---------- P: clue and puzzle props ----------
add("P01_safe", "금고", (35, 30, 30),
    "A small old black steel safe: square body, a heavy door on the front with a large brass combination dial "
    "with engraved numbers around it and a brass T-handle beside it, two hinges on the left; paint worn off on the "
    "corners and edges showing bare grey steel, scratches, dust.", 40000)
add("P02_cassette", "카세트테이프", (10, 1.2, 6.4),
    "One standard black plastic audio cassette tape seen face-on: two hubs visible through the window with brown "
    "tape, five small screws, a blank faded cream paper label with no writing, scuffed plastic.", 10000)
add("P03_cassette_recorder", "휴대용 카세트 녹음기", (25, 6, 15),
    "A 1990s portable cassette recorder in grey plastic: a speaker grille on the left of the front, a cassette "
    "door window on the right, a row of five chunky piano-key buttons on the top edge, a carrying handle, a small "
    "built-in microphone hole; scratched and slightly yellowed plastic.", 30000)
add("P04_key", "작은 황동 열쇠", (6, 0.5, 2.5),
    "A small old brass key with a round bow and a short notched blade, tarnished, on a tiny ring with a faded "
    "blank paper tag on a string.", 10000)
add("P05_lighter", "라이터", (2.5, 1.2, 8),
    "A cheap disposable plastic lighter in faded red with a metal wind guard and spark wheel, scratched.", 8000)
add("P06_photo_frame", "액자 (선반의 졸업사진용)", (18, 3, 24),
    "A simple thin dark wooden photo frame standing on a fold-out easel back, the glass has a fine crack across "
    "one corner, the picture area shows a plain warm cream blank card.", 15000)
add("P07_dev_tray", "현상 트레이", (30, 40, 6),
    "A shallow rectangular photographic developing tray of white-grey plastic, 30 x 40 cm and only 6 cm deep, "
    "straight low walls with a small pouring lip at one corner, a ribbed flat bottom, half filled with clear liquid, "
    "faint brown chemical stains; a simple open rectangle, not a sink and not a basin.", 15000)
add("P08_chem_bottle", "갈색 약품병", (10, 10, 24),
    "A tall amber-brown glass chemical bottle with a black screw cap, with a plain white paper label on the front "
    "left blank, a few drips dried on the side.", 12000)
add("P09_timer", "현상 타이머", (20, 12, 22),
    "A classic 1960s darkroom timer: a black square metal case on a small stand with a large round white dial "
    "marked 0 to 60 with luminous green hands, a red sweep hand, a knob on top and an on-off switch on the front.", 20000)
add("P10_tongs", "트레이 집게", (3, 2, 20),
    "A pair of darkroom print tongs made of bamboo with rubber tips, held together at the top by a small steel "
    "spring, stained by chemicals.", 8000)
add("P11_graduate", "계량 실린더", (9, 9, 26),
    "A tall transparent see-through clear plastic graduated measuring cylinder (not metal) with a wide base and a pouring lip, faint printed scale "
    "lines, brown chemical stains inside.", 10000)
add("P12_dev_tank", "필름 현상 탱크", (10, 10, 13),
    "A black plastic film developing tank with a light-tight funnel lid and a red twist cap, with a spiral film "
    "reel standing beside it.", 15000)
add("P13_paper_safe", "인화지 보관함", (32, 28, 12),
    "A light-tight photographic paper safe: a black metal box with a drop-down front flap and a small black handle, "
    "scratched paint.", 15000)
add("P14_light_box", "라이트박스", (40, 30, 8),
    "A flat negative viewing light box: a thin rectangular grey metal case only 8 cm high with a large milky white "
    "acrylic top panel glowing evenly across almost the whole top, a small rocker switch on the side, a coiled cable; "
    "a few strips of black film negatives lying on the glowing panel. Flat and level, not a slanted desk.", 15000)
add("P15_easel", "인화 이젤", (40, 35, 5),
    "A darkroom printing easel: a flat white-painted metal base with two adjustable black steel masking blades at "
    "right angles and engraved ruler marks along the edges, worn.", 15000)
add("P16_loupe", "루페", (5, 5, 6),
    "A small photographers' loupe magnifier: a short transparent clear-glass and acrylic tube, see-through, not blue, not a box, about 5 cm tall and 4 cm wide with a black "
    "plastic eyepiece ring on top and an open flat base for standing on a negative; small and cylindrical, not a "
    "cone.", 8000)
add("P17_paper_cutter", "재단기", (40, 35, 10),
    "An old guillotine paper cutter lying flat on a table: a low flat square wooden board only 10 cm high in total marked with a grid and a long steel blade arm with "
    "a black handle, raised at an angle.", 15000)
add("P18_film_camera", "망원 렌즈 필름 카메라", (15, 30, 12),
    "A black 35mm SLR film camera with a long black telephoto lens attached, worn silver edges, a frayed camera "
    "strap; on the top a film rewind crank and on the base a small rewind release button.", 25000)
add("P19_pill_bottle", "처방 약병", (4, 4, 8),
    "An orange translucent prescription pill bottle with a white child-proof cap and a plain white blank label, a "
    "few white pills inside.", 8000)
add("P20_notebook", "노출 기록 노트", (15, 2, 21),
    "A closed worn black hardcover notebook with an elastic band, the corners rounded and frayed, many pages "
    "sticking out with small paper bookmarks.", 10000)
add("P21_candle", "타다 남은 초", (6, 6, 7),
    "A short burnt-down white pillar candle in a puddle of hardened wax on a small saucer, blackened wick.", 8000)
add("P06_photo_frame_broken", "깨진 사진관 액자 (입구 바닥)", (30, 3, 40),
    "A larger old wooden photo-studio display frame lying face down on the floor, the back board split, the glass "
    "smashed with shards spread around the edges, one corner of the frame broken off.", 15000)
add("P22_negative_sleeves", "네거티브 보관 파일", (25, 3, 30),
    "A black ring binder standing upright with translucent negative storage sleeves sticking out of the top, the "
    "spine with a blank paper label.", 15000)
add("P23_safelight_filters", "교체용 안전등 필터", (20, 1, 20),
    "Two square darkroom safelight filter glasses in thin black metal frames, one amber-orange and one dark "
    "green, leaning together, fingerprints and dust on the glass.", 8000)
add("P24_cassette_splicer", "테이프 접합 키트", (12, 6, 3),
    "A small audio tape splicing block of brushed aluminium with a channel groove across it, a single-edge razor "
    "blade, and a little roll of white splicing tape beside it.", 8000)
add("P25_inner_lock_timer", "안쪽 타이머 잠금", (15, 5, 10),
    "A small black metal lock box for the inside of a steel door: a mechanical twist timer dial with a white face "
    "marked in minutes on the front, a sliding steel bolt on one side and four mounting screws; worn paint.", 10000)
add("P26_diy_camera_kit", "수제 핀홀 카메라", (18, 12, 12),
    "A home-made pinhole camera: a small box of black-painted cardboard and wood held with black tape, a tiny "
    "pinhole in a square of thin brass on the front, a wooden shutter flap, a frosted ground-glass screen at the "
    "back; a folded sketch paper tucked under it.", 10000)

# ---------- C: clutter ----------
add("C01_box_closed", "골판지 상자", (40, 30, 30),
    "A plain brown corrugated cardboard box with its flaps closed and taped, dented corners, water stains.", 8000)
add("C02_energy_bar", "에너지바 봉지", (12, 4, 1.5),
    "A torn-open foil energy bar wrapper, silver with a plain dark green band and no text, half the bar still "
    "inside, crumpled.", 6000)
add("C03_water_bottle", "생수병", (7, 7, 24),
    "A half-empty clear plastic water bottle with a blue cap and a plain blue label band without text, slightly "
    "crushed.", 6000)
add("C04_chem_jug", "약품 대형 용기", (20, 12, 30),
    "A white plastic one-gallon chemical jug with a handle and a black cap, stained, a blank label.", 8000)
add("C05_paper_box", "인화지 상자", (30, 25, 5),
    "A flat photographic paper box, orange and black two-part cardboard box, scuffed corners, no text.", 6000)
add("C06_mug", "머그컵", (9, 12, 10),
    "A round cylindrical chipped white ceramic mug (round, not square) with a small blank round emblem on the side (a university club logo, added "
    "later) and coffee stains running down the inside.", 6000)
add("C07_ashtray", "재떨이", (12, 12, 4),
    "A round heavy glass ashtray with cigarette butts and grey ash.", 6000)
add("C08_broken_bottle", "깨진 술병", (8, 8, 28),
    "A green glass liquor bottle standing upright, clearly bottle-shaped with shoulders, its neck snapped off with jagged edges, a few green glass "
    "shards around it and a dried dark stain, a blank paper label.", 10000)
add("C09_apron", "구겨진 사진관 앞치마와 명찰", (55, 10, 70),
    "A crumpled dark navy canvas work apron lying on the floor in loose folds, neck strap and waist ties tangled, "
    "a small blank white plastic name tag pinned to the chest, dusty footprints on it.", 15000)

OBJECTS = O

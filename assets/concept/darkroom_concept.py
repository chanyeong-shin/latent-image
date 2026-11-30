"""Darkroom hideout concept stills: one set bible, many lighting schemes and directing techniques.
MiniMax H3-Image through the local ComfyUI.

usage: python darkroom_concept.py <3d folder> [name-filter ...] [--seed N]
Prompt rules: cinematic-image-prompting skill (intent first; framing, lens, physical light sources, texture,
continuity; positive restatements) and MiniMax's caption style (one natural English paragraph, everything visible
stated, camera-relative positions spelled out).
"""
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
base = sys.argv[1]
args = sys.argv[2:]
seed = int(args[args.index("--seed") + 1]) if "--seed" in args else 31
wanted = [a for a in args if not a.startswith("--") and not a.isdigit()]
sys.path.insert(0, os.path.join(base, "runtime", "tools"))
import comfy_api as c

W, H = 4704, 2016  # 21:9 anamorphic film frame, about 9.5 MP

# Set bible (keep identical in every prompt so the stills agree on layout).
SET = (
    "The set is the back darkroom and workroom of a long-closed neighbourhood photo studio inside a derelict "
    "building, about 4.5 metres wide, 6 metres long and 2.7 metres high, secretly turned into an obsessive young "
    "man's hideout. Walls and ceiling were painted matte black long ago and are now scuffed and peeling to grey "
    "concrete in patches; the floor is old black-and-white checker linoleum stained brown and yellow by chemical "
    "spills, with a round floor drain and scattered prints. "
    "North wall: a heavy light-tight steel door with black rubber seals, rust and scratches, a black blackout "
    "curtain on a rail pushed to one side, a small numeric keypad lock with a dim green display on the wall beside "
    "it, and above the door an unlit red 'in use' darkroom warning lamp. "
    "West wall, the wet side: a long stainless-steel sink counter with three shallow developing trays filled with "
    "liquid, plastic tongs, brown glass chemical bottles and measuring cylinders, a large analogue darkroom timer "
    "with luminous hands, and a red darkroom safelight mounted on the wall above; under the counter, shelves of "
    "photo-paper boxes and plastic jugs and one drawer locked with a small padlock. "
    "North-west corner, the dry side: a wooden bench with a tall black-and-white photographic enlarger on its "
    "column, a print easel, a magnifying loupe, a paper cutter and stacks of contact sheets. "
    "Across the middle of the room, from the west wall to the east wall, two drying lines hang at head height with "
    "wooden clothespins holding curling black-and-white prints and long strips of film negatives. "
    "East wall, the planning wall: a floor-to-ceiling collage of black-and-white surveillance photographs taken "
    "from far away of one ordinary two-storey house, its gate and a middle-aged man whose face is never shown "
    "clearly, a hand-marked street map with a route drawn in red, a handwritten daily timetable, a wall calendar "
    "with a single date circled in red and old newspaper clippings, all linked with taut red string; below it a "
    "small work desk with an old portable cassette recorder, a row of black cassette tapes with handwritten paper "
    "labels, a mug and an ashtray; the single window on this wall is sealed with black cloth and gaffer tape, with "
    "thin lines of light leaking at its edges. "
    "South-east corner, the private corner: a worn green armchair with a crumpled blanket and, beside it, a low "
    "shelf kept like a small shrine with a framed school graduation photograph of a teenage boy in uniform holding "
    "flowers, a faded photograph of a woman half turned away, burnt-down candles in wax puddles, orange "
    "prescription pill bottles and a closed notebook; next to it a dented tin bucket blackened by fire holding ash "
    "and a half-burnt paper record. "
    "South wall, leftovers of the old studio: a rolled painted canvas portrait backdrop leaning in the corner, a "
    "vintage wooden large-format camera on a tripod draped with a black focusing cloth, a dusty studio light with "
    "an umbrella, stacked cardboard boxes, a tall steel flat-file cabinet of wide map drawers wrapped in a heavy "
    "chain with a padlock, and a small old black steel safe with a brass combination dial sitting on a wooden "
    "crate. "
    "In the centre of the room, beneath the drying lines, stands one plain old wooden chair facing the steel door, "
    "with a single bare incandescent bulb hanging above it on a long cord. "
)
FILM = (
    "It reads as a frame from a psychological thriller feature film: shot on a large-format digital cinema camera "
    "with anamorphic lenses, natural lens falloff and gentle vignetting, subtle fine film grain, soft halation "
    "around bright light sources, deep blacks that still hold detail, physically correct shadows and contact "
    "shadows, believable dust, rust, chemical stains, chipped paint, warped paper and frayed fabric. Palette: teal "
    "shadows, darkroom red and amber accents, black walls, old metal and faded yellowed paper. Writing on papers "
    "and labels is too small to read. No captions, logos or watermarks are drawn on the image unless stated."
)
DOYUN = ("a young Korean man in his early twenties with short messy black hair, wearing a plain dark grey hoodie, "
         "black jeans and worn white sneakers")

LIGHT = {
    "L1_safelight_mix": (
        "Lighting: low-key and motivated only by practical sources: the red darkroom safelight bathing the wet "
        "counter and the hanging prints in deep red, the weak warm tungsten bulb above the chair with a soft pool "
        "of light, and thin cold teal light leaking around the taped edges of the sealed window, with slow "
        "floating dust. "
    ),
    "L2_pure_safelight": (
        "Lighting: a true working darkroom: every lamp is off except the red safelight on the west wall, so the "
        "whole room is a near-monochrome study in deep crimson and black, highlights glowing on wet trays, steel "
        "and glossy prints, the far corners falling into blackness. "
    ),
    "L3_bare_bulb_chiaroscuro": (
        "Lighting: the single bare bulb swinging slightly on its long cord is the only light, a harsh warm-white "
        "top light with steep falloff, so the chair sits in a tight circle of light while the walls fall into "
        "near-black chiaroscuro; hard moving shadows of the hanging prints and the cord stretch across the floor. "
    ),
    "L4_teal_leak": (
        "Lighting: all lamps are off; cold dawn light is the only source, leaking as sharp teal-blue blades "
        "through tears in the black cloth over the window and slicing across the planning wall, the hanging prints "
        "and the chair, with heavy floating dust and a faint blue ambient fill; quiet, desaturated and melancholic. "
    ),
    "L5_flashlight": (
        "Lighting: the room is in darkness except for the hard white cone of a handheld flashlight held just below "
        "the camera, sweeping across the room and landing on the chair and the hanging prints, the beam visible in "
        "the dusty air with a bright hotspot and fast falloff; the keypad display by the door glows a dim green. "
    ),
    "L6_enlarger_projection": (
        "Lighting: the room is dark except for the enlarger lamp, which projects a bright sharp white rectangle "
        "downward onto the easel, glowing with the reversed negative image of a family standing in front of a "
        "house; its cold white spill and a faint red safelight glow are the only illumination, carving the room "
        "out of darkness. "
    ),
    "L7_camera_flash": (
        "Lighting: a single instant of a bare camera flash fired from the camera position freezes the whole room "
        "in harsh flat white light with hard black shadows thrown straight behind every object, every surface "
        "texture exposed and slightly overexposed, like a crime-scene photograph, with the red safelight still "
        "faintly visible. "
    ),
}
LIGHT_SHOT = (
    "Cinematic wide establishing still of the empty darkroom hideout, silent and tense, the moment before someone "
    "wakes up. Camera: eye level at 1.5 metres in the south-east corner looking diagonally toward the north-west, "
    "28mm anamorphic lens, deep focus. Composition: the wooden chair in the centre midground under the hanging "
    "bulb and the drying lines of prints, the wet sink counter with its trays and the safelight along the left "
    "wall, the enlarger on the dry bench in the far left corner, the light-tight steel door with its keypad on the "
    "far wall right of centre, the edge of the planning wall with red string at the right edge. Nobody is in the "
    "room. "
)

SHOT = {
    "S01_pov_waking": (
        "First-person point-of-view film still of waking up confused on a wooden chair in a locked darkroom. "
        "Camera: at seated eye height, looking forward and slightly up, 24mm lens; blurred black-and-white prints "
        "and film strips hang from the drying line close above the top of the frame, a drop of fixer about to fall "
        "from one; the viewer's own knees in black jeans and two hands resting on them are soft at the bottom of "
        "frame; the light-tight steel door with its green keypad stands sharp straight ahead in the centre; the "
        "frame edges are softened by a dreamy blur and slight double vision as if eyes are just opening. "
    ),
    "S02_over_shoulder": (
        f"Cinematic over-the-shoulder film still: {DOYUN} sits on the wooden chair in the middle of the darkroom, "
        "seen from behind and slightly to his right, back-facing, his head and right shoulder large and soft in the "
        "left foreground, staring at the locked steel door and its glowing keypad, which stand sharp in the centre "
        "background, framed between the hanging prints of the drying lines. Camera: just behind the chair at "
        "shoulder height, 50mm anamorphic lens, shallow depth of field. "
    ),
    "S03_low_angle": (
        "Cinematic low-angle film still of the empty darkroom, oppressive and claustrophobic. Camera: almost on "
        "the stained linoleum in the south-west corner looking up and across the room toward the north-east, 16mm "
        "wide lens, strong perspective; the wooden chair looms large in the near midground against the black "
        "ceiling, the dangling bulb and the drying lines of prints overhead, the steel door small in the far right "
        "background, the floor drain and scattered prints filling the bottom of the frame. Nobody is in the room. "
    ),
    "S04_cctv": (
        f"Security-camera film still: {DOYUN} slumps unconscious on the wooden chair in the middle of the darkroom. "
        "Camera: a fixed CCTV camera mounted high in the north-east ceiling corner looking steeply down over the "
        "whole room toward the south-west, ultra-wide fisheye lens with curved distortion, low-resolution grainy "
        "night video look, slightly desaturated with crushed blacks, faint horizontal scan lines; in the top left "
        "corner small white monospaced text reads \"2026-xx-xx 03:17:42\" and in the top right corner \"CAM 01\". "
    ),
    "S05_symmetry": (
        "Perfectly symmetrical one-point-perspective film still of the empty darkroom, formal and unsettling. "
        "Camera: centred at standing eye height against the south wall looking straight north, 24mm lens, deep "
        "focus, level; the steel door exactly in the centre of the far wall under its red warning lamp, the wooden "
        "chair exactly on the centre line in the middle of the room, the bulb directly above it, the two drying "
        "lines of prints crossing the frame horizontally, the wet counter on the left and the planning wall on the "
        "right converging toward the door. Nobody is in the room. "
    ),
    "S06_dutch_through_film": (
        "Cinematic tilted film still with a strong Dutch angle of about fifteen degrees, uneasy. Camera: low, "
        "behind a curtain of hanging film negative strips in the foreground, peering between them toward the "
        "south wall, 35mm lens; the dark, glossy negative strips frame the image in soft foreground blur, and in "
        "focus beyond them sit the black safe with its brass dial on the wooden crate and the chained flat-file "
        "cabinet with its padlock. Nobody is in the room. "
    ),
    "S07_macro_developing": (
        "Cinematic macro film still with very shallow depth of field. Camera: just above the developer tray on the "
        "wet counter, 100mm macro lens, looking down at an angle; under the shallow rippling liquid a black-and-white "
        "print is developing, the half-formed image of a smiling teenage boy in a school uniform holding a bouquet "
        "slowly emerging from the white paper, plastic tongs resting on the tray rim; everything beyond the tray "
        "melts into deep red bokeh from the safelight. Nobody is in the room. "
    ),
    "S08_reverse_south": (
        "Cinematic wide still looking back from the locked door into the darkroom, quiet and heavy. Camera: with "
        "its back against the closed steel door on the north wall, eye level at 1.5 metres, looking south down the "
        "full length of the room, 24mm anamorphic lens, deep focus; the door itself is behind the camera and out of "
        "frame. Composition: the back of the wooden chair in the near centre under the bulb and the drying lines, "
        "the old studio leftovers along the far south wall with the draped large-format camera, the rolled "
        "backdrop, the chained flat-file cabinet and the black safe on its crate; the private corner with the "
        "armchair and the candle shrine in the far left corner; the planning wall with red string along the left "
        "wall; the wet counter with trays and the safelight along the right wall. Nobody is in the room. "
    ),
    "S09_planning_wall": (
        "Cinematic medium-wide film still of the planning wall, revelatory and obsessive. Camera: standing three "
        "metres from the east wall at eye level, 35mm lens, slightly off-axis from the left; the whole wall fills the "
        "frame: dozens of black-and-white surveillance photographs of one house, its gate and a distant middle-aged "
        "man seen from behind, the hand-marked street map with a red route, the handwritten timetable, the calendar "
        "with one date circled in red and newspaper clippings, all stitched together by taut red string, with the "
        "cassette desk below and thin light leaking around the sealed window. Nobody is in the room. "
    ),
    "S10_private_shrine": (
        "Cinematic intimate film still of the private corner, tender and sad. Camera: at sitting height beside the "
        "worn green armchair, 50mm lens, shallow depth of field; on the low shelf the framed graduation photograph "
        "of a teenage boy in uniform holding flowers stands in sharp focus, flanked by burnt-down candles with one "
        "small flame still burning, orange pill bottles, the half-turned photograph of a woman and a closed "
        "notebook; the fire-blackened bucket with a half-burnt paper record sits at the lower edge, and the red "
        "planning wall glows out of focus behind. Nobody is in the room. "
    ),
    "S11_silhouette": (
        f"Cinematic backlit silhouette film still: {DOYUN} stands still in the middle of the darkroom facing the "
        "enlarger, a pure black silhouette, front-facing toward the light and back-facing to the camera. Camera: "
        "eye level from the south behind him, 35mm anamorphic lens. Light: the enlarger projects a bright white "
        "rectangle onto the easel and the wall behind it, and the red safelight rims the edges of his hair and "
        "shoulders; the hanging prints between him and the light are translucent and glowing. "
    ),
    "S12_top_down_plan": (
        "Overhead plan-view film still of the entire darkroom seen straight down from the ceiling, like a set "
        "layout reference. Camera: directly above the centre of the room looking straight down, wide lens with "
        "minimal distortion, the whole floor visible edge to edge, north at the top of the image: the steel door "
        "in the middle of the top edge, the wet counter along the left edge, the enlarger bench in the top left "
        "corner, the planning wall with the cassette desk along the right edge, the armchair and shrine in the "
        "bottom right corner, the studio leftovers, chained cabinet and safe along the bottom edge, and the wooden "
        "chair in the exact centre seen from above, with the drying lines crossing the room. Nobody is in the room. "
    ),
    "S13_reflection": (
        f"Cinematic reflection film still: the face of {DOYUN} is seen only as a dark distorted reflection on the "
        "still liquid surface of the developer tray, looking down into it with wide unsettled eyes, overlapping the "
        "faint half-developed image of a teenage boy's portrait under the liquid; the red safelight forms a glowing "
        "streak across the surface. Camera: low over the tray edge, 85mm lens, shallow depth of field. "
    ),
}

# Second pass. The full set bible made close shots fall back to a wide view of the whole room, and the lighting
# variants read too alike. Close shots now describe only what is in frame; lighting leads its prompt.
FOCUSED = {
    "S03_low_angle_v2": (
        "Extreme low-angle film still taken from floor level, oppressive and claustrophobic, inside a black-walled "
        "darkroom hideout. Camera: lying on the stained black-and-white checker linoleum, lens 20 centimetres above "
        "the floor, tilted steeply upward, 14mm ultra-wide lens with strong perspective. In frame: the four legs and "
        "seat of an old wooden chair tower over the camera in the near foreground, seen from underneath; above it a "
        "single bare bulb dangles on a long cord from a black ceiling, and drying lines with curling black-and-white "
        "prints and film strips cross the ceiling diagonally; a round floor drain and scattered prints are sharp at "
        "the bottom edge. Light: the bulb glows warm above, and red safelight colours one side of the chair legs. "
    ),
    "S07_macro_developing_v2": (
        "Extreme close-up macro film still filling the whole frame with one developer tray in a darkroom, very "
        "shallow depth of field. Camera: 100mm macro lens 30 centimetres above a white plastic developing tray, looking "
        "down at a 45 degree angle. In frame: under a thin layer of rippling developer liquid a black-and-white "
        "photographic print is half developed, the faint emerging image of a smiling teenage boy in a dark school "
        "uniform holding a bouquet of flowers, grey and ghostly as if still appearing; plastic print tongs rest on the "
        "tray rim; droplets on the tray edge. Light: only a red darkroom safelight from above-left, turning the "
        "liquid and paper deep red and amber, with everything beyond the tray dissolving into black and red bokeh. "
        "Only this one tray is in frame. "
    ),
    "S08_reverse_south_v2": (
        "Cinematic wide film still of the back half of a black-walled darkroom hideout, quiet and heavy. Camera: "
        "eye level, looking south toward the far back wall, 24mm anamorphic lens, deep focus. In frame: in the near "
        "centre the back of an old wooden chair under a dangling bare bulb, two drying lines with black-and-white "
        "prints crossing above; on the far back wall the leftovers of an old photo studio: a vintage wooden "
        "large-format camera on a tripod draped with a black cloth, a rolled painted canvas backdrop leaning in the "
        "corner, a studio umbrella light, stacked cardboard boxes, a tall steel flat-file cabinet with wide drawers "
        "wrapped in a heavy chain and padlock, and a small black steel safe with a brass dial on a wooden crate; in "
        "the far left corner a worn green armchair and a low shelf with candles and a framed photograph; along the "
        "left wall a collage of surveillance photographs with red string; along the right wall a stainless-steel "
        "sink counter with developing trays and a red safelight. There is no door anywhere in this view. Light: "
        "red safelight on the right, the warm bulb in the centre, thin teal light leaking from the left. "
    ),
    "S09_planning_wall_v2": (
        "Cinematic medium film still that fills the whole frame with one obsessive planning wall, flat-on, "
        "revelatory. Camera: facing the wall squarely at eye level from three metres, 35mm lens, the wall edge to "
        "edge in frame. In frame: a black wall covered from floor to ceiling with dozens of pinned black-and-white "
        "surveillance photographs taken from far away of one ordinary two-storey house, its front gate and a "
        "middle-aged man seen only from behind, a large hand-marked street map with a route drawn in red marker, a "
        "handwritten daily timetable, a wall calendar with one date circled in red, yellowed newspaper clippings, "
        "all connected by taut red string between pushpins; at the bottom edge the top of a small desk with an old "
        "portable cassette recorder and a row of black cassette tapes with paper labels. Light: a hard red "
        "safelight glow from the left and a thin teal light leak from the right, deep shadows between the papers. "
    ),
    "S10_private_shrine_v2": (
        "Intimate close film still of a small private shrine on a low shelf, tender and sad. Camera: at sitting "
        "height 80 centimetres from the shelf, 50mm lens, shallow depth of field. In frame: a framed school graduation "
        "photograph of a teenage boy in a dark uniform holding flowers stands in sharp focus in the centre, beside a "
        "faded photograph of a woman half turned away, several burnt-down white candles in puddles of wax with one "
        "small flame still burning, orange prescription pill bottles and a closed worn notebook; the corner of a "
        "worn green armchair with a crumpled blanket at the left edge; at the lower right a dented tin bucket "
        "blackened by fire holding ash and a half-burnt paper with charred edges. Light: the warm candle flame is "
        "the key light on the photograph, with dark red bokeh in the black background. "
    ),
    "S13_reflection_v2": (
        f"Close film still of a reflection: the face of {DOYUN} looking down appears only as a dark, slightly "
        "distorted reflection on the still liquid surface of a darkroom developing tray, filling most of the frame, "
        "his eyes wide and unsettled; through the liquid, under his reflection, the faint half-developed image of a "
        "teenage boy's portrait on a submerged print overlaps his face. Camera: low over the tray edge, 85mm lens, "
        "shallow depth of field, the tray rim along the bottom edge. Light: a red safelight forms a glowing streak "
        "across the liquid surface; everything else is black. "
    ),
    "S02_over_shoulder_v2": (
        f"Cinematic over-the-shoulder film still with exactly one person: {DOYUN} sits on an old wooden chair in the "
        "middle of a black-walled darkroom hideout, seen from directly behind and slightly to his right, so only the "
        "back of his head and his right shoulder fill the left third of the frame, large and out of focus. He stares "
        "at a heavy light-tight grey steel door with rust and black rubber seals and a small green-lit numeric keypad "
        "beside it, sharp in the centre background, framed between curling black-and-white prints hanging from a "
        "drying line. The chair and the floor in front of him are empty. Camera: just behind his shoulder, 50mm "
        "anamorphic lens, shallow depth of field. Light: a weak warm bulb above, red safelight on the left wall. "
    ),
}
FOCUSED_LIGHT = {
    "L2_pure_safelight_v2": (
        "The lighting is the subject: a working darkroom lit by a single red safelight and nothing else, the entire "
        "frame rendered in deep crimson and black only, with no white, blue or warm light anywhere; red highlights "
        "glint on wet trays, steel and glossy hanging prints, and the far corners vanish into black. "
    ),
    "L5_flashlight_v2": (
        "The lighting is the subject: the room is pitch black, and the only light is the hard white cone of a "
        "handheld flashlight beam entering from below the camera, a clearly visible beam in thick floating dust, "
        "landing as a bright oval hotspot on the wooden chair and the hanging prints, with everything outside the "
        "beam in near-total darkness except a tiny green glow of the keypad by the door. "
    ),
    "L7_camera_flash_v2": (
        "The lighting is the subject: the instant of a harsh on-camera flash, like a forensic crime-scene photograph: "
        "flat, overexposed white light hitting every surface from the camera position, bleached colours, hard black "
        "shadows thrown directly behind each object onto the walls and floor, flash falloff making the back of the "
        "room much darker than the front. "
    ),
}

jobs = {f"lighting_{k}": LIGHT_SHOT + v for k, v in LIGHT.items()}
jobs.update({f"shot_{k}": v + LIGHT["L1_safelight_mix"] for k, v in SHOT.items()})
jobs.update({f"lighting_{k}": v + LIGHT_SHOT for k, v in FOCUSED_LIGHT.items()})
FOCUSED_NAMES = {f"shot_{k}" for k in FOCUSED}
jobs.update({f"shot_{k}": v for k, v in FOCUSED.items()})
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "darkroom")
os.makedirs(out, exist_ok=True)
log = []
for name, lead in jobs.items():
    if wanted and not any(w in name for w in wanted):
        continue
    prompt = lead + FILM if name in FOCUSED_NAMES else lead + SET + FILM
    saved, sec = c.run(c.h3_graph(prompt, seed=seed, width=W, height=H, prefix=f"darkroom/{name}"), out, f"{name}_s{seed}")
    log.append({"name": name, "seed": seed, "size": [W, H], "sec": sec, "file": os.path.basename(saved[0]), "prompt": prompt})
    print(json.dumps({k: log[-1][k] for k in ("name", "seed", "sec", "file")}, ensure_ascii=False), flush=True)
c.free()
path = os.path.join(out, "prompts.json")
prev = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else []
json.dump(prev + log, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

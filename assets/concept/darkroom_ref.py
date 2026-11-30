"""Room reference photo (2026-11-22): the one accurate picture of the room, even light, every object of
docs/기획/기획_마스터.md 2장/5장 in its zone. It is the base for the lighting concepts and for regenerating every object.
Structure: assets/props/assemble_room.py --massing --only ref --engine WORKBENCH -> edges -> assets/concept/darkroom_ref/structure/.
Planning wall = a photographer's wall (his own prints pinned by date), no red string.

usage: python darkroom_ref.py <3d folder> [name-filter ...] [--seed N]
"""
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
base = sys.argv[1]
args = sys.argv[2:]
seed = int(args[args.index("--seed") + 1]) if "--seed" in args else 301
wanted = [a for a in args if not a.startswith("--") and a != str(seed)]
sys.path.insert(0, os.path.join(base, "runtime", "tools"))
import comfy_api as c

here = os.path.dirname(os.path.abspath(__file__))
STRUCT = os.path.join(here, "darkroom_ref", "structure")
EDIT = (
    "Image 1 is a black-and-white line drawing of a room layout: wall corners, a door, a curtain, drying lines, a "
    "bulb, and outlined boxes for every piece of furniture and prop at its true size and place. Paint a realistic, "
    "evenly lit reference photograph of the finished room exactly on these lines: same camera and perspective, same "
    "room size, every outlined box becomes the real object named for its place. No extra doors or windows. "
    "Neutral soft daylight-balanced work light everywhere so every object and material is clearly readable; "
    "realistic materials, true colours, high detail. "
)
ROOM = (
    "The room: the back darkroom-workroom of the mother's closed neighbourhood photo studio on the ground floor of "
    "an old Korean shop-house (closed since 2021; the father lives upstairs; the 21-year-old son now sleeps and "
    "works here). Lived in, not a ruin. 4.5 by 6 m, 2.7 m ceiling. Faded pale grey painted walls, the north-west "
    "enlarger corner painted matte black; pale ceiling with one brown water-leak stain; black-and-white checker "
    "linoleum with a floor drain. "
    "North wall: a heavy grey light-tight steel door without glass, a numeric keypad, a small black inner timer-lock "
    "box on the door, a small red 'in use' lamp box above, a black blackout curtain on a rail beside it; on the floor "
    "inside the door a large wooden studio display frame lying face down in broken glass, a crumpled navy studio "
    "apron with a name tag, a torn shop wall calendar of May 2021 and a broken green liquor bottle. "
    "West wall (wet side): a long shallow stainless-steel darkroom sink counter with four separate plastic developing "
    "trays, three bamboo tongs, a measuring graduate, a black film developing tank, a darkroom timer with a round "
    "white dial, a row of brown glass chemical bottles with hand-written labels, a white chemical jug and water "
    "bottles on the shelf under it, a black safelight lamp on the wall above. "
    "North-west corner (dry side): a wooden workbench with a column photographic enlarger (chrome column, black lamp "
    "head, bellows), a printing easel, a light box with a loupe, a guillotine paper cutter, a black paper safe, a "
    "notebook, negative sleeves, a tape splicing block and orange photo-paper boxes. "
    "East wall: a photographer's planning wall: the son's own black-and-white prints pinned up in rows by date, "
    "many cut down with scissors, all of one middle-aged office worker in a grey suit seen from a distance, with "
    "contact sheets, a hand-written commute timetable, a street map with pen marks and a plan sheet for today; no "
    "string. Below it a small dark wooden desk with drawers holding a grey cassette recorder, five cassette tapes, a "
    "black telephoto film camera, a small home-made black pinhole camera box, a white mug with a small club logo, a "
    "glass ashtray and an energy bar; a grey folding metal chair; a small high window sealed with black cloth and tape. "
    "South-east corner (private corner): a worn green fabric armchair with a grey blanket, a folding camp cot with an "
    "olive canvas bed and a sleeping bag, a low off-white wooden shelf kept like a small shrine (a framed middle-school "
    "graduation photo, a photo of the mother, an orange pill bottle, a burnt-down candle), a wall mirror covered with "
    "black cloth and silver tape, a fire-blackened tin bucket with a red lighter. "
    "South and south-west (the mother's studio): a wooden large-format camera with black bellows on a wooden tripod, "
    "a studio light with a white umbrella on a black stand, a tall rolled painted-cloud backdrop, a grey steel "
    "flat-file cabinet wrapped in a chain with a brass padlock, a wooden crate with two pasted paper notices carrying a "
    "small old black dial safe, cardboard boxes. "
    "Centre: one old plain wooden chair with a single backrest under a bare bulb on a cord. Two drying lines high "
    "across the room with black-and-white prints and film strips on wooden clothespins. "
)
END = " Nobody in the frame. No text, captions or watermarks; writing in the scene is small and illegible."
VIEWS = {"ref1_overview": ("The view is a cutaway from above the south side: no ceiling and no south wall, a plain "
                           "dark background around the room. ", (2048, 1152)),
         "ref2_eye_se": ("The view is from the south-east corner at standing eye height. ", (2048, 1152))}

out = os.path.join(here, "darkroom_ref")
os.makedirs(out, exist_ok=True)
log = []
for name, (view, (w, h)) in VIEWS.items():
    if wanted and not any(x in name for x in wanted):
        continue
    ref = c.upload(os.path.join(STRUCT, f"view_{name}_lit.png"))
    prompt = EDIT + view + ROOM + END
    saved, sec = c.run(c.h3_graph(prompt, seed=seed, width=w, height=h, ref_images=[ref], prefix=f"darkroom_ref/{name}"),
                       out, f"{name}_s{seed}")
    log.append({"name": name, "seed": seed, "sec": sec, "file": os.path.basename(saved[0]), "prompt": prompt})
    print(json.dumps({k: log[-1][k] for k in ("name", "sec")}, ensure_ascii=False), flush=True)
c.free()
path = os.path.join(out, "prompts.json")
prev = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else []
json.dump(prev + log, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

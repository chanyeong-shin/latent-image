"""In-game concept per act, following docs/기획/기획_마스터.md (2026-11-21).
- Structure: assets/props/assemble_room.py --massing renders the real 4.5 x 6 x 2.7 m room with every object as a plain box of
  its real size and place (master 2장 zones), from one game camera per act (eye height 1.6 m, about 65 degrees, 16:9).
  Copies are in assets/concept/darkroom_acts/structure/. Plain boxes, so no defect of the current 3D models leaks in;
  every object is redesigned from the master's descriptions.
- Light per act: master 6장 table (hex colours). Story beat per act: master 3장.
- ROOM is the full object reference (master 5장); prompts use CONTEXT plus what each camera sees (VISIBLE),
  because the full list made every frame an overview and the layout boxes were ignored.

usage: python darkroom_acts.py <3d folder> [name-filter ...] [--seed N]
Output: assets/concept/darkroom_acts/
"""
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
base = sys.argv[1]
args = sys.argv[2:]
seed = int(args[args.index("--seed") + 1]) if "--seed" in args else 81
wanted = [a for a in args if not a.startswith("--") and a != str(seed)]
sys.path.insert(0, os.path.join(base, "runtime", "tools"))
import comfy_api as c

W, H = 2048, 1152
here = os.path.dirname(os.path.abspath(__file__))
STRUCT = os.path.join(here, "darkroom_acts", "structure")

EDIT = (
    "Image 1 is a plain grey layout model of a room: walls, ceiling, a steel door, a curtain, drying lines, a bulb, "
    "and every piece of furniture and every prop as a simple box of its true size and place. Repaint it as the "
    "finished in-game frame of a high-quality first-person narrative mystery game rendered in real time "
    "(realistic physically based materials, real-time lights and shadows, subtle film grain, no UI). Trace Image 1: "
    "the camera, perspective, room size, wall corners, door, curtain and every box stay exactly where they are; each "
    "box becomes the object named for that place below, at the size of its box. Do not add doors, windows or "
    "furniture that has no box. "
)
# Master 1장 2), 2장, 5장. One text for every act.
ROOM = (
    "The room (fixed in every frame): the back darkroom-workroom of a small neighbourhood photo studio that the "
    "late mother ran alone, on the ground floor of an old Korean shop-house in an old downtown street; the studio "
    "has been shut since 2021, the father still lives on the floor above, and the 21-year-old son now keeps a camp "
    "bed down here and uses it as his own room. It is a used, personal room, not a ruin: faded pale grey walls, matte "
    "black only around the enlarger, one brown water-leak stain on the ceiling, a black-and-white checker linoleum "
    "floor with a drain and faint chemical stains. North wall: a heavy light-tight steel door without any glass, a "
    "numeric keypad beside it, a small inner timer lock box bolted on the door, a small red 'in use' lamp box above "
    "it, a black blackout curtain on a rail beside it. East wall: the planning wall (pinned black-and-white "
    "surveillance photos of one and the same middle-aged office worker in a grey suit, shot from a distance in the "
    "street and cut with scissors, his commute timetable, a street map with red string, a plan sheet dated today) "
    "above a small dark wooden desk with drawers (cassette recorder, cassette tapes, telephoto film camera, home-made "
    "pinhole camera box, a university club mug, an ashtray, an energy bar) and a folding metal chair; "
    " a small high window sealed with black cloth and tape. West wall (wet side): a long "
    "shallow stainless-steel darkroom sink counter with four separate developing trays on it, three tongs, a "
    "measuring graduate, a film developing tank, a darkroom timer with luminous hands, a row of brown chemical "
    "bottles with hand-written labels, a chemical jug and water bottles below, a safelight lamp on the wall above "
    "with spare filters. North-west corner (dry side): a wooden bench with a column photographic enlarger, an "
    "enlarging easel under it, a light box with a loupe, a paper cutter, a paper safe, an exposure notebook, "
    "negative sleeves and a tape splicing kit. South-east corner (private corner): a worn armchair with a blanket, "
    "a folding camp cot with a sleeping bag, a low shelf kept like a small shrine "
    "(middle-school graduation photo in a frame, a photo of the mother, a pill bottle, a burnt-down candle), a "
    "mirror covered with black cloth, a fire-blackened tin bucket with a lighter. South and south-west (the "
    "mother's old studio): a wooden large-format camera with bellows on a wooden tripod, a studio light with a "
    "white umbrella, a tall rolled painted-cloud backdrop, a grey steel flat-file cabinet wrapped in a chain with "
    "a padlock, a wooden crate with two pasted paper notices carrying a small old black dial safe, cardboard boxes. "
    "Centre: an old plain wooden chair under a bare bulb on a cord. Two drying lines cross the room with a few "
    "black-and-white prints of varied subjects and film strips. On the floor just inside the door (act 1 hook): a "
    "large wooden studio display frame lying face down with broken glass around it, a crumpled navy studio apron "
    "with a name tag, a torn shop calendar stopped at May 2021, a broken green liquor bottle. "
)
# Listing the whole room made every frame an overview of the whole room and the boxes were ignored. Name only
# what this camera sees, left to right, matching the boxes; ROOM stays as background facts in a short form.
CONTEXT = (
    "Background facts: the back darkroom-workroom of the late mother's closed neighbourhood photo studio on the "
    "ground floor of an old Korean shop-house, the father lives upstairs, the son sleeps and works here; lived in, "
    "not a ruin. A real darkroom: the walls are old faded pale grey paint, only the dry-side corner around the "
    "enlarger is painted matte black against reflections; pale ceiling with one brown leak stain; black-and-white "
    "checker linoleum. A roomy 4.5 by 6 metre room with clear floor between the furniture, not cramped. "
)
VISIBLE = {
    "act_room_overview": "Visible, as laid out in Image 1 (north = far wall, west = left wall, east = right wall): far "
        "wall, the black blackout curtain and the heavy grey steel door (no glass) right of centre with keypad, inner "
        "timer lock and red 'in use' lamp, and just inside it on the floor the face-down broken studio frame, navy "
        "apron, torn calendar and broken green bottle; far-left corner, the wooden dry bench with the column enlarger, "
        "light box and paper safe; left wall, the long shallow stainless sink counter with four trays, bottles and "
        "timer, the safelight above, a chemical jug below; right wall, the planning wall of cropped surveillance "
        "photos and a street map with red string above the small wooden desk (recorder, cassettes, camera) and a "
        "folding chair, the small high window sealed with black cloth; near-right corner, the worn armchair, the camp "
        "cot with a sleeping bag, the low shrine shelf with framed photos and a candle, the covered mirror, the burnt "
        "bucket; near-left corner, the mother's studio: the rolled cloud backdrop, the umbrella studio light, the "
        "wooden large-format camera on a tripod, the chained grey flat-file cabinet and the wooden crate carrying the "
        "small black safe, cardboard boxes; centre, the old wooden chair alone under the bare bulb; two drying lines "
        "with prints and film strips across the room.",
    "act0_opening_door": "Visible, left to right: the long sink counter along the left wall and the dry bench with the enlarger in the "
        "far left corner; the old wooden chair in the middle ground, centre; behind it the blackout curtain and the "
        "heavy grey steel door (no glass) with keypad, inner timer lock and red 'in use' lamp, and on the floor "
        "before it the face-down broken studio frame, navy apron, torn calendar and broken green bottle; on the right "
        "the planning wall above the desk and the small window sealed with black cloth. Drying lines across the top.",
    "act1_planning_wall": "Visible, left to right: the long sink counter along the left wall with the safelight above and the dry bench "
        "beyond it; the old wooden chair in the centre; the blackout curtain and the grey steel door (no glass) with "
        "keypad on the far wall, the broken frame, apron, calendar and bottle on the floor before it; on the right "
        "the planning wall (cropped surveillance photos of one man in a grey suit, a timetable, a street map with red "
        "string, a plan sheet) above the small wooden desk with a cassette recorder, cassette tapes and a camera and "
        "a folding metal chair; the worn armchair at the near right. Drying lines across the top.",
    "act2_wet_side": "Visible, left to right: the tall studio gear at the near left edge; the long shallow stainless sink counter "
        "with four separate trays on top, a print surfacing in the second, tongs, a graduate, a timer and brown "
        "bottles, the safelight on the wall above; the dry bench with a slim chrome column enlarger in the far "
        "corner; the old wooden chair in the centre; the blackout curtain and the steel door far right; the planning "
        "wall at the right edge. Drying lines across the top.",
    "act3_enlarger": "Visible, left to right: the long sink counter with trays and bottles on the left; the dry bench in the far-left "
        "corner with a slim chrome column enlarger, its easel and a light box; the old wooden chair in the near "
        "centre; the blackout curtain and the steel door on the right. Drying lines across the top.",
    "act3_bulb_room": "Visible, left to right: the tall rolled backdrop at the near left; the long sink counter with four trays and "
        "bottles along the left wall, the safelight above; the dry bench with the enlarger in the far-left corner; "
        "the old wooden chair alone in the centre under the bare bulb; the blackout curtain and the grey steel door "
        "with keypad and 'in use' lamp; boxes and the desk on the right under the planning wall. Drying lines across.",
    "act4_safe": "Visible, left to right: the planning wall and the small sealed window on the left wall, the desk and the "
        "armchair below it; the camp cot in the far-left corner; at the far wall the mother's studio: the large-"
        "format camera on its tripod, the tall rolled cloud backdrop and the umbrella studio light, the chained grey "
        "flat-file cabinet and the wooden crate carrying the small black safe; the old wooden chair in the centre; "
        "the long sink counter along the right wall. Drying lines across the top.",
}
# Second pass on the faults found against the master (2026-11-22): spell out what must not appear.
FIX = {
    "act_room_overview": " IMPORTANT: keep the cutaway: no ceiling, no near (south) wall, a plain dark background "
        "around the room; one door only, on the far wall; nothing stays a white placeholder box.",
    "act0_opening_door": " IMPORTANT: the frame is pitch black; at least 85 percent of it is near-black. The ceiling "
        "bulb and the safelight are OFF. Only three tiny glows exist: green timer hands at the left, green keypad "
        "digits, the small red 'in use' box; they light only the edges right next to them.",
    "act2_wet_side": " IMPORTANT: no door anywhere in this frame (the steel door is out of frame to the right). The "
        "enlarger is a slim chrome column rising from a black baseboard with a lamp head and bellows on top, not a "
        "cabinet or box.",
    "act3_enlarger": " IMPORTANT: the enlarger lamp head is ON and throws a visible cone of white light straight "
        "down onto the easel, a sharp white rectangle with a projected black-and-white image; the light box is off; "
        "the enlarger is a slim chrome column with a lamp head, not a cabinet.",
    "act3_bulb_room": " IMPORTANT: everything is a finished object, nothing stays a white or grey placeholder box: "
        "the counter on the left is stainless steel with four trays and bottles, the box at the right edge is the "
        "dark wooden desk with things on it.",
    "act4_safe": " IMPORTANT: the far (south) wall behind the studio gear is a solid matte black wall with no door, "
        "no doorway and no curtain; the only door of the room is behind the camera.",
}
END = " No person, no hands, no text, captions or watermarks."

# act: (structure camera, what the frame shows, light from master 6장, beat from master 3장)
ACTS = {
    "act_room_overview": (
        "The whole room at once: a cutaway seen from above the south side, the ceiling and the south wall removed, "
        "like a game level overview, every zone readable.",
        "Light: neutral overview light: the bare bulb above the centre chair on, the red safelight on the west wall "
        "glowing, soft even fill so every object is readable."),
    "act0_opening_door": (
        "Opening: the son has just come down, shut the steel door and set the timer lock himself; seen from the "
        "middle of the room toward the door.",
        "Light: almost total darkness. Every lamp is off. Only point lights: the luminous green hands of the darkroom "
        "timer on the sink, the small green keypad LEDs, and the red 'in use' lamp above the door just switched on. "
        "Shapes are barely readable at the edges of these glows; the rest is black."),
    "act1_planning_wall": (
        "Act 1, framing (year 2026): the planning wall with today's murder plan and the father's commute timetable "
        "and the cropped surveillance photos, the desk below it, and the broken studio frame, apron, torn calendar "
        "and broken bottle by the door.",
        "Light: only the red safelight on the west wall is on (#D92B2B): the whole frame red and black, strong "
        "falloff, the bare bulb is off."),
    "act2_wet_side": (
        "Act 2, development (2025): at the sink, a print is surfacing in the second tray, liquid in all four trays, "
        "tongs laid by colour, the graduate and bottles out.",
        "Light: the safelight now has its amber filter (#E88A24): warm amber light on the wet trays and steel, "
        "water reflections, the rest of the room in deep brown shadow, the bulb off."),
    "act3_enlarger": (
        "Act 3, projection (2024-2021): the enlarger on the dry bench is switched on and projects a sharp white "
        "rectangle of a black-and-white image down onto its easel; a light box glows beside it with negatives on it.",
        "Light: a very dim dark-green safelight (#1E5B3A) as the room ambience and the cold white (#FFFFFF) beam of "
        "the enlarger as the only bright light, white spill across the bench; the bulb off."),
    "act3_bulb_room": (
        "End of act 3: the son has just pulled the cord of the bare bulb, and the whole room is lit plainly for the "
        "first time, every zone readable from the south-east corner.",
        "Light: the bare bulb above the centre chair (#FFF4E0) is the only light, plain warm white, everything "
        "visible, soft falloff toward the corners, the safelight off."),
    "act4_safe": (
        "Act 4, the original (2021.05.07): looking from the door across the room to the mother's old studio and "
        "the small black safe on its crate, the end point of the game.",
        "Light: the bare bulb warm (#FFF4E0) behind the camera and a cold teal dawn tone (#6BA8B8) in the shadows, "
        "warm against teal on the safe, the studio gear and the camp bed."),
}

out = os.path.join(here, "darkroom_acts")
os.makedirs(out, exist_ok=True)
log = []
for name, (view, light) in ACTS.items():
    if wanted and not any(w in name for w in wanted):
        continue
    ref = c.upload(os.path.join(STRUCT, f"view_{name}_lit.png"))
    prompt = EDIT + "This frame: " + view + " " + VISIBLE[name] + " " + light + FIX.get(name, "") + " " + CONTEXT + END
    saved, sec = c.run(c.h3_graph(prompt, seed=seed, width=W, height=H, ref_images=[ref],
                                  prefix=f"darkroom_acts/{name}"), out, f"{name}_s{seed}")
    log.append({"name": name, "seed": seed, "size": [W, H], "ref": f"structure/view_{name}_lit.png", "sec": sec,
                "file": os.path.basename(saved[0]), "prompt": prompt})
    print(json.dumps({k: log[-1][k] for k in ("name", "sec", "file")}, ensure_ascii=False), flush=True)
c.free()
path = os.path.join(out, "prompts.json")
prev = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else []
json.dump(prev + log, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

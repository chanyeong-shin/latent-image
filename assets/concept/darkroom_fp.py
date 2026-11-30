"""First-person gameplay-view concepts (2026-11-21), on the layout of darkroom_v5 H_isometric_layout
(docs/기획/기획_마스터.md zones), with H's faults fixed: the bulb hangs over the centre chair, the two drying lines cross
the room, the chair stands in the middle facing the door, the large-format camera is a camera on a tripod.

Views are what the player actually sees: 16:9, eye height, about a 65 degree horizontal field of view (28mm
full-frame), no fisheye. One shot per play spot; the light is the story beat that spot is mostly played in.

usage: python darkroom_fp.py <3d folder> [name-filter ...] [--seed N]
Output: assets/concept/darkroom_fp/
"""
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
base = sys.argv[1]
args = sys.argv[2:]
seed = int(args[args.index("--seed") + 1]) if "--seed" in args else 61
wanted = [a for a in args if not a.startswith("--") and a != str(seed)]
sys.path.insert(0, os.path.join(base, "runtime", "tools"))
import comfy_api as c

W, H = 2560, 1440
CINE = [("h3_cinematic_v2.safetensors", 0.5)]

CORE = (
    "Inside the back darkroom-workroom of a small Korean neighbourhood photo studio on the ground floor of an old "
    "two-storey shop-house; the late mother ran the studio, it has been shut for five years, the father lives "
    "upstairs and the university-student son now sleeps and works down here. Old, dusty, a brown leak stain on "
    "the low ceiling, matte black painted walls, black-and-white checker linoleum floor, but lived in and tidy "
    "enough, not a ruin: no mould, no rubble. A small room, about 4.5 by 6 metres, 2.7 metre ceiling. "
)
VIEW = (
    "First-person point of view of a video game player standing in the room, natural human eye height, 28mm "
    "full-frame lens, about 65 degrees horizontal field of view, straight verticals, no fisheye, no wide-angle "
    "distortion, 16:9 frame, realistic scale: furniture looks its true size in a small room. Photoreal, shot on "
    "35mm film, fine grain, motivated practical light only. "
)
# Close views of one zone kept turning into a separate little room: say it is a corner of the one room.
ONE_ROOM = (" This is one part of a single open room, not a separate room or alcove: the rest of the room continues "
            "past the frame edges, there is only one door in the whole room (the steel door on the north wall) and "
            "the only window is small, high and completely sealed with black cloth so no outside view is visible. ")
END = " No person, no hands, no body in the frame. No text, captions, UI or watermarks."

SHOTS = {
    "FP1_start_chair_to_door": (
        "The player stands in the centre of the room and looks north at the far wall, the floor in front of the "
        "door empty of furniture, eye height 1.6 m, about 3 metres from the door. Straight ahead: a heavy grey light-tight steel "
        "door with a numeric keypad with a small green display and a small black timer-lock box with a white dial "
        "bolted on the inside of the door, a small red 'in use' lamp box glowing above the door, a black blackout "
        "curtain on a rail to its right. On the floor just inside the door: a wooden studio picture frame lying "
        "face down with its brown back board showing and shards of broken glass scattered outward around it, "
        "clearly a smashed picture frame; a crumpled navy studio apron with a white name tag; a torn wall "
        "calendar page for May 2021; a broken green glass bottle. At the left edge, the corner of a wooden bench "
        "with a photographic enlarger; at the right edge, the end of a small desk under a wall of pinned photos. "
        "Two drying lines with clothespins and a few prints cross above, the bare bulb's cord hangs in the top "
        "of the frame. Lighting: act 1, only the red safelight from the left wall, deep red and black, but the "
        "door, keypad and the items on the floor stay readable. "),
    "FP2_door_back_into_room": (
        "The player stands with their back to the steel door and looks south down the length of the room, eye "
        "height 1.6 m. In the middle ground, an old wooden chair stands alone in the centre of the checker floor "
        "under a bare bulb on a long cord, the chair facing the door. Two drying lines cross the room above with "
        "black-and-white prints and film strips on clothespins. On the right (west) wall a long shallow stainless "
        "sink counter with four developing trays and a row of brown bottles. On the left (east), a worn armchair "
        "and a folding camp cot with a sleeping bag at the far left corner. At the far wall: the mother's old "
        "studio, a wooden large-format camera on a wooden tripod, a white umbrella studio light, a painted-cloud "
        "backdrop rolled at the side, a grey flat-file cabinet wrapped in a chain, and a wooden crate with pasted "
        "paper notices carrying a small black dial safe. Lighting: act 3, the bare bulb is on, warm white, the "
        "chair in a pool of light, the far corners falling off to shadow. "),
    "FP3_planning_wall_desk": (
        "The player stands about 2 metres from the long east wall of the room and looks at it, eye height 1.6 m. A "
        "small wooden desk stands against the middle of this long flat wall; to the left of the frame the wall "
        "continues toward the steel door corner with the blackout curtain, to the right it continues toward the "
        "armchair of the private corner. On the black wall a planning wall: about twenty "
        "black-and-white surveillance photographs of ONE and the same middle-aged office worker in a grey suit "
        "(the same man in every photo: walking to a bus stop, at a crosswalk, at a house gate), several cut with "
        "scissors so part of the frame is missing; a hand-written commute timetable; a street map with red "
        "string; one plan sheet. On the desk: a grey portable cassette recorder, five black cassette tapes in a "
        "neat row, a black film camera with a long telephoto lens, a small home-made black pinhole camera box, a "
        "white mug with a small club logo, a glass ashtray, a torn energy-bar wrapper; a folding metal chair "
        "pulled out with a black hoodie and a backpack on it. Lighting: act 1, a red safelight glow from "
        "behind-left mixed with dim spill, the photos readable. "),
    "FP4_wet_side_sink": (
        "The player stands at a long shallow stainless-steel darkroom sink counter on the west wall and looks "
        "along it toward the north, eye height 1.6 m, slightly downward; beyond the far end of the sink the "
        "wooden enlarger bench with a column enlarger stands in the north-west corner, and a drying line with "
        "prints crosses the top right of the frame. Four shallow developing trays in a row with liquid, a "
        "black-and-white print floating in the second tray with an image half appeared; three bamboo print "
        "tongs with coloured tips laid beside the trays; a clear measuring graduate; a black film developing tank; "
        "a darkroom timer with luminous green hands; a row of brown chemical bottles with hand-written labels "
        "along the back; on the wall above, a safelight lamp and two spare filter glasses (amber and green) "
        "hanging on hooks, and a taped process chart. Lighting: act 2, the safelight has an amber filter, warm "
        "amber on the wet steel and liquid, deep brown shadows around. "),
    "FP5_private_corner": (
        "The player stands near the centre of the room and looks toward the south-east corner, eye height 1.6 m; "
        "the corner is closed by two black walls meeting, with the end of the east planning wall visible at the "
        "left edge and the edge of the old studio gear at the right edge. A folding "
        "camp cot with a navy sleeping bag and a flat pillow, university textbooks stacked beside it and a pair "
        "of sneakers under it; a worn armchair with a grey blanket; a low wooden shelf kept like a small shrine: "
        "a framed middle-school graduation photograph of a boy in uniform with flowers, a faded photograph of a "
        "woman, an orange prescription pill bottle, a burnt-down candle on a saucer; on the wall above, a "
        "rectangular mirror completely covered with black cloth and silver tape; on the floor a fire-blackened "
        "tin bucket with ash and a red plastic lighter beside it. Lighting: act 2, warm amber safelight glow "
        "from the far side of the room, soft and sad. "),
    "FP6_studio_corner_safe": (
        "The player stands near the centre of the room and looks toward the south-west corner where two black "
        "walls meet, the mother's old studio corner, eye height 1.6 m; at the right edge the end of the "
        "stainless sink counter of the west wall is visible. A wooden large-format camera with brass fittings and black bellows on a heavy wooden tripod, a "
        "white umbrella studio light on a black stand, a tall roll of painted-cloud backdrop, a few framed sample "
        "family portraits and a faded price board for ID and family photos on the wall, a grey steel flat-file "
        "cabinet with a heavy chain and brass padlock around it, and a wooden crate with two curling official "
        "paper notices pasted on its side carrying a small old black steel safe with a brass combination dial, "
        "the safe the focus of the frame. Lighting: act 4, the warm bare bulb from behind the player with a faint "
        "cold teal tint in the shadows, the safe catching the light. No people anywhere. "),
}

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "darkroom_fp")
os.makedirs(out, exist_ok=True)
log = []
for name, shot in SHOTS.items():
    if wanted and not any(w in name for w in wanted):
        continue
    prompt = VIEW + shot + CORE + (ONE_ROOM if name[:3] in ("FP3", "FP4", "FP5", "FP6") else "") + END
    saved, sec = c.run(c.h3_graph(prompt, seed=seed, width=W, height=H, prefix=f"darkroom_fp/{name}", loras=CINE),
                       out, f"{name}_s{seed}")
    log.append({"name": name, "seed": seed, "size": [W, H], "loras": CINE, "sec": sec,
                "file": os.path.basename(saved[0]), "prompt": prompt})
    print(json.dumps({k: log[-1][k] for k in ("name", "sec", "file")}, ensure_ascii=False), flush=True)
c.free()
path = os.path.join(out, "prompts.json")
prev = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else []
json.dump(prev + log, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

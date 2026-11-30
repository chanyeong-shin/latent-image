"""Generate the room concept stills with MiniMax H3-Image through the local ComfyUI.

usage: python room_concept.py <3d folder> [view ...] [--seed N]
Prompts follow the cinematic-image-prompting skill (intent first, then framing, lens, physical light, texture,
continuity) and MiniMax's own caption style: one natural English paragraph, everything visible stated.
"""
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
base = sys.argv[1]
args = sys.argv[2:]
seed = int(args[args.index("--seed") + 1]) if "--seed" in args else 11
wanted = [a for a in args if not a.startswith("--") and not a.isdigit()]
sys.path.insert(0, os.path.join(base, "runtime", "tools"))
import comfy_api as c

# Shared set bible: the same room in every view, so the stills can be used as a layout reference.
ROOM = (
    "The room is a small abandoned office in a derelict building, about four metres wide, five metres long and "
    "2.6 metres high. Walls: old concrete under cracked off-white plaster that has peeled away in patches, darker "
    "with damp along the bottom metre, with water stains, hairline cracks and a few nail holes. Floor: worn dark "
    "wooden floorboards with gaps, a few boards lifted, dust and scattered sheets of paper. Ceiling: stained plaster "
    "with two rusty exposed pipes and one bare incandescent bulb hanging on a cord over the middle of the room. "
    "North short wall: a dented grey steel door with rust and scratches, and a small numeric keypad lock on the wall "
    "beside it. West long wall: a heavy dark wooden work desk with two drawers, an articulated metal desk lamp with "
    "a red bulb, a rusty metal folding chair, a cork board above the desk covered with pinned papers, photographs "
    "and red string, and a two-tier wooden wall shelf holding cassette tapes, bottles and a cardboard box. East long "
    "wall: a wooden window boarded up from the inside with rough planks, and a stained mattress with a crumpled "
    "blanket on the floor below it. South short wall: a tall grey two-door steel locker cabinet, and beside it a "
    "small old black steel safe with a brass combination dial sitting on a wooden crate, with a dented tin bucket "
    "blackened by fire next to it. In the middle of the room, under the bulb, stands a single plain old wooden "
    "chair facing the steel door. "
)
LOOK = (
    "Lighting: low-key and motivated by three sources only: the weak warm tungsten bulb overhead with soft falloff, "
    "the red desk lamp throwing a small pool of saturated red on the desk and wall, and thin shafts of cold "
    "teal-cyan daylight cutting through the gaps between the window planks, catching slow floating dust. Shadows "
    "are deep and teal-tinted, with visible contact shadows under every object. Palette: teal shadows, a restrained "
    "red accent, dark wood, old metal, faded yellowed paper. Texture: chipped paint, rust blooms, scratches, "
    "fingerprints in dust, frayed blanket fabric, warped wood grain. Photorealistic live-action film still, shot on "
    "a full-frame cinema camera, natural lens falloff, subtle film grain, gentle highlight bloom around the bulb, "
    "physically plausible reflections. Nobody is in the room. Any writing on papers is too small to read."
)
VIEWS = {
    "A_wide_from_southeast": (
        "Cinematic wide establishing still of an abandoned hideout room where someone has just woken up, empty and "
        "silent, tense and lonely. Camera: eye level at 1.5 metres in the south-east corner looking diagonally "
        "toward the north-west, 24mm lens, deep focus, level horizon. Composition: the wooden chair in the centre "
        "midground under the bare bulb, the work desk with the red lamp and the cork board along the left wall, the "
        "grey steel door with its keypad on the far wall right of centre, the edge of the mattress and teal light "
        "shafts entering from the right foreground. "
    ),
    "B_from_door_to_south": (
        "Cinematic wide still looking back into an abandoned hideout room from its only door, empty and silent, "
        "uneasy. Camera: eye level at 1.5 metres just inside the steel door on the north wall looking south down "
        "the length of the room, 24mm lens, deep focus. Composition: the wooden chair in the centre seen from the "
        "front under the bare bulb, the tall steel locker cabinet and the black safe on its crate with the burnt "
        "bucket against the far wall, the boarded window and mattress along the left wall with teal light shafts "
        "crossing the floor, the work desk with the red lamp and cork board along the right wall. "
    ),
    "C_desk_evidence": (
        "Cinematic medium still of a work desk in an abandoned hideout room, the place where a crime was planned, "
        "quiet and intimate. Camera: slightly above desk height looking down at about thirty degrees toward the "
        "west wall, 35mm lens, shallow depth of field with the desk top sharp. Composition: on the scratched dark "
        "desk top lie an old portable cassette recorder, three black cassette tapes with handwritten paper labels, "
        "a torn yellowed newspaper page, a half-burnt paper record with charred edges, a small square memo note, a "
        "small brass key, a mug and an ashtray, lit by the red desk lamp at the left; one drawer is slightly open; "
        "above it the cork board with pinned papers, photographs and red string falls softly out of focus, and the "
        "rusty folding chair is pushed back at the lower right. "
    ),
}
out = os.path.join(os.path.dirname(os.path.abspath(__file__)))
log = []
for name, shot in VIEWS.items():
    if wanted and name not in wanted:
        continue
    prompt = shot + ROOM + LOOK
    saved, sec = c.run(c.h3_graph(prompt, seed=seed, width=2720, height=1536, prefix=f"room_concept/{name}"), out, f"room_{name}_s{seed}")
    log.append({"view": name, "seed": seed, "sec": sec, "file": os.path.basename(saved[0]), "prompt": prompt})
    print(json.dumps({k: log[-1][k] for k in ("view", "seed", "sec", "file")}, ensure_ascii=False), flush=True)
c.free()
path = os.path.join(out, "room_concept_prompts.json")
prev = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else []
json.dump(prev + log, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

"""Photographs that appear inside the documents and puzzles of docs/기획/기획_마스터.md (2026-11-22).
Only the picture part is generated here; any readable writing is added afterwards by documents_compose.py.
The father is one and the same middle-aged office worker in every surveillance photo; faces stay small, distant
or turned away (master: the father's inner side stays a guess).

usage: python documents_photos.py <3d folder> [id-filter ...] [--seed N]
Output: assets/documents/photos/
"""
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
base = sys.argv[1]
args = sys.argv[2:]
seed = int(args[args.index("--seed") + 1]) if "--seed" in args else 901
wanted = [a for a in args if not a.startswith("--") and a != str(seed)]
sys.path.insert(0, os.path.join(base, "runtime", "tools"))
import comfy_api as c

BW = ("A real black-and-white 35mm film photograph printed on glossy fibre paper, visible film grain, slightly "
      "uneven darkroom print, no border, no text. ")
TELE = "Taken secretly from far away with a long telephoto lens: compressed perspective, the man small in the frame. "
MAN = "a heavy-set Korean man in his early fifties, grey office suit, short greying hair, a worn briefcase"
PHOTOS = {
    # D-07 surveillance (2025-2026)
    "surv_1_busstop": (BW + TELE + f"In an old downtown Korean street at morning, {MAN} waits at a bus stop, seen from behind and the side.", (1536, 1024)),
    "surv_2_crosswalk": (BW + TELE + f"{MAN} crossing a zebra crosswalk among other commuters, face turned away, rain-wet asphalt.", (1536, 1024)),
    "surv_3_gate": (BW + TELE + f"{MAN} unlocking the iron gate of an old two-storey shop-house with a shuttered ground-floor photo studio, night, a single street lamp.", (1536, 1024)),
    "surv_4_store": (BW + TELE + f"{MAN} coming out of a small corner shop holding a black plastic bag with bottles, evening.", (1536, 1024)),
    "surv_5_office": (BW + TELE + f"{MAN} smoking alone beside the entrance of a grey office building, lunchtime, others walking past.", (1536, 1024)),
    "surv_6_stairs": (BW + TELE + f"{MAN} climbing down subway station stairs, seen from above and behind.", (1536, 1024)),
    # the original print whose cropped part looks violent (act 2 reversal 1)
    "orig_memorial": (BW + "Inside a dim Korean living room at night, a heavy-set middle-aged man seen from behind sits on the floor "
                      "motionless before a small memorial table with a framed portrait of a smiling woman with a black ribbon, "
                      "his right hand raised gripping a soju bottle by the neck, other bottles on the floor; still, heavy, sad.", (1536, 1024)),
    # act 3 reversal 2: positive print
    "corridor_handle": (BW + "In a dark narrow corridor of a home, a middle-aged man seen from behind stands holding the handle of a "
                        "closed bedroom door, neither opening it nor leaving; a thin line of light under the door.", (1024, 1536)),
    # act 3 reversal 3: background in focus
    "kitchen_table": (BW + "A small kitchen table photographed so the background is sharp: a broken coffee cup in two pieces, a "
                      "crumpled hospital receipt, a folded note with numbers, a half-empty bottle, an ashtray; a blurred figure "
                      "at the very edge of the frame.", (1536, 1024)),
    # mother (D-10), family (act 3 projection), studio front
    "mother": ("A faded colour photograph from around 2015, slightly warm and washed out: a smiling Korean woman in her early "
               "forties wearing a navy work apron with a name tag, standing in front of the glass door of her small "
               "neighbourhood photo studio, a camera on a strap around her neck, gentle and proud. No readable text.", (1024, 1536)),
    "family": ("A faded colour family snapshot from around 2012: a Korean father in a suit, a mother in a navy apron and a "
               "small boy of about eight standing together in front of a small neighbourhood photo studio shop window, "
               "slightly stiff, smiling. No readable text.", (1536, 1024)),
    # act 4: the three frames of 2021.05.07 (non-graphic)
    "frame1_mother_crossing": (BW + "A woman in her forties smiling and waving as she walks across a city crosswalk toward the "
                               "camera on a grey rainy afternoon, umbrella in hand.", (1536, 1024)),
    "frame2_blur": (BW + "A violently motion-blurred photograph of a city street, streaks of headlights and rain, nothing "
                    "recognisable, the camera jerked sideways.", (1536, 1024)),
    "frame3_street": (BW + "A tilted, half-out-of-focus photograph of a wet city street seen from a crosswalk: people "
                      "stopping and running in the distance, an umbrella on the road, blurred headlights; indistinct, nothing graphic.", (1536, 1024)),
    # newspapers
    "news_crosswalk": (BW + "A press photograph: a rainy downtown crosswalk at dusk taped off with police line, a dropped umbrella "
                       "on the asphalt, onlookers, police officers from behind; nothing graphic.", (1536, 1024)),
    "news_house": (BW + "A press photograph: an old two-storey Korean shop-house at night with police tape across the gate and a "
                   "patrol car, flashlights; nothing graphic.", (1536, 1024)),
    # realistic versions of the team's anime-style ID / graduation pictures (same person and composition)
    "id_portrait": ("A realistic Korean ID-card photograph of a 19-year-old Korean young man: front-facing, neutral "
                    "expression, slightly tired eyes, messy dark black hair falling over the forehead, plain white collared "
                    "shirt, plain pale grey background, even flat studio light, passport photo framing from the chest up.", (768, 1024)),
    "graduation": ("A real faded colour photograph from 2021: a 16-year-old Korean boy in a dark navy middle-school uniform "
                   "blazer and striped tie, messy dark hair over his forehead, a faint gentle smile, holding a rolled diploma "
                   "tied with a red ribbon and a bouquet of carnations and baby's breath, in front of a school building with "
                   "balloons and other students blurred behind; slightly warm, film grain.", (1024, 1152)),
    # textures
    "paper_aged": ("A flat top-down scan of a single sheet of old off-white paper with faint stains, creases and soft edges, "
                   "completely blank, evenly lit, filling the frame.", (1024, 1408)),
}

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "documents", "photos")
os.makedirs(out, exist_ok=True)
log = []
for name, (prompt, (w, h)) in PHOTOS.items():
    if wanted and not any(x in name for x in wanted):
        continue
    saved, sec = c.run(c.h3_graph(prompt + " No people looking at the camera, no captions or watermarks.", seed=seed, width=w,
                                  height=h, prefix=f"assets/documents/{name}"), out, name)
    log.append({"name": name, "seed": seed, "sec": sec, "file": os.path.basename(saved[0]), "prompt": prompt})
    print(json.dumps({k: log[-1][k] for k in ("name", "sec")}, ensure_ascii=False), flush=True)
c.free()
json.dump(log, open(os.path.join(out, "prompts.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

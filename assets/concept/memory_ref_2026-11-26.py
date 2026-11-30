"""2026-11-26 user playtest: "memory first, then act on it, the hint lives in the memory".
References for (1) the paper-cutout shadow memory scenes (mother/child, father) drawn INTO real game captures, shown as
2 photo-cut poses each (stop-motion feel), and (2) a less makeshift title screen.
usage: python assets/concept/memory_ref_2026-11-26.py <3d folder> [scene ...] [--seeds 2]
Out: assets/concept/memory_ref_2026-11-26/<scene>/<pose>_s<seed>.png + _sheet.jpg
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")
base = sys.argv[1]
args = sys.argv[2:]
seeds = int(args[args.index("--seeds") + 1]) if "--seeds" in args else 2
wanted = [a for a in args if not a.startswith("--") and a != str(seeds)]
sys.path.insert(0, os.path.join(base, "runtime", "tools"))
import comfy_api as c  # noqa: E402

here = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(here, "memory_ref_2026-11-26")
A = os.path.join(here, "..", "..", "unity", "Assets", "Screenshots", "audit", "A")

LEAD = ("Image 1 is a frame from a first-person narrative mystery game set in a darkroom. Keep EXACTLY its camera, "
        "framing, room, objects and lighting colour. Remove all on-screen text, labels, brackets and UI. "
        "Add into the room, standing on its floor at believable scale and correctly lit and occluded, a MEMORY: ")
SHADOW = (" Every remembered person is a flat, pure matte-black paper cut-out silhouette, like a figure cut from black "
          "construction paper with scissors: slightly rough cut edges, a thin pale paper edge where the cut catches the "
          "light, faint paper fibre texture, a tiny curl at one edge, no face, no features, no clothing detail, no "
          "gradients - only the outline tells the pose. The cut-out stands upright in the room like a stage prop and "
          "casts a soft real shadow. It looks like a single frozen photograph, not motion. Nothing else in the room "
          "changes. No text, no watermarks.")

SCENES = {
    # 2막 motive: mother taught the child the dilution at these very trays -> the hint (ratio, order) is in the memory
    "mother_trays": {
        "img": "30_use_P07_dev_tray_0.png",
        "poses": {
            "pose1": "an adult woman silhouette (the mother, shoulder-length hair, apron outline) stands at the sink beside "
                     "the trays, holding up a measuring cylinder at eye level as if showing it; a small child silhouette "
                     "(about 12 years old) stands on her left on tiptoe, looking up at the cylinder.",
            "pose2": "the same mother silhouette now bends over the trays pouring from a bottle into the measuring "
                     "cylinder, the child silhouette beside her holds out both hands flat like counting on fingers; "
                     "same place by the sink.",
        },
    },
    # 1막 rewind motive: mother taught the child to rewind film at the desk
    "mother_desk": {
        "img": "09_shot_act1_start.png",
        "poses": {
            "pose1": "an adult woman silhouette (the mother, shoulder-length hair) sits on the chair at the desk under the "
                     "photo board, holding a film camera upside down at chest height; a small child silhouette leans on "
                     "the desk beside her watching.",
            "pose2": "the mother silhouette at the desk now turns a small crank on the bottom of the camera with one "
                     "hand, the other thumb pressing the camera base; the child silhouette's hand reaches toward the "
                     "camera.",
        },
    },
    # 1막 door event made readable: the father once stood at this door and did not come in
    "father_door": {
        "img": "21_shot_door_event.png",
        "poses": {
            "pose1": "a tall adult man silhouette (the father, heavy shoulders, short hair) stands just inside the open "
                     "steel door, one hand on the lever handle, head lowered, not stepping in.",
            "pose2": "the same father silhouette half turned away toward the door frame, hand slipping off the "
                     "handle, a bottle hanging from the other hand; the door stays half open behind him.",
        },
    },
}

TITLE_LEAD = ("Image 1 is the title screen of a first-person narrative mystery game, a dim darkroom in a closed photo "
              "studio behind a plain title text and a three-item menu. Keep the same camera, room and lighting behind "
              "the interface. Redesign ONLY the title and menu as a finished, deliberate key-art title screen: ")
TITLE_TAIL = (" The title is the Korean word 잠상 (exactly these two Hangul syllables) with the subtitle 닫힌 방의 기억; "
              "menu items exactly 게임 시작, 설정, 종료. No decorative dashes around menu items. No English, no logos, "
              "no watermarks, no other text.")
TITLES = {
    "title": {
        "img": "01_shot_title.png",
        "poses": {
            "brush": "the title 잠상 large, set in an elegant high-contrast Korean serif (Myeongjo-style), warm off-white, "
                     "placed lower-left on a third with generous empty space, the subtitle small with wide letter "
                     "spacing under a thin hairline; menu stacked small and left-aligned under it, the selected item "
                     "marked by a tiny amber safelight dot, not by dashes.",
            "print": "the title 잠상 printed as if exposed onto photo paper: large Korean Myeongjo serif, slightly soft "
                     "and grainy like an enlarger print, sitting on a narrow strip of white photo paper pinned to the "
                     "drying line in the room; subtitle and menu in small clean type beside a 35mm film-edge "
                     "frame-number strip; selected item underlined by a short amber line.",
            "stamp": "a centred composition: the title 잠상 big in a refined brush-and-ink Korean calligraphic style, "
                     "dark-red safelight glow behind it, subtitle in small spaced Myeongjo, a thin film-strip rule "
                     "between title and menu; menu items small, the selected one slightly brighter with a soft red glow.",
        },
    },
}


def sheet(scene, d, files, img):
    font = ImageFont.truetype("C:/Windows/Fonts/malgun.ttf", 22)
    tiles = [(img, "game capture")] + [(f, os.path.basename(f)) for f in files]
    W, H = 512, 288
    cols = 3
    rows = (len(tiles) + cols - 1) // cols
    im = Image.new("RGB", (cols * (W + 10) + 10, rows * (H + 36) + 10), (18, 18, 18))
    dr = ImageDraw.Draw(im)
    for i, (p, label) in enumerate(tiles):
        x, y = 10 + (i % cols) * (W + 10), 10 + (i // cols) * (H + 36)
        im.paste(Image.open(p).convert("RGB").resize((W, H)), (x, y + 30))
        dr.text((x, y + 2), label, fill=(255, 210, 120), font=font)
    im.save(os.path.join(d, "_sheet.jpg"), quality=85)


for group, lead, tail in ((SCENES, LEAD, SHADOW), (TITLES, TITLE_LEAD, TITLE_TAIL)):
    for scene, s in group.items():
        if wanted and scene not in wanted:
            continue
        d = os.path.join(OUT, scene)
        os.makedirs(d, exist_ok=True)
        img = os.path.join(A, s["img"])
        ref = c.upload(img)
        gw, gh = Image.open(img).size
        w = 1920
        h = int(round(w * gh / gw / 16)) * 16
        made = []
        for pose, text in s["poses"].items():
            for sd in range(1, seeds + 1):
                g = c.h3_graph(lead + text + tail, seed=900 + sd, width=w, height=h, ref_images=[ref],
                               prefix=f"memory_ref/{scene}_{pose}")
                files, sec = c.run(g, d, f"{pose}_s{sd}")
                made += files
                print(scene, pose, sd, f"{sec}s", flush=True)
        sheet(scene, d, made, img)
c.free()

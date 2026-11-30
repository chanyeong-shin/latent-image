"""Minimal ComfyUI API client + graph for MiniMax H3-Image (text-to-image and reference editing)."""
import json
import mimetypes
import os
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

SERVER = os.environ.get("COMFY_URL", "http://127.0.0.1:8188")

H3_UNET = "minimax_h3_image_pruned_w4a8.safetensors"
H3_CLIP = "qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors"
H3_VAE = "minimax_h3_image_vae_fp16.safetensors"


def _req(path, data=None, headers=None):
    req = urllib.request.Request(SERVER + path, data=data, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{e.code} {path}: {e.read().decode('utf-8', 'replace')[:3000]}") from None


def upload(path):
    boundary = uuid.uuid4().hex
    name = os.path.basename(path)
    ctype = mimetypes.guess_type(name)[0] or "application/octet-stream"
    with open(path, "rb") as f:
        payload = f.read()
    body = (
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"image\"; filename=\"{uuid.uuid4().hex[:8]}_{name.encode('ascii', 'ignore').decode() or 'img.png'}\"\r\n"
        f"Content-Type: {ctype}\r\n\r\n"
    ).encode() + payload + (
        f"\r\n--{boundary}\r\nContent-Disposition: form-data; name=\"overwrite\"\r\n\r\ntrue\r\n--{boundary}--\r\n"
    ).encode()
    res = json.loads(_req("/upload/image", body, {"Content-Type": f"multipart/form-data; boundary={boundary}"}))
    return res["name"]


def run(graph, out_dir, stem, timeout=1800, keep_names=False):
    """keep_names: save as <stem>__<ComfyUI file name> so several outputs can be told apart."""
    pid = json.loads(_req("/prompt", json.dumps({"prompt": graph, "client_id": "claude"}).encode(),
                          {"Content-Type": "application/json"}))["prompt_id"]
    t0 = time.time()
    while True:
        hist = json.loads(_req(f"/history/{pid}"))
        if pid in hist:
            h = hist[pid]
            st = h.get("status", {})
            if st.get("status_str") == "error":
                raise RuntimeError(json.dumps(st.get("messages", []))[-2000:])
            if st.get("completed"):
                break
        if time.time() - t0 > timeout:
            raise TimeoutError(pid)
        time.sleep(2)
    os.makedirs(out_dir, exist_ok=True)
    saved = []
    for node_out in h["outputs"].values():
        for items in node_out.values():
            for item in items if isinstance(items, list) else []:
                if not isinstance(item, dict) or "filename" not in item or item.get("type") != "output":
                    continue
                q = urllib.parse.urlencode({"filename": item["filename"], "subfolder": item.get("subfolder", ""), "type": "output"})
                ext = os.path.splitext(item["filename"])[1]
                dst = (os.path.join(out_dir, f"{stem}__{item['filename']}") if keep_names else
                       os.path.join(out_dir, f"{stem}{'' if not saved else f'_{len(saved)}'}{ext}"))
                with open(dst, "wb") as f:
                    f.write(_req(f"/view?{q}"))
                saved.append(dst)
    return saved, round(time.time() - t0, 1)


def free():
    _req("/free", json.dumps({"unload_models": True, "free_memory": True}).encode(), {"Content-Type": "application/json"})


def h3_graph(prompt, seed=1, steps=6, width=2048, height=2048, ref_images=(), prefix="h3", loras=()):
    """loras: [(file in assets/models/loras, strength), ...]"""
    g = {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": H3_UNET, "weight_dtype": "default"}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": H3_CLIP, "type": "minimax", "device": "default"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": H3_VAE}},
        "4": {"class_type": "MiniMaxH3ImageConditioning",
              "inputs": {"clip": ["2", 0], "vae": ["3", 0], "prompt": prompt, "width": width, "height": height}},
        "5": {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["4", 0]}},
        "6": {"class_type": "KSampler", "inputs": {"model": ["1", 0], "positive": ["4", 0], "negative": ["5", 0],
                                                    "latent_image": ["4", 1], "seed": seed, "steps": steps, "cfg": 1.0,
                                                    "sampler_name": "euler", "scheduler": "simple", "denoise": 1.0}},
        "7": {"class_type": "VAEDecode", "inputs": {"samples": ["6", 0], "vae": ["3", 0]}},
        "8": {"class_type": "SaveImage", "inputs": {"images": ["7", 0], "filename_prefix": prefix}},
    }
    for i, (name, strength) in enumerate(loras, 1):  # chain LoraLoaderModelOnly between the UNet and the sampler
        nid = f"l{i}"
        g[nid] = {"class_type": "LoraLoaderModelOnly",
                  "inputs": {"model": g["6"]["inputs"]["model"], "lora_name": name, "strength_model": strength}}
        g["6"]["inputs"]["model"] = [nid, 0]
    for i, name in enumerate(ref_images, 1):
        nid = str(20 + i)
        g[nid] = {"class_type": "LoadImage", "inputs": {"image": name}}
        g["4"]["inputs"][f"images.image_{i}"] = [nid, 0]
    return g


def stage_glb(path):
    """Copy a GLB into ComfyUI's input/3d so Load3DAdvanced can read it; returns its model_file value."""
    import shutil
    name = f"{uuid.uuid4().hex[:8]}_{os.path.basename(path).encode('ascii', 'ignore').decode() or 'model.glb'}"
    dest_dir = os.path.join(os.path.dirname(__file__), "..", "..", "..", "comfyui", "ComfyUI", "input", "3d")
    os.makedirs(dest_dir, exist_ok=True)
    shutil.copy2(path, os.path.join(dest_dir, name))
    return f"3d/{name}"


RIGGER_DEFAULTS = {
    "SkinTokensLocal": {"top_k": 5, "top_p": 0.95, "temperature": 1.0, "repetition_penalty": 2.0, "num_beams": 10,
                        "use_skeleton": False, "use_transfer": True},
    "UniRigLocal": {"seed": 12345, "generation_profile": "articulationxl", "metadata_mode": "auto"},
}


def rig_motion_graph(model_file, prompt, rigger="SkinTokensLocal", seed=42, cfg_scale=5.0, face_right="", face_left="", prefix="3d/rig"):
    """Load3DAdvanced -> rigger (SkinTokensLocal/UniRigLocal) -> UniMateLocal; saves the rigged and the animated GLB."""
    m = lambda nid, slot=0: [nid, slot]
    g = {
        "load": {"class_type": "Load3DAdvanced", "inputs": {"model_file": model_file, "viewport_state": "", "width": 1024, "height": 1024}},
        "rig": {"class_type": rigger, "inputs": {"model_3d": m("load"), **RIGGER_DEFAULTS[rigger]}},
        "save_rig": {"class_type": "Save3DAdvanced", "inputs": {"model_3d": m("rig"), "filename_prefix": prefix + "_rigged", "viewport_state": "", "width": 1024, "height": 1024}},
    }
    if prompt:
        g["anim"] = {"class_type": "UniMateLocal", "inputs": {"rigged": m("rig"), "prompt": prompt, "seed": seed, "cfg_scale": cfg_scale,
                                                              "face_right": face_right, "face_left": face_left}}
        g["save_anim"] = {"class_type": "Save3DAdvanced", "inputs": {"model_3d": m("anim"), "filename_prefix": prefix + "_animated", "viewport_state": "", "width": 1024, "height": 1024}}
    return g


def pixal3d_mv_graph(views, seed=42, fov=20.0, texture_size=1024, prefix="3d/pixal3d", faces=700000):
    """Native ComfyUI Pixal3D multi-view (template 3d_pixal3d_multi_views) on pre-framed square RGBA views.

    views maps ComfyUI roles (front/left/back/right) to uploaded image names. ComfyUI's "left" sits at
    azimuth 90 (camera on +x), which Modly called "right".
    """
    m = lambda nid, slot=0: [nid, slot]
    g = {
        "unet": {"class_type": "UNETLoader", "inputs": {"unet_name": "pixal3d_multiview_int8_convrot.safetensors", "weight_dtype": "default"}},
        "dino": {"class_type": "CLIPVisionLoader", "inputs": {"clip_name": "dino_v3_L_naf_fp32.safetensors"}},
        "svae": {"class_type": "VAELoader", "inputs": {"vae_name": "trellis_2_shape_vae_bf16.safetensors"}},
        "tvae": {"class_type": "VAELoader", "inputs": {"vae_name": "trellis_2_texture_vae_bf16.safetensors"}},
        "cond": {"class_type": "Pixal3DMultiViewConditioning", "inputs": {"clip_vision_model": m("dino"), "fov": fov}},
        "cfg_ss": {"class_type": "CFGOverride", "inputs": {"model": m("unet"), "cfg": 1.0, "start_percent": 0.667, "end_percent": 1.0}},
        "rs_ss": {"class_type": "RescaleCFG", "inputs": {"model": m("cfg_ss"), "multiplier": 0.7}},
        "shift": {"class_type": "ModelSamplingSD3", "inputs": {"model": m("rs_ss"), "shift": 5.0}},
        "cfg_sh": {"class_type": "CFGOverride", "inputs": {"model": m("unet"), "cfg": 1.0, "start_percent": 0.769, "end_percent": 1.0}},
        "rs_sh": {"class_type": "RescaleCFG", "inputs": {"model": m("cfg_sh"), "multiplier": 0.5}},
        "empty": {"class_type": "EmptyTrellis2LatentStructure", "inputs": {"batch_size": 1}},
        "k_ss": {"class_type": "KSampler", "inputs": {"model": m("shift"), "positive": m("cond"), "negative": m("cond", 1), "latent_image": m("empty"),
                                                      "seed": seed + 14, "steps": 12, "cfg": 7.5, "sampler_name": "euler", "scheduler": "normal", "denoise": 1.0}},
        "struct": {"class_type": "VaeDecodeStructureTrellis2", "inputs": {"samples": m("k_ss"), "vae": m("svae"), "resolution": "32"}},
        "shape": {"class_type": "Trellis2ShapeStage", "inputs": {"positive": m("cond"), "negative": m("cond", 1), "voxel": m("struct")}},
        "k_sh": {"class_type": "KSampler", "inputs": {"model": m("rs_sh"), "positive": m("shape"), "negative": m("shape", 1), "latent_image": m("shape", 2),
                                                      "seed": seed, "steps": 20, "cfg": 7.5, "sampler_name": "euler", "scheduler": "normal", "denoise": 1.0}},
        "up": {"class_type": "Trellis2UpsampleStage", "inputs": {"positive": m("shape"), "negative": m("shape", 1), "shape_latent": m("k_sh"), "vae": m("svae"), "target_resolution": 1536}},
        "k_up": {"class_type": "KSampler", "inputs": {"model": m("rs_sh"), "positive": m("up"), "negative": m("up", 1), "latent_image": m("up", 2),
                                                      "seed": seed, "steps": 12, "cfg": 7.5, "sampler_name": "euler", "scheduler": "simple", "denoise": 1.0}},
        "mesh": {"class_type": "VaeDecodeShapeTrellis", "inputs": {"samples": m("k_up"), "vae": m("svae")}},
        "tex": {"class_type": "Trellis2TextureStage", "inputs": {"positive": m("up"), "negative": m("up", 1), "shape_latent": m("k_up")}},
        "k_tex": {"class_type": "KSampler", "inputs": {"model": m("unet"), "positive": m("tex"), "negative": m("tex", 1), "latent_image": m("tex", 2),
                                                       "seed": seed + 1, "steps": 12, "cfg": 1.0, "sampler_name": "euler", "scheduler": "normal", "denoise": 1.0}},
        "colors": {"class_type": "VaeDecodeTextureTrellis", "inputs": {"samples": m("k_tex"), "vae": m("tvae"), "shape_subdivides": m("mesh", 1)}},
        "remesh": {"class_type": "RemeshMesh", "inputs": {"mesh": m("mesh"), "resolution": 768, "sign_mode": "solid", "sign_mode.fill": 20.0, "sign_mode.qef": False,
                                                          "band": 1.0, "project_back": 0.0, "fix_poles": False, "smooth_iters": 20,
                                                          "drop_small_components": 0.01, "precluster_max_verts": 20000000}},
        "dec": {"class_type": "DecimateMesh", "inputs": {"mesh": m("remesh"), "target_face_count": faces, "placement_mode": "midpoint"}},
        "smooth": {"class_type": "MeshSmoothNormals", "inputs": {"mesh": m("dec"), "crease_angle": 180.0}},
        "uv": {"class_type": "UnwrapMesh", "inputs": {"mesh": m("smooth"), "segmenter": "pec", "resolution": texture_size, "padding": 1, "weld_distance": 0.0002}},
        "bake": {"class_type": "BakeTextureFromVoxel", "inputs": {"mesh": m("uv"), "voxel_colors": m("colors"), "texture_size": texture_size, "reference_mesh": m("mesh")}},
        "nrm": {"class_type": "BakeNormalMapFromMesh", "inputs": {"low_poly": m("uv"), "high_poly": m("remesh"), "resolution": texture_size, "cage_distance": 0.05, "ignore_backfaces": True}},
        "ao": {"class_type": "BakeAmbientOcclusion", "inputs": {"low_poly": m("uv"), "high_poly": m("remesh"), "resolution": texture_size, "samples": 64,
                                                                "max_distance": 0.71, "strength": 1.0, "bias": 0.01}},
        "apply": {"class_type": "ApplyTextureToMesh", "inputs": {"mesh": m("uv"), "base_color": m("bake"), "metallic": m("bake", 1), "roughness": m("bake", 2),
                                                                 "occlusion": m("ao"), "normal_map": m("nrm")}},
        "smooth2": {"class_type": "MeshSmoothNormals", "inputs": {"mesh": m("apply"), "crease_angle": 180.0}},
        "file": {"class_type": "MeshToFile3D", "inputs": {"mesh": m("smooth2")}},
        "paint": {"class_type": "Pixal3DSourcePaint", "inputs": {"model_3d": m("file"), "fov": fov}},
        "save": {"class_type": "Save3DAdvanced", "inputs": {"model_3d": m("paint"), "filename_prefix": prefix, "viewport_state": "", "width": 1024, "height": 1024}},
        "save_raw": {"class_type": "Save3DAdvanced", "inputs": {"model_3d": m("file"), "filename_prefix": prefix + "_raw", "viewport_state": "", "width": 1024, "height": 1024}},
    }
    for role, name in views.items():
        g[f"img_{role}"] = {"class_type": "LoadImage", "inputs": {"image": name}}
        # LoadImage drops alpha; re-attach it so the conditioning premultiplies onto black.
        g[f"rgba_{role}"] = {"class_type": "JoinImageWithAlpha", "inputs": {"image": m(f"img_{role}"), "alpha": m(f"img_{role}", 1)}}
        g["cond"]["inputs"][role] = m(f"rgba_{role}")
        g["paint"]["inputs"][role] = m(f"img_{role}")
        g["paint"]["inputs"][f"{role}_mask"] = m(f"img_{role}", 1)
    return g

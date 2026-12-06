"""Reusable Sketchfab Data API v3 uploader for 3D GLB/glTF engineering models.

Usage (once SKETCHFAB_API_TOKEN is set in your environment):
  $env:SKETCHFAB_API_TOKEN = "<your-sketchfab-api-token>"
  python upload_to_sketchfab.py --glb H2_ICE_WaterReactor_Powertrain.glb --publish
"""

import argparse
import json
import os
import sys
import urllib.request
import urllib.error
import uuid

DEFAULT_TITLE = "1.6L Direct-Injection Hydrogen ICE + On-Board Al-H2O Reactor"
DEFAULT_DESC = """Open-source, parametric 1.6 L Flat-4 Direct-Injection Hydrogen ICE + on-board 6 bar 316L Al-H2O hydrogen reactor & steam-recovery water-mist system (80 PBR parts, 1240x820x538 mm).

Specs (Rev 2.0 Turbo):
- 1.585 L Boxer (85.5x69 mm, 12:1 CR) | 88 kW (118 hp) / 205 N.m
- Post-IVC 15 bar DI H2 + 8 bar distilled mist + 15% cooled EGR + lambda=2.2 (~39% BTE, 0 g CO2/soot)
- Reactor: 2Al + 6H2O -> 2Al(OH)3 + 3H2 + 836 kJ (4.5 kg Al cartridge, 6 bar op / 8 bar ASME PRV, liquid cooling)
- Dual-source 3-way selector + red SAE J2600 port (also accepts 350 bar H2 tank)
- Safety: Dual 20 um sintered-bronze flashback arrestors & Meyer tapered-pin valve + vacuum shutoff

Full Open-Source FreeCAD/STEP (147 parts), Blender scene, simulations & 43-page manual on GitHub (expert feedback welcome!):
https://github.com/jeanvilain666-bot/H2-ICE-WaterReactor

FreeCAD Piping Addon:
https://github.com/jeanvilain666-bot/FluidPipeStudio"""
DEFAULT_TAGS = [
    "hydrogen", "engine", "boxer", "flat4", "h2-ice", "reactor", "cad",
    "freecad", "blender", "mechanical", "engineering", "open-source", "clean-energy", "cutaway"
]


def _encode_multipart(fields, files):
    boundary = f"----SketchfabBoundary{uuid.uuid4().hex}"
    body = bytearray()
    for name, val in fields:
        body.extend(f"--{boundary}\r\n".encode("utf-8"))
        body.extend(f'Content-Disposition: form-data; name="{name}"\r\n\r\n'.encode("utf-8"))
        body.extend(str(val).encode("utf-8"))
        body.extend(b"\r\n")
    for name, filename, content_type, data in files:
        body.extend(f"--{boundary}\r\n".encode("utf-8"))
        body.extend(f'Content-Disposition: form-data; name="{name}"; filename="{filename}"\r\n'.encode("utf-8"))
        body.extend(f"Content-Type: {content_type}\r\n\r\n".encode("utf-8"))
        body.extend(data)
        body.extend(b"\r\n")
    body.extend(f"--{boundary}--\r\n".encode("utf-8"))
    return f"multipart/form-data; boundary={boundary}", bytes(body)


def upload_model(glb_path, token, name, description, tags, downloadable=True, publish=False, license_slug="by"):
    with open(glb_path, "rb") as fp:
        glb_bytes = fp.read()

    fields = [
        ("name", name),
        ("description", description),
        ("tags", " ".join(tags)),
        ("categories", "science-technology"),
        ("categories", "cars-vehicles"),
        ("isPublished", "true" if publish else "false"),
        ("isInspectable", "true"),
    ]
    if downloadable:
        fields.append(("license", license_slug))

    ctype, payload = _encode_multipart(
        fields,
        [("modelFile", os.path.basename(glb_path), "model/gltf-binary", glb_bytes)],
    )
    req = urllib.request.Request(
        "https://api.sketchfab.com/v3/models",
        data=payload,
        method="POST",
        headers={
            "Authorization": f"Token {token}",
            "Content-Type": ctype,
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            raw = resp.read().decode("utf-8")
            info = json.loads(raw) if raw else {}
            uid = info.get("uid", "")
            print(f"[Sketchfab] Upload accepted (HTTP {resp.status}) | UID: {uid}")
            if uid:
                print(f"[Sketchfab] Model URL: https://sketchfab.com/3d-models/{uid}")
            return info
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="replace")
        print(f"[Sketchfab ERROR] HTTP {e.code}: {err_body}", file=sys.stderr)
        sys.exit(1)


def main():
    ap = argparse.ArgumentParser(description="Upload a GLB model to Sketchfab via Data API v3.")
    ap.add_argument("--glb", default=os.path.join(os.path.dirname(__file__), "H2_ICE_WaterReactor_Powertrain.glb"))
    ap.add_argument("--name", default=DEFAULT_TITLE)
    ap.add_argument("--publish", action="store_true", help="Publish immediately (otherwise saves as draft)")
    ap.add_argument("--no-download", action="store_true", help="Disable free CC-BY download")
    args = ap.parse_args()

    token = os.environ.get("SKETCHFAB_API_TOKEN", "").strip()
    if not token:
        print("Error: Set SKETCHFAB_API_TOKEN in your environment before running.", file=sys.stderr)
        sys.exit(2)

    upload_model(
        glb_path=os.path.abspath(args.glb),
        token=token,
        name=args.name,
        description=DEFAULT_DESC,
        tags=DEFAULT_TAGS,
        downloadable=not args.no_download,
        publish=args.publish,
    )


if __name__ == "__main__":
    main()

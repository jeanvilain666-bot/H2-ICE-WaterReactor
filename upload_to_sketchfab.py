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
DEFAULT_DESC = """Open-source, fully parametric **1.6 L Horizontally-Opposed (Flat-4) Direct-Injection Hydrogen Internal Combustion Engine** integrated with an **on-board 6 bar 316L stainless Aluminum-Water (Al-H2O) hydrogen generator** and **exhaust steam-recovery water-mist system** (80 named PBR parts, 1240 x 820 x 538 mm).

### Key Specifications (Rev 2.0 Turbo)
- **Engine:** 1.585 L Flat-4 Boxer (85.5 x 69.0 mm, 12.0:1 CR) | **88.0 kW (118 hp) / 205 N.m**
- **Combustion:** Post-IVC 15 bar Direct H2 Injection + 8 bar Distilled Water-Mist + 15% Cooled EGR + Ultra-Lean lambda = 2.2 (~39% BTE, 0 g CO2 / soot)
- **On-Board H2 Reactor:** 2Al + 6H2O -> 2Al(OH)3 + 3H2 + 836 kJ (4.5 kg activated-Al cartridge, 6 bar op / 8 bar ASME PRV, 650 W/K liquid cooling, recyclable Al(OH)3 byproduct)
- **Dual-Source Fueling:** 3-way selector + red SAE J2600 port also accepts an external 350 bar regulated H2 tank
- **Safety:** Dual 20 um sintered-bronze flashback arrestors, Meyer US4389981A tapered-pin valve + vacuum shutoff solenoid, stainless thermal bulkhead with elastomer grommets

### Full Open-Source CAD, 147 Individual STEP Parts, Simulations & 43-Page Engineering Manual
Download the FreeCAD 26.3 parametric scripts, STEP files, Blender 5.0 scene, thermo-fluid simulations, blueprints, and leave expert feedback on GitHub:
https://github.com/jeanvilain666-bot/H2-ICE-WaterReactor

Companion FreeCAD Piping & Flow-Audit Workbench:
https://github.com/jeanvilain666-bot/FluidPipeStudio

*Licensed CC BY 4.0 (3D models/CAD) & MIT (code) — free to download, inspect, remix, and improve.*
"""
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

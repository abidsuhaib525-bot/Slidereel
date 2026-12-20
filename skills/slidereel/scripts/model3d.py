"""
model3d.py — real 3D models (.glb) inside PowerPoint, morph-animated.

PowerPoint 365 / 2019+ morphs a 3D model between slides when it carries the same name: it ORBITS
(roty), TILTS (rotx), ROLLS (rotz) and ZOOMS (frame size) the model smoothly — a camera move no flat
shape can fake. Older viewers and LibreOffice show the fallback picture, which this module renders
from the mesh itself, so previews look right too.

    from model3d import add_model3d, fetch_sample
    glb = fetch_sample("Fox")                     # Khronos glTF sample (check its licence), or your own .glb
    add_model3d(slide, "!!model", glb, 1100, 140, 760, 760, roty=30, rotx=8)

    python3 model3d.py samples                    # Khronos sample models that download reliably
    python3 model3d.py fetch DamagedHelmet        # -> ~/.cache/slidereel/models/DamagedHelmet.glb
    python3 model3d.py info model.glb             # size, triangles, bounds, textures, draco?
    python3 model3d.py preview model.glb out.png --roty 30 --rotx 10

XML structure (am3d:model3d in mc:AlternateContent, camera / trans / raster / viewport / lights, bounding-box
centring and scale) is ported from OfficeCLI's PowerPointHandler.Add.Model3D.cs — Apache-2.0,
© 2026 OfficeCLI (https://OfficeCLI.AI). See NOTICE.md.
"""
from __future__ import annotations

import io
import json
import math
import os
import struct
import sys
import uuid

import numpy as np

AM3D = "http://schemas.microsoft.com/office/drawing/2017/model3d"
RT_MODEL3D = "http://schemas.microsoft.com/office/2017/06/relationships/model3d"
CT_GLB = "model/gltf.binary"
CACHE = os.environ.get("SLIDEREEL_MODEL_CACHE", os.path.expanduser("~/.cache/slidereel/models"))
KHRONOS = "https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets/main/Models/{n}/glTF-Binary/{n}.glb"
SAMPLES = {  # name: (what it is, licence as published by Khronos — always re-check before commercial use)
    "Fox": ("low-poly fox character", "CC0 / CC-BY 4.0 (see the model's README)"),
    "Duck": ("rubber duck", "SCEA Shared Source"),
    "Avocado": ("photoreal avocado half", "CC0"),
    "DamagedHelmet": ("sci-fi battle helmet", "CC-BY 4.0"),
    "FlightHelmet": ("WWII flight helmet on stand", "CC0"),
    "Lantern": ("old street lantern", "CC0"),
    "WaterBottle": ("metal water bottle", "CC0"),
    "BoomBox": ("retro boombox", "CC0"),
    "ToyCar": ("toy car", "CC-BY 4.0"),
    "SheenChair": ("velvet armchair", "CC-BY 4.0"),
    "ABeautifulGame": ("chess set", "CC-BY 4.0"),
    "AntiqueCamera": ("antique camera", "CC0"),
    "Suzanne": ("Blender monkey head", "CC0"),
    "CesiumMilkTruck": ("cartoon milk truck", "CC-BY 4.0"),
    "BrainStem": ("animated robot figure", "CC-BY 4.0"),
}


# ------------------------------------------------------------------------------------- GLB reading
def _read_glb(path):
    data = open(path, "rb").read()
    magic, ver, total = struct.unpack_from("<4sII", data, 0)
    if magic != b"glTF":
        raise ValueError(f"{path} is not a .glb (binary glTF) file")
    off, js, binc = 12, None, b""
    while off < len(data):
        ln, typ = struct.unpack_from("<II", data, off)
        chunk = data[off + 8: off + 8 + ln]
        if typ == 0x4E4F534A:
            js = json.loads(chunk.decode("utf8"))
        elif typ == 0x004E4942:
            binc = chunk
        off += 8 + ln
    return js, binc


def _node_matrix(node):
    if "matrix" in node:
        return np.array(node["matrix"], float).reshape(4, 4).T
    t = node.get("translation", [0, 0, 0])
    qx, qy, qz, qw = node.get("rotation", [0, 0, 0, 1])
    sx, sy, sz = node.get("scale", [1, 1, 1])
    R = np.array([[1 - 2 * (qy * qy + qz * qz), 2 * (qx * qy - qz * qw), 2 * (qx * qz + qy * qw)],
                  [2 * (qx * qy + qz * qw), 1 - 2 * (qx * qx + qz * qz), 2 * (qy * qz - qx * qw)],
                  [2 * (qx * qz - qy * qw), 2 * (qy * qz + qx * qw), 1 - 2 * (qx * qx + qy * qy)]])
    M = np.eye(4)
    M[:3, :3] = R * np.array([sx, sy, sz])
    M[:3, 3] = t
    return M


def _walk(js, fn):
    nodes = js.get("nodes", [])

    def go(i, parent):
        n = nodes[i]
        W = parent @ _node_matrix(n)
        fn(n, W)
        for c in n.get("children", []):
            go(c, W)
    sc = js.get("scenes", [{}])[js.get("scene", 0)] if js.get("scenes") else {"nodes": list(range(len(nodes)))}
    for r in sc.get("nodes", []):
        go(r, np.eye(4))


def bounds(path):
    """World-space AABB from accessor min/max through the node graph (same method as PowerPoint/OfficeCLI)."""
    js, _ = _read_glb(path)
    acc, meshes = js.get("accessors", []), js.get("meshes", [])
    lo, hi = np.full(3, np.inf), np.full(3, -np.inf)

    def visit(n, W):
        nonlocal lo, hi
        if "mesh" not in n:
            return
        for p in meshes[n["mesh"]].get("primitives", []):
            a = acc[p["attributes"]["POSITION"]]
            if "min" not in a:
                continue
            mn, mx = a["min"], a["max"]
            for cx in (mn[0], mx[0]):
                for cy in (mn[1], mx[1]):
                    for cz in (mn[2], mx[2]):
                        v = W @ np.array([cx, cy, cz, 1.0])
                        lo = np.minimum(lo, v[:3])
                        hi = np.maximum(hi, v[:3])
    _walk(js, visit)
    if not np.isfinite(lo).all():
        return np.zeros(3), np.ones(3)
    return (lo + hi) / 2, hi - lo


_CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
_NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def _accessor(js, binc, i):
    a = js["accessors"][i]
    bv = js["bufferViews"][a["bufferView"]]
    dt = np.dtype(_CT[a["componentType"]])
    nc = _NC[a["type"]]
    start = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    stride = bv.get("byteStride", 0) or dt.itemsize * nc
    raw = np.frombuffer(binc, dtype=np.uint8, count=stride * (a["count"] - 1) + dt.itemsize * nc, offset=start)
    rows = np.lib.stride_tricks.as_strided(raw, shape=(a["count"], dt.itemsize * nc), strides=(stride, 1))
    return np.frombuffer(rows.copy().tobytes(), dtype=dt).reshape(a["count"], nc)


def mesh(path, max_tris=120000):
    """(vertices Nx3 world, faces Mx3, face colours Mx3 0..1). Draco-compressed files raise."""
    js, binc = _read_glb(path)
    if "KHR_draco_mesh_compression" in js.get("extensionsUsed", []):
        raise ValueError("draco-compressed glb (cannot read without draco); PowerPoint itself may still open it")
    mats = js.get("materials", [])
    V, F, C = [], [], []
    base = 0

    def visit(n, W):
        nonlocal base
        if "mesh" not in n:
            return
        for p in js["meshes"][n["mesh"]].get("primitives", []):
            if p.get("mode", 4) != 4 or "POSITION" not in p["attributes"]:
                continue
            pos = _accessor(js, binc, p["attributes"]["POSITION"]).astype(float)
            pos = (np.c_[pos, np.ones(len(pos))] @ W.T)[:, :3]
            idx = _accessor(js, binc, p["indices"]).reshape(-1, 3) if "indices" in p \
                else np.arange(len(pos)).reshape(-1, 3)
            col = (0.78, 0.78, 0.8)
            if "material" in p and p["material"] < len(mats):
                pbr = mats[p["material"]].get("pbrMetallicRoughness", {})
                f = pbr.get("baseColorFactor")
                if f:
                    col = tuple(f[:3])
                elif "baseColorTexture" in pbr:
                    col = _texture_mean(js, binc, pbr["baseColorTexture"]["index"]) or col
            V.append(pos)
            F.append(idx.astype(np.int64) + base)
            C.append(np.tile(col, (len(idx), 1)))
            base += len(pos)
    _walk(js, visit)
    if not V:
        raise ValueError("no triangle meshes found")
    V, F, C = np.vstack(V), np.vstack(F), np.vstack(C)
    if len(F) > max_tris:
        keep = np.linspace(0, len(F) - 1, max_tris).astype(int)
        F, C = F[keep], C[keep]
    return V, F, C


def _texture_mean(js, binc, tex_index):
    """Average colour of a base-colour texture (good enough for a flat-shaded preview)."""
    try:
        from PIL import Image
        img = js["images"][js["textures"][tex_index]["source"]]
        bv = js["bufferViews"][img["bufferView"]]
        raw = binc[bv.get("byteOffset", 0): bv.get("byteOffset", 0) + bv["byteLength"]]
        im = Image.open(io.BytesIO(raw)).convert("RGB").resize((16, 16))
        c = np.asarray(im, float).reshape(-1, 3).mean(0) / 255
        return tuple((c ** 2.2).tolist())                    # sRGB -> linear-ish, like baseColorFactor
    except Exception:
        return None


def _rot(rx, ry, rz):
    rx, ry, rz = (math.radians(a) for a in (rx, ry, rz))
    X = np.array([[1, 0, 0], [0, math.cos(rx), -math.sin(rx)], [0, math.sin(rx), math.cos(rx)]])
    Y = np.array([[math.cos(ry), 0, math.sin(ry)], [0, 1, 0], [-math.sin(ry), 0, math.cos(ry)]])
    Z = np.array([[math.cos(rz), -math.sin(rz), 0], [math.sin(rz), math.cos(rz), 0], [0, 0, 1]])
    return Z @ Y @ X


def render_preview(path, out_png, w=800, h=800, rotx=0, roty=0, rotz=0, light=(-0.45, 0.6, 0.65)):
    """Flat-shaded, transparent-background still of the model (fallback raster + LibreOffice previews)."""
    import cv2
    V, F, C = mesh(path)
    c, ext = bounds(path)
    V = (V - c) / max(ext.max(), 1e-9)
    V = V @ _rot(rotx, roty, rotz).T
    tri = V[F]
    nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    nl = np.linalg.norm(nrm, axis=1, keepdims=True)
    nrm = nrm / np.where(nl == 0, 1, nl)
    L = np.array(light) / np.linalg.norm(light)
    shade = 0.38 + 0.62 * np.abs(nrm @ L)                     # two-sided lambert + ambient
    col = np.clip((C ** (1 / 2.2)) * shade[:, None], 0, 1)
    # perspective: camera on +z looking at origin
    dist = 2.2
    z = tri[..., 2]
    k = 1.0 / (dist - z)
    sx = tri[..., 0] * k
    sy = tri[..., 1] * k
    span = max(np.ptp(sx), np.ptp(sy)) or 1
    s = 0.9 * min(w, h) / span
    px = (sx - (sx.max() + sx.min()) / 2) * s + w / 2
    py = h / 2 - (sy - (sy.max() + sy.min()) / 2) * s
    order = np.argsort(z.mean(1))                             # far -> near (painter's algorithm)
    img = np.zeros((h * 2, w * 2, 3), np.uint8)
    mask = np.zeros((h * 2, w * 2), np.uint8)
    pts = np.stack([px, py], -1) * 2
    for i in order:
        p = pts[i].astype(np.int32)
        cc = (col[i, ::-1] * 255).astype(int).tolist()
        cv2.fillConvexPoly(img, p, cc, lineType=cv2.LINE_AA)
        cv2.fillConvexPoly(mask, p, 255, lineType=cv2.LINE_AA)
    img = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA)
    mask = cv2.resize(mask, (w, h), interpolation=cv2.INTER_AREA)
    cv2.imwrite(out_png, np.dstack([img, mask]))
    return out_png


# ------------------------------------------------------------------------------------- PPTX writing
def _model_part(slide, glb_path):
    from pptx.opc.package import Part
    pkg = slide.part.package
    cache = getattr(pkg, "_slidereel_glb", None)
    if cache is None:
        cache = pkg._slidereel_glb = {}
    # one part per slide (PowerPoint duplicates the model per slide too; safest for morph)
    pn = pkg.next_partname("/ppt/media/model3d%d.glb")
    part = Part(pn, CT_GLB, pkg, open(glb_path, "rb").read())
    return slide.part.relate_to(part, RT_MODEL3D)


def add_model3d(slide, name, glb_path, x, y, w, h, rotx=0.0, roty=0.0, rotz=0.0, preview=True, fov=45):
    """Insert a .glb as a native PowerPoint 3D model (px coordinates on 1920×1080, degrees).
    Morph: same `name` on the next slide + different roty/rotx/rotz/frame = the camera orbits/zooms.
    Add the model FRESH on every slide (never copy a slide's XML that already holds it)."""
    from lxml import etree
    from morphkit import E, qn
    rid_model = _model_part(slide, glb_path)
    tmp = os.path.join(CACHE, "_prev")
    os.makedirs(tmp, exist_ok=True)
    png = os.path.join(tmp, f"{os.path.basename(glb_path)}_{int(rotx)}_{int(roty)}_{int(rotz)}.png")
    ok = False
    if preview:
        try:
            if not os.path.exists(png):
                render_preview(glb_path, png, 800, int(800 * h / max(w, 1)) or 800, rotx, roty, rotz)
            ok = True
        except Exception as ex:
            print(f"  model3d: preview not rendered ({ex}); using a neutral placeholder")
    if not ok:
        from PIL import Image
        Image.new("RGBA", (8, 8), (128, 128, 128, 0)).save(png)
    _, rid_img = slide.part.get_or_add_image_part(png)

    c, ext = bounds(glb_path)
    max_ext = float(ext.max()) or 1.0
    mpu = 1.0 / max_ext
    half = ext / 2
    norm = 1.0 / (2 * float(half.max() or 0.5))
    radius = norm * float(np.linalg.norm(half)) or 1.0
    fov60k = int(fov * 60000)
    cam_z = int(radius / math.sin(math.radians(fov) / 2) * 36000000)
    pre = (-c * mpu * 36000000).astype(np.int64)
    cx, cy = int(E(w)), int(E(h))
    sid = max([int(e.get("id")) for e in slide.shapes._spTree.iter(qn("p:cNvPr"))] + [1]) + 1
    guid = "{" + str(uuid.uuid4()).upper() + "}"
    a = lambda d: int(d * 60000)
    xml = f'''<mc:AlternateContent xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006">
 <mc:Choice xmlns:am3d="{AM3D}" Requires="am3d">
  <p:graphicFrame xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"
      xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
      xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
   <p:nvGraphicFramePr>
    <p:cNvPr id="{sid}" name="{name}"><a:extLst><a:ext uri="{{FF2B5EF4-FFF2-40B4-BE49-F238E27FC236}}">
     <a16:creationId xmlns:a16="http://schemas.microsoft.com/office/drawing/2014/main" id="{guid}"/></a:ext></a:extLst></p:cNvPr>
    <p:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/></p:cNvGraphicFramePr><p:nvPr/>
   </p:nvGraphicFramePr>
   <p:xfrm><a:off x="{int(E(x))}" y="{int(E(y))}"/><a:ext cx="{cx}" cy="{cy}"/></p:xfrm>
   <a:graphic><a:graphicData uri="{AM3D}">
    <am3d:model3d r:embed="{rid_model}">
     <am3d:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></am3d:spPr>
     <am3d:camera><am3d:pos x="0" y="0" z="{cam_z}"/><am3d:up dx="0" dy="36000000" dz="0"/><am3d:lookAt x="0" y="0" z="0"/>
      <am3d:perspective fov="{fov60k}"/></am3d:camera>
     <am3d:trans><am3d:meterPerModelUnit n="{int(mpu * 1000000)}" d="1000000"/>
      <am3d:preTrans dx="{pre[0]}" dy="{pre[1]}" dz="{pre[2]}"/>
      <am3d:scale><am3d:sx n="1000000" d="1000000"/><am3d:sy n="1000000" d="1000000"/><am3d:sz n="1000000" d="1000000"/></am3d:scale>
      <am3d:rot ax="{a(rotx)}" ay="{a(roty)}" az="{a(rotz)}"/><am3d:postTrans dx="0" dy="0" dz="0"/></am3d:trans>
     <am3d:raster rName="Office3DRenderer" rVer="16.0.8326"><am3d:blip r:embed="{rid_img}"/></am3d:raster>
     <am3d:objViewport viewportSz="{max(cx, cy)}"/>
     <am3d:ambientLight><am3d:clr><a:scrgbClr r="50000" g="50000" b="50000"/></am3d:clr><am3d:illuminance n="500000" d="1000000"/></am3d:ambientLight>
     <am3d:ptLight rad="0"><am3d:clr><a:scrgbClr r="100000" g="75000" b="50000"/></am3d:clr><am3d:intensity n="9765625" d="1000000"/><am3d:pos x="21959998" y="70920001" z="16344003"/></am3d:ptLight>
     <am3d:ptLight rad="0"><am3d:clr><a:scrgbClr r="40000" g="60000" b="95000"/></am3d:clr><am3d:intensity n="12250000" d="1000000"/><am3d:pos x="-37964106" y="51130435" z="57631972"/></am3d:ptLight>
     <am3d:ptLight rad="0"><am3d:clr><a:scrgbClr r="86837" g="72700" b="100000"/></am3d:clr><am3d:intensity n="3125000" d="1000000"/><am3d:pos x="-37739122" y="58056624" z="-34769649"/></am3d:ptLight>
    </am3d:model3d>
   </a:graphicData></a:graphic>
  </p:graphicFrame>
 </mc:Choice>
 <mc:Fallback>
  <p:pic xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"
      xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
      xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
   <p:nvPicPr><p:cNvPr id="{sid}" name="{name}"/><p:cNvPicPr><a:picLocks noGrp="1" noRot="1" noChangeAspect="1"/></p:cNvPicPr><p:nvPr/></p:nvPicPr>
   <p:blipFill><a:blip r:embed="{rid_img}"/><a:stretch><a:fillRect/></a:stretch></p:blipFill>
   <p:spPr><a:xfrm><a:off x="{int(E(x))}" y="{int(E(y))}"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr>
  </p:pic>
 </mc:Fallback>
</mc:AlternateContent>'''
    el = etree.fromstring(xml)
    slide.shapes._spTree.append(el)
    return el


def fetch_sample(name, verbose=True):
    """Download a Khronos glTF sample model (cached). Returns the local .glb path."""
    import urllib.request
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, f"{name}.glb")
    if not os.path.exists(p):
        req = urllib.request.Request(KHRONOS.format(n=name), headers={"User-Agent": "slidereel"})
        data = urllib.request.urlopen(req, timeout=120).read()
        open(p, "wb").write(data)
        if verbose:
            print(f"  model {name}: {len(data) / 1e6:.1f} MB ← Khronos glTF-Sample-Assets ({SAMPLES.get(name, ('', 'check licence'))[1]})")
    return p


def info(path):
    js, binc = _read_glb(path)
    c, ext = bounds(path)
    try:
        V, F, C = mesh(path, max_tris=10 ** 9)
        tris = len(F)
    except Exception as ex:
        tris = f"? ({ex})"
    return {"file": os.path.basename(path), "MB": round(os.path.getsize(path) / 1e6, 2), "triangles": tris,
            "extent": [round(float(v), 3) for v in ext], "textures": len(js.get("images", [])),
            "draco": "KHR_draco_mesh_compression" in js.get("extensionsUsed", []),
            "animations": len(js.get("animations", []))}


if __name__ == "__main__":
    for _s in (sys.stdout, sys.stderr):
        if hasattr(_s, "reconfigure"):
            _s.reconfigure(errors="replace")
    a = sys.argv[1:]
    if not a or a[0] == "samples":
        for k, (d, lic) in SAMPLES.items():
            print(f"{k:<18} {d:<32} {lic}")
    elif a[0] == "fetch":
        for n in a[1:]:
            print(fetch_sample(n))
    elif a[0] == "info":
        print(json.dumps(info(a[1]), indent=1))
    elif a[0] == "preview":
        kw = {k[2:]: float(v) for k, v in zip(a[3::2], a[4::2])}
        print(render_preview(a[1], a[2], **kw))

"""3D models: a tiny cube .glb is generated here, so this runs offline."""
import json
import struct

import numpy as np


def make_cube_glb(path):
    v = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], np.float32)
    f = np.array([[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1],
                  [2, 3, 7], [2, 7, 6], [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]], np.uint16)
    vb, ib = v.tobytes(), f.tobytes()
    ib += b"\0" * (-len(ib) % 4)
    binc = vb + ib
    js = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0}],
          "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "indices": 1, "material": 0}]}],
          "materials": [{"pbrMetallicRoughness": {"baseColorFactor": [0.9, 0.4, 0.2, 1]}}],
          "buffers": [{"byteLength": len(binc)}],
          "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": len(vb)},
                          {"buffer": 0, "byteOffset": len(vb), "byteLength": f.nbytes}],
          "accessors": [{"bufferView": 0, "componentType": 5126, "count": 8, "type": "VEC3",
                         "min": [-1, -1, -1], "max": [1, 1, 1]},
                        {"bufferView": 1, "componentType": 5123, "count": 36, "type": "SCALAR"}]}
    jb = json.dumps(js).encode()
    jb += b" " * (-len(jb) % 4)
    data = struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(jb) + 8 + len(binc))
    data += struct.pack("<II", len(jb), 0x4E4F534A) + jb + struct.pack("<II", len(binc), 0x004E4942) + binc
    open(path, "wb").write(data)
    return path


def test_bounds_and_preview(workdir):
    import model3d
    glb = make_cube_glb(str(workdir / "cube.glb"))
    c, ext = model3d.bounds(glb)
    assert np.allclose(c, 0) and np.allclose(ext, 2)
    png = model3d.render_preview(glb, str(workdir / "cube.png"), 200, 200, rotx=20, roty=30)
    from PIL import Image
    im = Image.open(png)
    assert im.mode == "RGBA" and im.getextrema()[3][1] == 255


def test_model_orbit_kit(workdir):
    from helpers import build, check
    glb = make_cube_glb(str(workdir / "cube.glb"))
    plan = {"theme": {"base": "noir"}, "ambient": "orbit", "scenes": [{"kit": "model-orbit", "data": {
        "model": glb, "title": "Cube", "shots": [{"title": "A", "body": "a"}, {"title": "B", "body": "b"},
                                                 {"title": "C", "body": "c"}]}}]}
    out = str(workdir / "m.pptx")
    build(plan, out)
    errors, warns, text = check(out, expect=4)
    assert errors == 0 and "3D" not in text, text
    from pptx import Presentation
    assert len(Presentation(out).slides) == 4

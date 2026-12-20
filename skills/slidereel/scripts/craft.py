"""
craft.py — small helpers that give flat shapes MATERIAL: light, depth, contact shadow.

(Gradient-with-transparency renders smoothly in PowerPoint; LibreOffice previews flatten it, so judge
softness by the PowerPoint look, not the preview.)

A deck looks "designed" (not "drawn") when the hero object has a light source, a ground and some
atmosphere. These helpers only compose morphkit primitives, so everything stays editable and
Morph-able. Each helper creates several shapes named  `<name>`, `<name>.hl`, `<name>.sh` ... — use
the SAME call on every keyframe (same names, same order) and only change the arguments.

    from craft import lit_sphere, slab, light_pool, floor_shadow, atmosphere, rim_line
"""
from __future__ import annotations
from morphkit import add_shape, mix


def light_pool(s, name, cx, cy, r, color, alpha=0.30):
    """A pool of light/colour behind the hero (radial, fades to nothing). Put it first in z-order."""
    return add_shape(s, name, "circle", cx - r, cy - r, 2 * r, 2 * r,
                     fill={"radial": True, "stops": [(0, color, alpha), (1, color, 0)]})


def floor_shadow(s, name, cx, y, w, h=None, alpha=0.45, color="#000000"):
    """Soft contact shadow under an object that 'stands' on something."""
    h = h or w * 0.12
    return add_shape(s, name, "circle", cx - w / 2, y - h / 2, w, h,
                     fill={"radial": True, "stops": [(0, color, alpha), (1, color, 0)]})


def lit_sphere(s, name, cx, cy, r, color, T, light=(-0.35, -0.4), shadow=True):
    """Sphere with a light direction: dark core, bright specular, optional ground shadow."""
    dark = mix(color, "#000000", 0.55)
    bright = mix(color, "#FFFFFF", 0.55)
    if shadow:
        floor_shadow(s, name + ".sh", cx, cy + r * 1.05, r * 1.6, alpha=0.40)
    add_shape(s, name, "circle", cx - r, cy - r, 2 * r, 2 * r,
              fill={"radial": True, "stops": [(0, bright), (0.45, color), (1, dark)]})
    hr = r * 0.9
    add_shape(s, name + ".hl", "circle", cx + light[0] * r - hr / 2, cy + light[1] * r - hr / 2, hr, hr,
              fill={"radial": True, "stops": [(0, "#FFFFFF", 0.65), (1, "#FFFFFF", 0)]})


def slab(s, name, x, y, w, h, color, T, radius=28, shadow=(60, 26, 0.45), top_light=True):
    """A card/panel that is LIT from above: vertical gradient, top-edge highlight, lifted shadow."""
    lite = mix(color, "#FFFFFF", 0.07 if T["dark"] else 0.5)
    add_shape(s, name, "round", x, y, w, h, radius=radius,
              fill={"linear": 90, "stops": [(0, lite), (1, color)]},
              line=(T["line"], 1, 0.10), shadow=shadow)
    if top_light:
        add_shape(s, name + ".hl", "rect", x + radius, y + 1, max(1, w - 2 * radius), 2,
                  fill={"linear": 0, "stops": [(0, "#FFFFFF", 0), (0.5, "#FFFFFF", 0.35), (1, "#FFFFFF", 0)]})


def rim_line(s, name, x, y, w, color, alpha=0.9, glow_px=18):
    """A thin lit edge (a filament, a horizon, a laser line). One glow, accent colour, small."""
    return add_shape(s, name, "rect", x, y, w, 3, fill=(color, alpha), glow=(color, glow_px, 0.28))


def atmosphere(s, name, y, h, T, alpha=0.85, from_bottom=True):
    """Fog band that fades the canvas colour in — pushes what is behind it further away.
    Use between parallax layers: back layers under it, front layers over it."""
    stops = [(0, T["bg"], 0), (1, T["bg"], alpha)] if from_bottom else [(0, T["bg"], alpha), (1, T["bg"], 0)]
    return add_shape(s, name, "rect", 0, y, 1920, h, fill={"linear": 90, "stops": stops})

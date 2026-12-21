"""Photo-vs-CAD comparison: matplotlib renders of the current assembly next to reference photos.

    uv run python render_compare.py

Renders (no VTK needed, shaded triangles in mplot3d):
- out/render_assembly_door.png  tray + well block, camera roughly matching IMG_8418 (from the door)
- out/render_block_bottom.png    block bottom (mount) face, matching IMG_8416
and composes reference/well_block/compare_IMG_8418_8416_vs_cad.png.

The cameras are matched by eye, not solved from the photos: good for spotting missing or
misplaced features, not for millimetre checks.
"""
from __future__ import annotations

import datetime
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from build123d import Pos, Rot  # noqa: E402
from mpl_toolkits.mplot3d.art3d import Poly3DCollection  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

import assembly  # noqa: E402
from parts import well_block as wb  # noqa: E402

HERE = Path(__file__).parent
OUT = HERE / "out"
REF = HERE / "reference" / "well_block"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

COLORS = {"tray": "#5b3a5e", "well_block_al": "#c8c8c8", "well_block_bracket": "#222222",
          "cuvette": "#cfe8ff", "beam_excitation": "#2060ff", "beam_emission": "#20b040"}


def _triangles(part, tol: float = 0.1, angular: float = 0.3) -> np.ndarray:
    verts, tris = part.tessellate(tol, angular)
    v = np.array([[q.X, q.Y, q.Z] for q in verts])
    return v[np.array(tris)]


def _add_shaded(ax, tris: np.ndarray, color: str, light: np.ndarray, alpha: float = 1.0) -> None:
    n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    s = 0.45 + 0.55 * np.abs(n @ light)
    base = np.array(matplotlib.colors.to_rgb(color))
    fc = np.clip(base[None] * s[:, None] + 0.08 * s[:, None], 0, 1)
    rgba = np.c_[fc, np.full(len(fc), alpha)]
    # edges in the face colour hide the anti-aliasing seams between triangles
    ax.add_collection3d(Poly3DCollection(tris, facecolors=rgba, edgecolors=rgba, linewidths=0.4))


def render_assembly(out: Path, variant: str = "block", elev: float = 58, azim: float = -90,
                    focal_length: float = 0.45, skip=("beam_excitation", "beam_emission", "cuvette"),
                    xlim=(-80, 80), ylim=(-5, 80), zlim=(-35, 55)) -> None:
    """Perspective render of assembly.build(variant); default camera ~ IMG_8418."""
    fig = plt.figure(figsize=(8, 6), dpi=150)
    ax = fig.add_subplot(projection="3d", proj_type="persp", focal_length=focal_length)
    light = np.array([0.3, -0.5, 1.0]); light /= np.linalg.norm(light)
    for name, p in assembly.build(variant).items():
        if name in skip:
            continue
        _add_shaded(ax, _triangles(p), COLORS.get(name, "#808080"), light,
                    alpha=0.35 if name == "cuvette" else 1.0)
    ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.set_zlim(*zlim)
    ax.set_box_aspect((xlim[1] - xlim[0], ylim[1] - ylim[0], zlim[1] - zlim[0]))
    ax.view_init(elev=elev, azim=azim); ax.set_axis_off()
    fig.subplots_adjust(0, 0, 1, 1); fig.savefig(out, facecolor="white"); plt.close(fig)


def render_block_bottom(out: Path, rot: float = 45) -> None:
    """Orthographic view from below of the well block; rot=45 puts the Al corner up, as in IMG_8416."""
    fig = plt.figure(figsize=(6, 6), dpi=150)
    ax = fig.add_subplot(projection="3d", proj_type="ortho")
    light = np.array([0.3, -0.4, -1.0]); light /= np.linalg.norm(light)
    r = Rot(0, 0, rot)
    for name, p in wb.build().items():
        _add_shaded(ax, _triangles(r * p, 0.05, 0.2), COLORS.get(name, "#222222"), light)
    # the blind holes are edge-on from below: draw them as dark discs just under the face
    th = np.linspace(0, 2 * np.pi, 60)
    for hx, hy in wb.MOUNT_HOLES:
        q = (r * Pos(hx, hy, 0)).position
        ring = [np.c_[q.X + 1.65 * np.cos(th), q.Y + 1.65 * np.sin(th), np.full(60, -0.2)]]
        ax.add_collection3d(Poly3DCollection(ring, facecolors="#3a3a3a", edgecolors="#111", linewidths=0.8))
    c = (r * Pos(wb.AL_X / 2, wb.AL_Y / 2, 0)).position
    ax.set_xlim(c.X - 22, c.X + 22); ax.set_ylim(c.Y - 22, c.Y + 22); ax.set_zlim(-1, 50)
    ax.set_box_aspect((44, 44, 51))
    ax.view_init(elev=-90, azim=-90); ax.set_axis_off()
    fig.subplots_adjust(0, 0, 1, 1); fig.savefig(out, facecolor="white"); plt.close(fig)


def compose(rows, out: Path, title: str, panel_h: int = 620) -> None:
    """rows: (photo, render, photo caption, render caption); images are PIL, already cropped."""
    font, small = ImageFont.truetype(FONT, 26), ImageFont.truetype(FONT, 19)
    fit = lambda im: im.resize((round(im.width * panel_h / im.height), panel_h), Image.LANCZOS)  # noqa: E731
    panels = [(fit(a), fit(b), ca, cb) for a, b, ca, cb in rows]
    pad, cap = 24, 70
    width = max(a.width + b.width for a, b, *_ in panels) + 3 * pad
    height = len(panels) * (panel_h + cap) + pad * (len(panels) + 1) + 50
    img = Image.new("RGB", (width, height), "white")
    d = ImageDraw.Draw(img)
    d.text((pad, 14), title, font=font, fill="black")
    y = 50 + pad
    for a, b, ca, cb in panels:
        x0 = (width - (a.width + b.width + pad)) // 2
        xb = x0 + a.width + pad
        img.paste(a, (x0, y)); img.paste(b, (xb, y))
        d.rectangle((xb, y, xb + b.width - 1, y + panel_h - 1), outline="#bbb")
        d.text((x0, y + panel_h + 10), ca, font=small, fill="#333")
        d.text((xb, y + panel_h + 10), cb, font=small, fill="#333")
        y += panel_h + cap + pad
    img.save(out)


def main() -> None:
    OUT.mkdir(exist_ok=True)
    door, bottom = OUT / "render_assembly_door.png", OUT / "render_block_bottom.png"
    render_assembly(door)
    render_block_bottom(bottom)
    # crop boxes are in pixels of the 1600 x 1200 reference JPGs and the 150-dpi renders
    rows = [
        (Image.open(REF / "IMG_8418.jpg").crop((290, 300, 1530, 1080)),
         Image.open(door).crop((215, 170, 1005, 720)),
         "Photo IMG_8418: tray + Al well block installed, seen from the door",
         "CAD (assembly.build('block')), similar camera; cuvette hidden"),
        (Image.open(REF / "IMG_8416.jpg").crop((180, 480, 1100, 1180)),
         Image.open(bottom).crop((170, 170, 750, 750)),
         "Photo IMG_8416: block bottom (mount) face, ruler in plane",
         "CAD: block bottom face, M4 holes at 20 C-C, bracket in black"),
    ]
    target = REF / "compare_IMG_8418_8416_vs_cad.png"
    compose(rows, target, f"LS 55 sample compartment: photo vs CAD render ({datetime.date.today()})")
    print(target)


if __name__ == "__main__":
    main()

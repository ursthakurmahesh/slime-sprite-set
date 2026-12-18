"""Build the slime sprite set: idle squash-and-stretch and a hop cycle.

Everything is drawn procedurally so the set is reproducible: run this file and
the frames, strips, manifest and comparison image are rebuilt from scratch.
"""
import json
import math
import os
from PIL import Image, ImageChops, ImageDraw, ImageFilter

FRAME = 128          # final frame size, px
SS = 4               # supersampling factor
BASE_COLOR = (34, 34, 44)      # body, matches the reference's near-black
DEEP_COLOR = (10, 10, 15)
RIM_COLOR = (58, 60, 74)
EYE_COLOR = (245, 245, 248)

OUT = os.path.dirname(os.path.abspath(__file__))


def body_mask(w, h, cx, baseline, size):
    """Wide, low blob measured from the original: about 1.85 wide to 1 tall,
    widest just below the middle, closing under itself at the ground."""
    img = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(img)
    steps = max(int(h), 2)
    a = w / 2
    for i in range(steps):
        t = i / max(steps - 1, 1)          # 0 at the top, 1 at the ground
        y = baseline - h + i
        if t <= 0.62:
            half = a * math.sin(math.pi / 2 * (t / 0.62)) ** 0.55
        else:
            u = (t - 0.62) / 0.38
            half = a * max(0.0, 1 - u ** 2.2) ** 0.45
        d.line([(cx - half, y), (cx + half, y)], fill=255)
    return img


def shade(mask, w, h, cx, baseline, size):
    """Vertical gradient body plus a specular highlight and a soft rim light."""
    body = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    grad = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    top = int(baseline - h)
    for y in range(max(top, 0), int(baseline) + 1):
        f = (y - top) / max(h, 1)
        c = tuple(int(BASE_COLOR[i] + (DEEP_COLOR[i] - BASE_COLOR[i]) * f) for i in range(3))
        gd.line([(0, y), (size, y)], fill=c + (255,))
    body.paste(grad, (0, 0), mask)

    # rim light along the upper right edge
    rim = mask.filter(ImageFilter.GaussianBlur(size * 0.004))
    rim_layer = Image.new("RGBA", (size, size), RIM_COLOR + (0,))
    shifted = Image.new("L", (size, size), 0)
    shifted.paste(rim, (int(-w * 0.035), int(h * 0.03)))
    edge = Image.eval(rim, lambda v: 0 if v > 200 else 255)
    edge = edge.filter(ImageFilter.GaussianBlur(size * 0.006))
    edge = Image.composite(edge, Image.new("L", (size, size), 0), shifted)
    body.paste(rim_layer, (0, 0), edge)

    # specular highlight, upper left
    hl = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hl)
    hx = cx - w * 0.22
    hy = baseline - h * 0.74
    hd.ellipse(
        [hx - w * 0.15, hy - h * 0.09, hx + w * 0.15, hy + h * 0.09],
        fill=(255, 255, 255, 52),
    )
    hl = hl.filter(ImageFilter.GaussianBlur(size * 0.012))
    body = Image.alpha_composite(body, Image.composite(hl, Image.new("RGBA", (size, size), (0, 0, 0, 0)), mask))
    return body


def eye_layer(cx, baseline, w, h, size):
    """Two tapered crescents: thick and rounded at the outer end, sharp at the
    inner end, with the inner tips low and close together. That tilt is what
    reads as angry at small sizes."""
    eyes = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    length = w * 0.165
    thick = h * 0.22
    gap = w * 0.075           # centre to the inner tip
    cy = baseline - h * 0.56
    steps = 24
    for sign in (-1, 1):
        outer = (cx + sign * (gap + length), cy - thick * 0.42)
        inner = (cx + sign * gap, cy + thick * 0.30)
        top_pts, bottom_pts = [], []
        for i in range(steps + 1):
            u = i / steps
            x = outer[0] + (inner[0] - outer[0]) * u
            y = outer[1] + (inner[1] - outer[1]) * u
            t = thick * (1 - u) ** 0.85
            bulge = thick * 0.06 * math.sin(math.pi * min(u * 2.2, 1.0))
            top_pts.append((x, y - t / 2 - bulge))
            bottom_pts.append((x, y + t / 2))
        layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        ImageDraw.Draw(layer).polygon(top_pts + bottom_pts[::-1], fill=EYE_COLOR + (255,))
        eyes = Image.alpha_composite(eyes, layer)
    return eyes.filter(ImageFilter.GaussianBlur(size * 0.0018))


def frame(w_scale, h_scale, y_offset, size=FRAME * SS):
    base_w = size * 0.68 * w_scale
    base_h = base_w / 1.85 * h_scale
    cx = size / 2
    baseline = size * 0.88 - y_offset * size
    mask = body_mask(base_w, base_h, cx, baseline, size)

    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))

    img = shade(mask, base_w, base_h, cx, baseline, size)
    img = Image.alpha_composite(img, eye_layer(cx, baseline, base_w, base_h, size))
    # clip to the silhouette so the rim light and gradient cannot bleed past the
    # alpha edge as pale speckles
    img.putalpha(ImageChops.multiply(img.getchannel("A"), mask))
    canvas = Image.alpha_composite(canvas, img)
    return canvas.resize((FRAME, FRAME), Image.LANCZOS)


def idle_frames():
    """8 frames, one full breathe: squash, stretch, settle."""
    frames = []
    for i in range(8):
        phase = i / 8 * 2 * math.pi
        squash = math.sin(phase)
        w_scale = 1 + 0.06 * squash
        h_scale = 1 - 0.07 * squash
        frames.append(frame(w_scale, h_scale, 0))
    return frames


def hop_frames():
    """8 frames: crouch, launch, air, fall, land, recover."""
    plan = [
        (1.12, 0.86, 0.00),   # crouch
        (0.94, 1.10, 0.02),   # launch
        (0.92, 1.14, 0.14),   # rising
        (1.00, 1.00, 0.22),   # apex
        (0.92, 1.14, 0.14),   # falling
        (0.96, 1.06, 0.02),   # touchdown
        (1.16, 0.82, 0.00),   # land squash
        (1.02, 0.98, 0.00),   # recover
    ]
    return [frame(w, h, y) for w, h, y in plan]


def strip(frames, path):
    sheet = Image.new("RGBA", (FRAME * len(frames), FRAME), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        sheet.paste(f, (i * FRAME, 0))
    sheet.save(path)
    return sheet


def shadow_frame(w_scale, size=FRAME * SS):
    """Optional ground shadow, kept out of the character frames so an engine can
    draw its own instead of having one baked in."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    w = size * 0.68 * w_scale * 1.04
    baseline = size * 0.88
    ImageDraw.Draw(img).ellipse(
        [size / 2 - w / 2, baseline - size * 0.045, size / 2 + w / 2, baseline + size * 0.06],
        fill=(0, 0, 0, 70),
    )
    img = img.filter(ImageFilter.GaussianBlur(size * 0.02))
    return img.resize((FRAME, FRAME), Image.LANCZOS)


def main():
    os.makedirs(os.path.join(OUT, "frames"), exist_ok=True)
    idle = idle_frames()
    hop = hop_frames()

    for name, frames in (("idle", idle), ("hop", hop)):
        for i, f in enumerate(frames):
            f.save(os.path.join(OUT, "frames", f"{name}_{i:02d}.png"))
        strip(frames, os.path.join(OUT, f"{name}_strip.png"))
        frames[0].save(
            os.path.join(OUT, f"{name}.gif"),
            save_all=True,
            append_images=frames[1:],
            duration=110 if name == "idle" else 90,
            loop=0,
            disposal=2,
        )

    strip([shadow_frame(w) for w in (1.12, 1.0, 0.98, 1.0, 1.0, 1.02, 1.16, 1.02)],
          os.path.join(OUT, "shadow_strip.png"))

    manifest = {
        "character": "slime",
        "frame_size": [FRAME, FRAME],
        "pivot": "bottom-center",
        "pivot_px": [FRAME // 2, int(FRAME * 0.88)],
        "animations": {
            "idle": {
                "strip": "idle_strip.png",
                "frames": len(idle),
                "fps": 9,
                "loop": True,
                "frame_order": "left to right",
                "notes": "breathing squash and stretch, no vertical travel",
            },
            "hop": {
                "strip": "hop_strip.png",
                "frames": len(hop),
                "fps": 11,
                "loop": True,
                "frame_order": "left to right",
                "notes": "crouch, launch, apex, fall, land, recover; vertical travel is baked into the frames, so play it in place",
            },
        },
        "palette": {
            "body": "#%02x%02x%02x" % BASE_COLOR,
            "body_deep": "#%02x%02x%02x" % DEEP_COLOR,
            "rim": "#%02x%02x%02x" % RIM_COLOR,
            "eyes": "#%02x%02x%02x" % EYE_COLOR,
        },
    }
    with open(os.path.join(OUT, "manifest.json"), "w") as fh:
        json.dump(manifest, fh, indent=2)

    # side-by-side against the original character
    ref = Image.open("/downloads/assign/slime_reference.jpg").convert("RGBA")
    ref_crop = ref.crop((100, 330, 320, 470)).resize((FRAME * 2, FRAME), Image.LANCZOS)
    comp = Image.new("RGBA", (FRAME * 2 + FRAME * 2, FRAME + 28), (255, 255, 255, 255))
    comp.paste(ref_crop, (0, 28))
    comp.paste(idle[0], (FRAME * 2, 28))
    d = ImageDraw.Draw(comp)
    d.text((8, 8), "original (game screenshot)", fill=(20, 20, 20))
    d.text((FRAME * 2 + 8, 8), "refined, idle frame 0", fill=(20, 20, 20))
    comp.convert("RGB").save(os.path.join(OUT, "comparison.png"))
    print("built", len(idle), "idle frames and", len(hop), "hop frames")


if __name__ == "__main__":
    main()

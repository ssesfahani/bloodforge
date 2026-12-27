#!/usr/bin/env python3
"""Build the 26.0s Bloodshot JSON project with REAL recordings and a SEAMLESS ZERO-CUT dramatic zoom."""
import json
from pathlib import Path

W, H = 1920, 1080
FPS = 60
TOTAL_FRAMES = 1560  # 26.0s

# Palette (inspired by assets/bloodforge-logo.png)
BG_DARK = "#08080B"
SURFACE = "#121218"
SURFACE_HI = "#1B1417"
CRIMSON = "#E53232"
CRIMSON_BRIGHT = "#FF4D4D"
CRIMSON_DEEP = "#5C0E14"
PILL_TEXT = "#FFE4E6"
TEXT_WHITE = "#F8FAFC"
TEXT_MUTED = "#A1A1AA"
TEXT_DIM = "#686875"
GREEN_OK = "#22C55E"
BLOAT_BAR = "#4B4B57"
BLOAT_ACCENT = "#D97706"

EASE_OUT = [0.16, 1.0, 0.3, 1.0]
EASE_IN = [0.55, 0.0, 0.95, 0.45]
EASE_IN_OUT = [0.65, 0.0, 0.35, 1.0]
EASE_ZOOM = [0.38, 0.0, 0.22, 1.0]  # Slow dramatic start, smooth push, silky settle!


def even(n: float) -> int:
    v = int(round(n))
    return v - (v % 2)


def rect(x: float, y: float, w: float, h: float) -> list[int]:
    return [even(x), even(y), max(2, even(w)), max(2, even(h))]


def fade_transform(dur: int, fade_in: int = 12, fade_out: int = 12,
                   ty_in: float = 0.0, ty_out: float = 0.0,
                   tx_in: float = 0.0, scale_in: float | None = None,
                   delay: int = 0) -> dict:
    t: dict = {}
    fi_start = delay
    fi_end = delay + max(1, fade_in)
    fo_start = max(fi_end + 1, dur - fade_out)
    fo_end = dur

    op_keys = []
    if fi_start > 0:
        op_keys.append({"at": 0, "value": 0.0, "ease": "hold"})
    op_keys.append({"at": fi_start, "value": 0.0, "ease": "bezier", "bezier": EASE_OUT})
    op_keys.append({"at": fi_end, "value": 1.0, "ease": "hold"})
    if fade_out > 0 and fo_start < fo_end:
        op_keys.append({"at": fo_start, "value": 1.0, "ease": "smooth"})
        op_keys.append({"at": fo_end, "value": 0.0})
    t["opacity"] = op_keys

    if ty_in != 0.0 or ty_out != 0.0:
        ty_keys = []
        if fi_start > 0:
            ty_keys.append({"at": 0, "value": ty_in, "ease": "hold"})
        ty_keys.append({"at": fi_start, "value": ty_in, "ease": "bezier", "bezier": EASE_OUT})
        ty_keys.append({"at": min(fo_start, fi_end + 6), "value": 0.0, "ease": "hold"})
        if ty_out != 0.0 and fo_start < fo_end:
            ty_keys.append({"at": fo_start, "value": 0.0, "ease": "smooth"})
            ty_keys.append({"at": fo_end, "value": ty_out})
        t["ty"] = ty_keys

    if tx_in != 0.0:
        tx_keys = []
        if fi_start > 0:
            tx_keys.append({"at": 0, "value": tx_in, "ease": "hold"})
        tx_keys.append({"at": fi_start, "value": tx_in, "ease": "bezier", "bezier": EASE_OUT})
        tx_keys.append({"at": fi_end + 6, "value": 0.0})
        t["tx"] = tx_keys

    if scale_in is not None:
        sk = []
        if fi_start > 0:
            sk.append({"at": 0, "value": scale_in, "ease": "hold"})
        sk.append({"at": fi_start, "value": scale_in, "ease": "bezier", "bezier": EASE_OUT})
        sk.append({"at": fi_end + 8, "value": 1.0})
        t["scale_x"] = sk
        t["scale_y"] = [dict(k) for k in sk]

    return t


def cam_zoom_transform(clip_at: int, dur: int,
                       fade_in: int = 10, fade_out_start: int | None = None,
                       fade_out_end: int | None = None,
                       target_opacity: float = 1.0,
                       dim_start: int | None = None, dim_end: int | None = None,
                       dim_opacity: float = 1.0) -> dict:
    """Shared camera push-in transform anchored at CurseForge ad sidebar center (806, 482).
    Global zoom runs f500 -> f670: scale 1.0 -> 2.0, tx 0 -> +154, ty 0 -> +58.
    """
    zs = 500 - clip_at
    ze = 670 - clip_at
    t: dict = {
        "anchor_x": 806,
        "anchor_y": 482,
        "scale_x": [
            {"at": zs, "value": 1.0, "ease": "bezier", "bezier": EASE_ZOOM},
            {"at": ze, "value": 2.0},
        ],
        "scale_y": [
            {"at": zs, "value": 1.0, "ease": "bezier", "bezier": EASE_ZOOM},
            {"at": ze, "value": 2.0},
        ],
        "tx": [
            {"at": zs, "value": 0.0, "ease": "bezier", "bezier": EASE_ZOOM},
            {"at": ze, "value": 154.0},
        ],
        "ty": [
            {"at": zs, "value": 0.0, "ease": "bezier", "bezier": EASE_ZOOM},
            {"at": ze, "value": 58.0},
        ],
    }

    op: list[dict] = []
    if fade_in > 0:
        op.append({"at": 0, "value": 0.0, "ease": "bezier", "bezier": EASE_OUT})
        op.append({"at": fade_in, "value": target_opacity, "ease": "hold"})
    else:
        op.append({"at": 0, "value": target_opacity, "ease": "hold"})

    if dim_start is not None and dim_end is not None:
        ds = dim_start - clip_at
        de = dim_end - clip_at
        op.append({"at": ds, "value": target_opacity, "ease": "smooth"})
        op.append({"at": de, "value": dim_opacity, "ease": "hold"})
        cur_op = dim_opacity
    else:
        cur_op = target_opacity

    if fade_out_start is not None and fade_out_end is not None:
        fos = fade_out_start - clip_at
        foe = fade_out_end - clip_at
        op.append({"at": fos, "value": cur_op, "ease": "smooth"})
        op.append({"at": foe, "value": 0.0})

    t["opacity"] = op
    return t


class Builder:
    def __init__(self) -> None:
        self.media: dict[str, object] = {
            "logo": "../assets/bloodforge-logo.png",
            "audio": "soundtrack.wav",
            "cf_boot": "footage/prepared/cf_boot.mp4",
            "bf_boot": "footage/prepared/bf_boot.mp4",
            "cf_left_addons": "footage/prepared/cf_left_addons.png",
            "cf_ad_full": "footage/prepared/cf_ad_full.png",
        }
        for i in range(12):
            self.media[f"ad_shard_{i:02d}"] = f"footage/prepared/shards/shard_{i:02d}.png"
        self.clips: list[dict] = []
        self._id = 0
        self._track_cursor = 10

    def uid(self, prefix: str) -> str:
        self._id += 1
        return f"{prefix}_{self._id}"

    def next_track(self) -> int:
        self._track_cursor += 1
        return self._track_cursor

    def reset_tracks(self, base: int = 10) -> None:
        self._track_cursor = base

    def add_gen(self, gen_id: str, spec: dict) -> str:
        self.media[gen_id] = spec
        return gen_id

    def add_clip(self, clip_id: str, track: int, src: str, at: int, duration: int, **kwargs) -> None:
        c = {
            "id": clip_id,
            "track": track,
            "src": src,
            "at": at,
            "in": 0,
            "duration": duration,
        }
        c.update(kwargs)
        self.clips.append(c)

    def text(self, track: int, at: int, dur: int, text: str, box: list[int],
             size: int = 64, color: str = TEXT_WHITE, weight: str = "bold",
             align: str = "left", font: str | None = None,
             tracking_em: float = 0.0, animator: dict | None = None,
             transform: dict | None = None, effects: list | None = None) -> None:
        mid = self.uid("txt")
        spec: dict = {
            "type": "text",
            "text": text,
            "size": size,
            "color": color,
            "align": align,
        }
        if font:
            spec["font"] = font
        else:
            spec["weight"] = weight
        if tracking_em != 0.0:
            spec["tracking_em"] = tracking_em
        if animator:
            spec["animator"] = animator
        self.add_gen(mid, spec)
        kw: dict = {"rect": box}
        if transform:
            kw["transform"] = transform
        if effects:
            kw["effects"] = effects
        self.add_clip(self.uid("c_txt"), track, mid, at, dur, **kw)

    def solid(self, track: int, at: int, dur: int, box: list[int],
              color: str, radius: int = 0, alpha: float = 1.0,
              transform: dict | None = None, effects: list | None = None,
              blend: str | None = None) -> None:
        mid = self.uid("sol")
        spec: dict = {"type": "solid", "color": color, "alpha": alpha}
        if radius > 0:
            spec["radius"] = radius
        self.add_gen(mid, spec)
        kw: dict = {"rect": box}
        if transform:
            kw["transform"] = transform
        if effects:
            kw["effects"] = effects
        if blend:
            kw["blend"] = blend
        self.add_clip(self.uid("c_sol"), track, mid, at, dur, **kw)

    def path(self, track: int, at: int, dur: int, box: list[int],
             viewbox: list[int], commands: list, stroke: str, stroke_width: float,
             trim_end=None, trim_start=None, fill: str | None = None,
             transform: dict | None = None, effects: list | None = None) -> None:
        mid = self.uid("pth")
        spec: dict = {
            "type": "path",
            "viewbox": viewbox,
            "commands": commands,
            "stroke": stroke,
            "stroke_width": stroke_width,
        }
        if fill:
            spec["fill"] = fill
        if trim_start is not None:
            spec["trim_start"] = trim_start
        if trim_end is not None:
            spec["trim_end"] = trim_end
        self.add_gen(mid, spec)
        kw: dict = {"rect": box}
        if transform:
            kw["transform"] = transform
        if effects:
            kw["effects"] = effects
        self.add_clip(self.uid("c_pth"), track, mid, at, dur, **kw)


def build() -> dict:
    b = Builder()

    # =========================================================================
    # GLOBAL BACKDROP, AMBIENT EMBERS, AUDIO (Tracks 0..5)
    # =========================================================================
    b.add_clip(
        "soundtrack", 0, "audio", 0, TOTAL_FRAMES,
        video=False, audio=True, gain_db=2.0,
    )
    b.solid(1, 0, TOTAL_FRAMES, rect(0, 0, W, H), BG_DARK)

    b.add_gen("bg_grad", {
        "type": "gradient",
        "from": "#08080B00",
        "to": "#3A080E99",
        "angle": 90,
    })
    b.add_clip("bg_grad_clip", 2, "bg_grad", 0, TOTAL_FRAMES, rect=rect(0, 0, W, H))

    b.add_gen("embers", {
        "type": "particles",
        "seed": 2026,
        "rate": 22,
        "life_ms": 2400,
        "life_random": 0.4,
        "shape": "box",
        "origin": [0.5, 1.04],
        "extent": [1800, 30],
        "angle": -90,
        "spread": 24,
        "speed": 145,
        "speed_random": 0.55,
        "gravity": [0, -30],
        "drag": 0.25,
        "color": "#FFB870",
        "mid_color": "#EF3B3B",
        "end_color": "#7A111600",
        "color_at": 0.35,
        "size": [2, 5, 1],
        "fade": [0.0, 0.85, 0.0],
        "fade_at": 0.15,
        "streak_ms": 14,
        "blend": "add",
        "burst": [
            {"at": 4, "value": 120},
            {"at": 197, "value": 60},
            {"at": 1290, "value": 180},
        ],
    })
    b.add_clip("embers_clip", 3, "embers", 0, TOTAL_FRAMES, rect=rect(0, 0, W, H))

    b.solid(4, 0, TOTAL_FRAMES, rect(64, 42, W - 128, 2), "#272732", alpha=0.5)
    b.solid(5, 0, TOTAL_FRAMES, rect(64, H - 44, W - 128, 2), "#272732", alpha=0.5)

    # =========================================================================
    # SCENE 1: LOGO SPLASH UP FRONT (0.0s - 3.0s | f0 - f180)
    # =========================================================================
    s1_at, s1_dur = 0, 180
    b.reset_tracks(10)

    b.solid(
        b.next_track(), s1_at, s1_dur, rect(760, 190, 400, 400), CRIMSON, radius=200, alpha=0.22,
        blend="add",
        transform=fade_transform(s1_dur, fade_in=20, fade_out=16, scale_in=0.65),
        effects=[{"type": "blur", "radius": 90}],
    )
    b.add_clip(
        "intro_logo", b.next_track(), "logo", s1_at, s1_dur,
        rect=rect(780, 210, 360, 360), fit="contain",
        transform={
            "scale_x": [
                {"at": 0, "value": 0.72, "ease": "bezier", "bezier": EASE_OUT},
                {"at": 26, "value": 1.0, "ease": "linear"},
                {"at": s1_dur - 14, "value": 1.03, "ease": "smooth"},
                {"at": s1_dur, "value": 0.94},
            ],
            "scale_y": [
                {"at": 0, "value": 0.72, "ease": "bezier", "bezier": EASE_OUT},
                {"at": 26, "value": 1.0, "ease": "linear"},
                {"at": s1_dur - 14, "value": 1.03, "ease": "smooth"},
                {"at": s1_dur, "value": 0.94},
            ],
            "opacity": [
                {"at": 0, "value": 0.0, "ease": "bezier", "bezier": EASE_OUT},
                {"at": 14, "value": 1.0, "ease": "hold"},
                {"at": s1_dur - 14, "value": 1.0, "ease": "smooth"},
                {"at": s1_dur, "value": 0.0},
            ],
        },
        effects=[
            {"type": "drop_shadow", "radius": 34, "dx": 0, "dy": 14, "tint": [0.85, 0.12, 0.12], "opacity": 0.45},
        ],
    )
    b.text(
        b.next_track(), s1_at, s1_dur, "BLOODFORGE",
        rect(200, 614, 1520, 120), size=104, color=TEXT_WHITE, weight="bold",
        align="center", tracking_em=0.10,
        animator={
            "ty": 26,
            "opacity": 0,
            "selector": {
                "basis": "characters",
                "shape": "ramp_up",
                "end": 0.35,
                "offset": [
                    {"at": 10, "value": -0.35, "ease": "bezier", "bezier": EASE_OUT},
                    {"at": 42, "value": 1.0},
                ],
            },
        },
        transform=fade_transform(s1_dur, fade_in=1, fade_out=14, delay=8),
    )
    b.text(
        b.next_track(), s1_at, s1_dur, "NATIVE WOW ADDON MANAGER",
        rect(200, 744, 1520, 48), size=30, color=CRIMSON_BRIGHT, font="mono",
        align="center", tracking_em=0.20,
        transform=fade_transform(s1_dur, fade_in=14, fade_out=14, ty_in=14, delay=30),
    )

    # =========================================================================
    # SCENE 2 + 3 UNIFIED (ZERO CUT!):
    #   f180..f500: Side-by-side real cold start recordings
    #   f500..f670: SLOW, DRAMATIC SEAMLESS ZOOM right into CurseForge's ad sidebar!
    #   f670..f695: Brief dramatic lock-on hold ("RIDDLED WITH ADS.")
    #   f695..f930: SMASH! Ad sidebar shatters into 12 real falling pieces -> pan down!
    # =========================================================================
    s2_at = 180
    swap_f = 480     # Invisible swap from cf_boot.mp4 to cf_left + 12 seamless ad shards (CurseForge already loaded!)
    zoom_end = 670   # Zoom finishes (scale 1.0 -> 2.0, ad sidebar dead-center at 720,92,480,896)
    handoff_f = 675  # Invisible 0.00px handoff to per-shard-centered shatter clips
    smash_f = 695    # 11.58s: DEMOLITION IMPACT!
    s3_end = 930     # 15.50s: Metrics slide rises up
    b.reset_tracks(10)

    # Top header pill (glides up & fades during the slow zoom)
    b.solid(
        b.next_track(), s2_at, 420, rect(710, 66, 500, 42), CRIMSON_DEEP, radius=21,
        transform=cam_zoom_transform(s2_at, 420, fade_in=10, fade_out_start=515, fade_out_end=580),
    )
    b.text(
        b.next_track(), s2_at, 420, "REAL COLD START · SIDE-BY-SIDE",
        rect(720, 73, 480, 30), size=19, color=PILL_TEXT, font="mono", align="center",
        transform=cam_zoom_transform(s2_at, 420, fade_in=10, fade_out_start=515, fade_out_end=580),
    )

    card_y, card_w, card_h = 184, 884, 580
    cf_x = 56
    bf_x = 980

    # --- LEFT CARD CHROME: CURSEFORGE (glides & fades gracefully during push-in) ---
    b.text(
        b.next_track(), s2_at, 420, "CURSEFORGE",
        rect(cf_x, 134, 420, 40), size=30, color=TEXT_MUTED, weight="bold",
        transform=cam_zoom_transform(s2_at, 420, fade_in=10, fade_out_start=520, fade_out_end=585),
    )
    b.text(
        b.next_track(), s2_at, 420, "OVERWOLF / ELECTRON",
        rect(cf_x + 440, 142, 444, 30), size=19, color=TEXT_DIM, font="mono", align="right",
        transform=cam_zoom_transform(s2_at, 420, fade_in=10, fade_out_start=520, fade_out_end=585),
    )
    b.solid(
        b.next_track(), s2_at, 450, rect(cf_x, card_y, card_w, card_h), "#0F0F14", radius=16,
        transform=cam_zoom_transform(s2_at, 450, fade_in=10, fade_out_start=540, fade_out_end=620),
        effects=[{"type": "frame", "rect": rect(cf_x, card_y, card_w, card_h), "border_width": 2, "border": [0.28, 0.28, 0.34, 0.9], "radius": 16}],
    )

    # --- LIVE CURSEFORGE VIDEO (f180 -> f480) placed at exact 1496:814 rect(68, 240, 860, 468) ---
    cf_vid_track = b.next_track()
    b.add_clip(
        "cf_boot_vid", cf_vid_track, "cf_boot", s2_at, swap_f - s2_at,
        video=True, audio=False,
        rect=rect(68, 240, 860, 468),
        fit="stretch",
        transform=fade_transform(swap_f - s2_at, fade_in=10, fade_out=0),
    )

    # --- INVISIBLE SWAP AT f480: Left addon panel + dark titlebar cap + 12 seamless ad shards ---
    # All share cam_zoom_transform anchored at (806, 482) so f500 -> f670 zooms with ZERO seam!
    cf_left_dur = (smash_f + 45) - swap_f
    b.add_clip(
        "cf_left_zoom", cf_vid_track, "cf_left_addons", swap_f, cf_left_dur,
        rect=rect(68, 240, 618, 468), fit="stretch",
        transform=cam_zoom_transform(
            swap_f, cf_left_dur, fade_in=0,
            dim_start=550, dim_end=650, dim_opacity=0.38,
            fade_out_start=smash_f + 4, fade_out_end=smash_f + 45,
        ),
    )
    # Dark titlebar strip above the ad sidebar (x=686..926, y=240..258) so swap at f480 is 100% seamless
    b.solid(
        b.next_track(), swap_f, 160, rect(686, 240, 240, 18), "#121216",
        transform=cam_zoom_transform(swap_f, 160, fade_in=0, fade_out_start=560, fade_out_end=630),
    )

    # UN-SLICED REAL AD SIDEBAR — PHASE A (f480 -> f675): Hairline-free dramatic zoom around (806, 482)!
    # At f675, scale=2.0, tx=+154, ty=+58 -> exact rect(720, 92, 480, 896), hands off invisibly to 12 shards!
    b.add_clip(
        "ad_zoom_full", b.next_track(), "cf_ad_full", swap_f, handoff_f - swap_f,
        rect=rect(686, 258, 240, 448), fit="stretch",
        transform=cam_zoom_transform(swap_f, handoff_f - swap_f, fade_in=0),
    )
    zoom_shard_tracks = [b.next_track() for _ in range(12)]

    # CurseForge progress bar & status text underneath (glides down & fades during push-in)
    b.solid(
        b.next_track(), s2_at, 410, rect(cf_x, card_y + card_h + 26, card_w, 12), "#1D1D26", radius=6,
        transform=cam_zoom_transform(s2_at, 410, fade_in=10, fade_out_start=510, fade_out_end=575),
    )
    b.solid(
        b.next_track(), s2_at, 410, rect(cf_x, card_y + card_h + 26, card_w, 12), BLOAT_ACCENT, radius=6,
        transform={
            "anchor_x": cf_x,
            "anchor_y": card_y + card_h + 32,
            "scale_x": [
                {"at": 17, "value": 0.02, "ease": "linear"},
                {"at": 240, "value": 1.0},
            ],
            "opacity": [
                {"at": 0, "value": 0.0, "ease": "hold"},
                {"at": 17, "value": 1.0, "ease": "hold"},
                {"at": 325, "value": 1.0, "ease": "smooth"},
                {"at": 385, "value": 0.0},
            ],
        },
    )
    b.text(
        b.next_track(), s2_at + 17, 223, "STILL LOADING...  (FORGING LIBRARY)",
        rect(cf_x, card_y + card_h + 52, card_w, 36), size=22, color=BLOAT_ACCENT, font="mono",
        transform=fade_transform(223, fade_in=8, fade_out=6),
    )
    b.text(
        b.next_track(), s2_at + 240, 170, "~4.5s  ·  LOADED WITH RIGHT-SIDE AD PANEL",
        rect(cf_x, card_y + card_h + 52, card_w, 36), size=22, color=BLOAT_ACCENT, font="mono",
        transform=cam_zoom_transform(s2_at + 240, 170, fade_in=6, fade_out_start=515, fade_out_end=575),
    )

    # --- RIGHT CARD: BLOODFORGE (glides naturally off the right edge as camera zooms into CurseForge!) ---
    b.text(
        b.next_track(), s2_at, 420, "BLOODFORGE",
        rect(bf_x, 134, 420, 40), size=30, color=TEXT_WHITE, weight="bold",
        transform=cam_zoom_transform(s2_at, 420, fade_in=10, fade_out_start=520, fade_out_end=590),
    )
    b.solid(
        b.next_track(), s2_at + 17, 403, rect(bf_x + 676, 136, 208, 34), "#133522", radius=17,
        transform=cam_zoom_transform(s2_at + 17, 403, fade_in=6, fade_out_start=520, fade_out_end=590),
    )
    b.text(
        b.next_track(), s2_at + 17, 403, "READY · < 0.1s",
        rect(bf_x + 682, 141, 196, 26), size=18, color=GREEN_OK, font="mono", align="center",
        transform=cam_zoom_transform(s2_at + 17, 403, fade_in=6, fade_out_start=520, fade_out_end=590),
    )
    b.solid(
        b.next_track(), s2_at, 430, rect(bf_x, card_y, card_w, card_h), "#0F0F14", radius=16,
        transform=cam_zoom_transform(s2_at, 430, fade_in=10, fade_out_start=530, fade_out_end=605),
        effects=[{"type": "frame", "rect": rect(bf_x, card_y, card_w, card_h), "border_width": 2, "border": [0.90, 0.22, 0.22, 0.85], "radius": 16}],
    )
    b.add_clip(
        "bf_boot_vid", b.next_track(), "bf_boot", s2_at, 430,
        video=True, audio=False,
        rect=rect(bf_x + 12, card_y + 12, card_w - 24, card_h - 24),
        fit="contain",
        transform=cam_zoom_transform(s2_at, 430, fade_in=10, fade_out_start=530, fade_out_end=605),
        effects=[{"type": "frame", "rect": rect(bf_x + 12, card_y + 12, card_w - 24, card_h - 24), "radius": 10}],
    )
    b.solid(
        b.next_track(), s2_at, 410, rect(bf_x, card_y + card_h + 26, card_w, 12), "#1D1D26", radius=6,
        transform=cam_zoom_transform(s2_at, 410, fade_in=10, fade_out_start=510, fade_out_end=575),
    )
    b.solid(
        b.next_track(), s2_at + 17, 393, rect(bf_x, card_y + card_h + 26, card_w, 12), CRIMSON, radius=6,
        transform={
            "anchor_x": bf_x,
            "anchor_y": card_y + card_h + 32,
            "scale_x": [
                {"at": 0, "value": 0.04, "ease": "bezier", "bezier": EASE_OUT},
                {"at": 6, "value": 1.0},
            ],
            "opacity": [
                {"at": 0, "value": 1.0, "ease": "hold"},
                {"at": 308, "value": 1.0, "ease": "smooth"},
                {"at": 368, "value": 0.0},
            ],
        },
        effects=[{"type": "glow", "threshold": 0.3, "intensity": 1.5, "radius": 14, "tint": [1.0, 0.2, 0.2]}],
    )
    b.text(
        b.next_track(), s2_at + 19, 391, "< 0.1s  ·  INSTANT NATIVE LAUNCH · ZERO ADS",
        rect(bf_x, card_y + card_h + 52, card_w, 36), size=22, color=CRIMSON_BRIGHT, font="mono",
        transform=cam_zoom_transform(s2_at + 19, 391, fade_in=6, fade_out_start=515, fade_out_end=575),
    )

    # --- DRAMATIC LOCK-ON CALLOUTS APPEARING AS ZOOM SETTLES (f615 -> f698) ---
    b.text(
        b.next_track(), 615, 84, "CURSEFORGE'S RIGHT SIDEBAR:",
        rect(1250, 440, 610, 44), size=24, color=TEXT_MUTED, font="mono",
        transform=fade_transform(84, fade_in=16, fade_out=8, tx_in=28),
    )
    b.text(
        b.next_track(), 625, 74, "RIDDLED\nWITH ADS.",
        rect(1250, 496, 610, 160), size=66, color=BLOAT_ACCENT, weight="bold",
        transform=fade_transform(74, fade_in=16, fade_out=8, tx_in=28),
    )
    # Amber lock-on border around the zoomed ad sidebar (720, 92, 480, 896) right before smash!
    b.solid(
        b.next_track(), 655, 42, rect(716, 88, 488, 904), "#000000", alpha=0.0,
        transform=fade_transform(42, fade_in=12, fade_out=4),
        effects=[{"type": "frame", "rect": rect(716, 88, 488, 904), "border_width": 4, "border": [0.95, 0.55, 0.08, 0.9], "radius": 6}],
    )

    # --- 12 REAL AD SHARDS — PHASE B (f675 -> f930): 0.00px handoff, SHATTER & TUMBLE DOWN at f695! ---
    shard_physics = [
        (-340, 1180, -82, 0),  (-40, 1300, 46, 1),   (320, 1210, 94, 0),
        (-420, 1360, -124, 1), (85, 1480, -158, 0),  (390, 1330, 118, 2),
        (-380, 1410, -142, 0), (-70, 1540, 174, 1),  (440, 1380, 132, 0),
        (-310, 1260, -96, 2),  (55, 1430, -165, 1),  (360, 1240, 108, 2),
    ]
    shatter_dur = s3_end - handoff_f
    local_smash = smash_f - handoff_f  # 20 frames after handoff

    for idx in range(12):
        r = idx // 3
        c = idx % 3
        dx, dy, rot, d_off = shard_physics[idx]
        hit = local_smash + d_off
        end_drop = min(shatter_dur - 2, hit + 115)
        b.add_clip(
            f"ad_shatter_shard_{idx:02d}", zoom_shard_tracks[idx], f"ad_shard_{idx:02d}",
            handoff_f, shatter_dur,
            rect=rect(720 + c * 160, 92 + r * 224, 160, 224), fit="stretch",
            transform={
                "scale_x": [
                    {"at": 0, "value": 1.0, "ease": "hold"},
                    {"at": hit, "value": 1.0, "ease": "bezier", "bezier": EASE_IN},
                    {"at": end_drop, "value": 0.72},
                ],
                "scale_y": [
                    {"at": 0, "value": 1.0, "ease": "hold"},
                    {"at": hit, "value": 1.0, "ease": "bezier", "bezier": EASE_IN},
                    {"at": end_drop, "value": 0.72},
                ],
                "tx": [
                    {"at": 0, "value": 0.0, "ease": "hold"},
                    {"at": hit, "value": 0.0, "ease": "bezier", "bezier": EASE_OUT},
                    {"at": end_drop, "value": dx},
                ],
                "ty": [
                    {"at": 0, "value": 0.0, "ease": "hold"},
                    {"at": hit, "value": 0.0, "ease": "bezier", "bezier": EASE_IN},
                    {"at": end_drop, "value": dy},
                ],
                "rotation": [
                    {"at": 0, "value": 0.0, "ease": "hold"},
                    {"at": hit, "value": 0.0, "ease": "bezier", "bezier": EASE_OUT},
                    {"at": end_drop, "value": rot},
                ],
                "opacity": [
                    {"at": 0, "value": 1.0, "ease": "hold"},
                    {"at": end_drop - 18, "value": 1.0, "ease": "smooth"},
                    {"at": end_drop, "value": 0.0},
                ],
            },
        )

    # CRIMSON ANVIL SLASH BEAM across the real ad sidebar at f695!
    b.path(
        b.next_track(), smash_f - 4, 42, rect(560, 80, 800, 920),
        viewbox=[800, 920],
        commands=[["M", 40, 80], ["L", 760, 840]],
        stroke=CRIMSON_BRIGHT, stroke_width=20,
        trim_end=[
            {"at": 0, "value": 0, "ease": "bezier", "bezier": EASE_OUT},
            {"at": 8, "value": 100},
        ],
        trim_start=[
            {"at": 10, "value": 0, "ease": "bezier", "bezier": EASE_OUT},
            {"at": 30, "value": 100},
        ],
        effects=[{"type": "glow", "threshold": 0.1, "intensity": 2.4, "radius": 32, "tint": [1.0, 0.2, 0.15]}],
    )

    # MASSIVE SHATTER DEBRIS + EMBER EXPLOSION at f695!
    b.add_gen("smash_burst", {
        "type": "particles",
        "seed": 777,
        "rate": 0,
        "burst": [{"at": 0, "value": 420}],
        "life_ms": 2200,
        "life_random": 0.45,
        "shape": "box",
        "origin": [0.50, 0.50],
        "extent": [480, 780],
        "angle": 90,
        "spread": 180,
        "speed": 620,
        "speed_random": 0.65,
        "gravity": [0, 1150],
        "drag": 0.35,
        "color": "#FFD180",
        "mid_color": "#EF3B3B",
        "end_color": "#52525B00",
        "color_at": 0.30,
        "size": [5, 14, 2],
        "fade": [1.0, 0.9, 0.0],
        "fade_at": 0.45,
        "streak_ms": 18,
        "blend": "add",
    })
    b.add_clip("smash_burst_clip", b.next_track(), "smash_burst", smash_f, s3_end - smash_f, rect=rect(0, 0, W, H))

    # Punchy callout flashing right as real ad shards fall down -> zooms up as we pan down to Metrics!
    b.text(
        b.next_track(), smash_f + 16, 150, "ZERO ADS.",
        rect(260, 440, 1400, 150), size=128, color=TEXT_WHITE, weight="bold", align="center",
        transform={
            "scale_x": [
                {"at": 0, "value": 1.25, "ease": "bezier", "bezier": EASE_OUT},
                {"at": 16, "value": 1.0},
            ],
            "scale_y": [
                {"at": 0, "value": 1.25, "ease": "bezier", "bezier": EASE_OUT},
                {"at": 16, "value": 1.0},
            ],
            "ty": [
                {"at": 0, "value": 0, "ease": "hold"},
                {"at": 110, "value": 0, "ease": "bezier", "bezier": EASE_IN_OUT},
                {"at": 150, "value": -640},
            ],
            "opacity": [
                {"at": 0, "value": 0.0, "ease": "bezier", "bezier": EASE_OUT},
                {"at": 8, "value": 1.0, "ease": "hold"},
                {"at": 120, "value": 1.0, "ease": "smooth"},
                {"at": 150, "value": 0.0},
            ],
        },
        effects=[{"type": "glow", "threshold": 0.35, "intensity": 1.2, "radius": 22, "tint": [1.0, 0.25, 0.25]}],
    )

    # =========================================================================
    # SCENE 4: METRICS SLIDE — RISES UP FROM BELOW, METRICS ONE BY ONE
    #          (15.5s - 21.5s | f930 - f1290)
    # =========================================================================
    s4_at, s4_dur = 930, 360
    b.reset_tracks(10)

    b.solid(
        b.next_track(), s4_at, s4_dur, rect(140, 96, 300, 40), CRIMSON_DEEP, radius=20,
        transform=fade_transform(s4_dur, fade_in=16, fade_out=14, ty_in=260),
    )
    b.text(
        b.next_track(), s4_at, s4_dur, "BY THE NUMBERS",
        rect(152, 103, 276, 30), size=19, color=PILL_TEXT, font="mono", align="center",
        transform=fade_transform(s4_dur, fade_in=16, fade_out=14, ty_in=260),
    )
    b.text(
        b.next_track(), s4_at, s4_dur, "BUILT TO BE LEAN.",
        rect(140, 152, 1640, 104), size=80, color=TEXT_WHITE, weight="bold",
        transform=fade_transform(s4_dur, fade_in=18, fade_out=14, ty_in=280),
    )

    metrics = [
        ("01 · BINARY SIZE", "~4.5 MB", "vs 350+ MB Electron install", "Single native executable", 30, 0.04),
        ("02 · MEMORY FOOTPRINT", "~15 MB RAM", "vs 400+ MB CurseForge RAM", "Direct3D 12 · Zero Chromium", 90, 0.05),
        ("03 · COLD START", "< 0.1s", "vs ~4.5s Overwolf launch", "Instant native GPU window", 150, 0.03),
        ("04 · NETWORK & PRIVACY", "100% LOCAL", "CurseForge API + GitHub only", "Zero ads · Zero telemetry · Self-updating", 210, 0.12),
    ]

    row_h = 152
    row_gap = 24
    row_y0 = 286

    for idx, (label, hero_val, vs_text, sub_text, delay, bf_frac) in enumerate(metrics):
        ry = row_y0 + idx * (row_h + row_gap)
        b.solid(
            b.next_track(), s4_at, s4_dur, rect(140, ry, 1640, row_h), SURFACE_HI, radius=18,
            transform=fade_transform(s4_dur, fade_in=12, fade_out=14, ty_in=48, scale_in=0.98, delay=delay),
            effects=[{"type": "frame", "rect": rect(140, ry, 1640, row_h), "border_width": 2, "border": [0.85, 0.22, 0.22, 0.45], "radius": 18}],
        )
        b.solid(
            b.next_track(), s4_at, s4_dur, rect(140, ry + 26, 8, row_h - 52), CRIMSON, radius=4,
            transform=fade_transform(s4_dur, fade_in=12, fade_out=14, ty_in=48, delay=delay),
            effects=[{"type": "glow", "threshold": 0.3, "intensity": 1.3, "radius": 12, "tint": [1.0, 0.2, 0.2]}],
        )
        b.text(
            b.next_track(), s4_at, s4_dur, label,
            rect(182, ry + 24, 460, 32), size=20, color=CRIMSON_BRIGHT, font="mono",
            tracking_em=0.10,
            transform=fade_transform(s4_dur, fade_in=12, fade_out=14, ty_in=34, delay=delay + 2),
        )
        b.text(
            b.next_track(), s4_at, s4_dur, hero_val,
            rect(182, ry + 64, 480, 68), size=56, color=TEXT_WHITE, weight="bold",
            transform=fade_transform(s4_dur, fade_in=10, fade_out=14, ty_in=28, scale_in=1.08, delay=delay + 4),
        )
        b.text(
            b.next_track(), s4_at, s4_dur, vs_text,
            rect(700, ry + 26, 620, 36), size=26, color=BLOAT_ACCENT if idx < 3 else TEXT_WHITE, weight="semibold",
            transform=fade_transform(s4_dur, fade_in=12, fade_out=14, tx_in=24, delay=delay + 6),
        )
        b.text(
            b.next_track(), s4_at, s4_dur, sub_text,
            rect(700, ry + 66, 620, 32), size=21, color=TEXT_MUTED, font="mono",
            transform=fade_transform(s4_dur, fade_in=12, fade_out=14, tx_in=24, delay=delay + 8),
        )
        if idx < 3:
            b.solid(
                b.next_track(), s4_at, s4_dur, rect(1360, ry + 42, 380, 22), BLOAT_BAR, radius=6,
                transform={
                    "anchor_x": 1360,
                    "anchor_y": ry + 53,
                    "scale_x": [
                        {"at": delay + 6, "value": 0.02, "ease": "bezier", "bezier": EASE_OUT},
                        {"at": delay + 34, "value": 1.0},
                    ],
                    "opacity": [
                        {"at": 0, "value": 0.0, "ease": "hold"},
                        {"at": delay + 6, "value": 0.9, "ease": "hold"},
                        {"at": s4_dur - 14, "value": 0.9, "ease": "smooth"},
                        {"at": s4_dur, "value": 0.0},
                    ],
                },
            )
            bf_bw = max(24, even(380 * bf_frac))
            b.solid(
                b.next_track(), s4_at, s4_dur, rect(1360, ry + 82, bf_bw, 22), CRIMSON, radius=6,
                transform={
                    "anchor_x": 1360,
                    "anchor_y": ry + 93,
                    "scale_x": [
                        {"at": delay + 14, "value": 0.05, "ease": "bezier", "bezier": EASE_OUT},
                        {"at": delay + 24, "value": 1.0},
                    ],
                    "opacity": [
                        {"at": 0, "value": 0.0, "ease": "hold"},
                        {"at": delay + 14, "value": 1.0, "ease": "hold"},
                        {"at": s4_dur - 14, "value": 1.0, "ease": "smooth"},
                        {"at": s4_dur, "value": 0.0},
                    ],
                },
                effects=[{"type": "glow", "threshold": 0.3, "intensity": 1.4, "radius": 12, "tint": [1.0, 0.2, 0.2]}],
            )
        else:
            b.solid(
                b.next_track(), s4_at, s4_dur, rect(1360, ry + 34, 380, 36), "#1E161A", radius=8,
                transform=fade_transform(s4_dur, fade_in=12, fade_out=14, tx_in=20, delay=delay + 10),
                effects=[{"type": "frame", "rect": rect(1360, ry + 34, 380, 36), "border_width": 1, "border": [0.9, 0.25, 0.25, 0.6], "radius": 8}],
            )
            b.text(
                b.next_track(), s4_at, s4_dur, "api.curseforge.com",
                rect(1372, ry + 41, 356, 24), size=17, color=PILL_TEXT, font="mono", align="center",
                transform=fade_transform(s4_dur, fade_in=12, fade_out=14, tx_in=20, delay=delay + 10),
            )
            b.solid(
                b.next_track(), s4_at, s4_dur, rect(1360, ry + 84, 380, 36), "#1E161A", radius=8,
                transform=fade_transform(s4_dur, fade_in=12, fade_out=14, tx_in=20, delay=delay + 16),
                effects=[{"type": "frame", "rect": rect(1360, ry + 84, 380, 36), "border_width": 1, "border": [0.9, 0.25, 0.25, 0.6], "radius": 8}],
            )
            b.text(
                b.next_track(), s4_at, s4_dur, "github.com (self-update)",
                rect(1372, ry + 91, 356, 24), size=17, color=PILL_TEXT, font="mono", align="center",
                transform=fade_transform(s4_dur, fade_in=12, fade_out=14, tx_in=20, delay=delay + 16),
            )

    # =========================================================================
    # SCENE 5: CONCLUDING LOGO & OPEN-SOURCE / FREE SUBTEXT (21.5s - 26.0s | f1290 - f1560)
    # =========================================================================
    s5_at, s5_dur = 1290, 270
    b.reset_tracks(10)

    b.solid(
        b.next_track(), s5_at, s5_dur, rect(760, 170, 400, 400), CRIMSON, radius=200, alpha=0.22,
        blend="add",
        transform=fade_transform(s5_dur, fade_in=22, fade_out=32, scale_in=0.65),
        effects=[{"type": "blur", "radius": 90}],
    )
    b.add_clip(
        "outro_logo", b.next_track(), "logo", s5_at, s5_dur,
        rect=rect(780, 190, 360, 360), fit="contain",
        transform={
            "scale_x": [
                {"at": 0, "value": 0.72, "ease": "bezier", "bezier": EASE_OUT},
                {"at": 28, "value": 1.0, "ease": "linear"},
                {"at": s5_dur, "value": 1.04},
            ],
            "scale_y": [
                {"at": 0, "value": 0.72, "ease": "bezier", "bezier": EASE_OUT},
                {"at": 28, "value": 1.0, "ease": "linear"},
                {"at": s5_dur, "value": 1.04},
            ],
            "opacity": [
                {"at": 0, "value": 0.0, "ease": "bezier", "bezier": EASE_OUT},
                {"at": 16, "value": 1.0, "ease": "hold"},
                {"at": s5_dur - 32, "value": 1.0, "ease": "smooth"},
                {"at": s5_dur, "value": 0.0},
            ],
        },
        effects=[
            {"type": "drop_shadow", "radius": 34, "dx": 0, "dy": 14, "tint": [0.85, 0.12, 0.12], "opacity": 0.45},
        ],
    )
    b.text(
        b.next_track(), s5_at, s5_dur, "BLOODFORGE",
        rect(200, 594, 1520, 120), size=104, color=TEXT_WHITE, weight="bold",
        align="center", tracking_em=0.10,
        animator={
            "ty": 26,
            "opacity": 0,
            "selector": {
                "basis": "characters",
                "shape": "ramp_up",
                "end": 0.35,
                "offset": [
                    {"at": 10, "value": -0.35, "ease": "bezier", "bezier": EASE_OUT},
                    {"at": 44, "value": 1.0},
                ],
            },
        },
        transform=fade_transform(s5_dur, fade_in=1, fade_out=32, delay=8),
    )
    b.text(
        b.next_track(), s5_at, s5_dur, "OPEN SOURCE  ·  FREE FOREVER  ·  NO ADS",
        rect(160, 730, 1600, 54), size=32, color=CRIMSON_BRIGHT, font="mono",
        align="center", tracking_em=0.16,
        transform=fade_transform(s5_dur, fade_in=16, fade_out=32, ty_in=16, delay=32),
    )
    b.text(
        b.next_track(), s5_at, s5_dur, "100% LOCAL  ·  ONLY TALKS TO CURSEFORGE & GITHUB  ·  ALL WOW FLAVORS",
        rect(100, 810, 1720, 44), size=22, color=TEXT_MUTED, font="mono",
        align="center", tracking_em=0.10,
        transform=fade_transform(s5_dur, fade_in=18, fade_out=32, ty_in=12, delay=48),
    )

    # =========================================================================
    # SUBTLE FILM GRAIN OVERLAY (Track 120)
    # =========================================================================
    b.add_gen("adj_grain", {"type": "adjustment"})
    b.add_clip(
        "grain_clip", 120, "adj_grain", 0, TOTAL_FRAMES,
        effects=[
            {"type": "film_grain", "luma": 0.004, "chroma": 0.0015, "size": 1.0},
        ],
    )

    return {
        "version": 1,
        "rate": str(FPS),
        "size": [W, H],
        "shutter_deg": 180,
        "shutter_samples": 8,
        "media": b.media,
        "markers": {
            "swap_before": 479,
            "swap_after": 481,
            "zoom_mid": 585,
            "zoom_end": 672,
            "handoff": 676,
            "smash": 715,
        },
        "clips": b.clips,
    }


def main() -> None:
    out_path = Path(__file__).resolve().parent / "teaser.json"
    proj = build()
    max_layers = 0
    worst_f = 0
    vclips = [c for c in proj["clips"] if c.get("video", True)]
    for f in range(TOTAL_FRAMES):
        cnt = sum(1 for c in vclips if c["at"] <= f < c["at"] + c["duration"])
        if cnt > max_layers:
            max_layers = cnt
            worst_f = f
    assert max_layers <= 64, f"Exceeded 64 Metal video layers: {max_layers} at f{worst_f}"
    out_path.write_text(json.dumps(proj, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out_path} ({len(proj['clips'])} clips, max_layers={max_layers} at f{worst_f})")


if __name__ == "__main__":
    main()

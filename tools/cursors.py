#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2027 VectorFrost contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Draw VectorFrost pointers in a 32-unit grid and encode Xcursor files."""

import argparse
import math
import struct
import sys
from pathlib import Path

import cairo

SIZES = (16, 24, 32, 36, 48, 64, 72, 96)
INK, SNOW, ICE, TEAL, RED = "102536", "f5ffff", "62e9da", "08686e", "be3551"
ANIMATED = {"wait", "progress"}
# Each key names one drawing. Aliases cover Wayland, CSS and legacy X11 names.
NAMES = {
    "left_ptr": "default arrow top_left_arrow wayland-cursor",
    "right_ptr": "draft_large",
    "pointer": "hand1 hand2 pointing_hand link",
    "text": "xterm ibeam",
    "vertical-text": "",
    "wait": "watch",
    "progress": "left_ptr_watch half-busy 08e8e1c95fe2fc01f976f1e063a24ccd",
    "help": "question_arrow left_ptr_help whats_this dnd-ask",
    "context-menu": "",
    "copy": "dnd-copy 1081e37283d90000800003c07f3ef6bf",
    "alias": "dnd-link 6407b0e94181790501fd1e167b474872",
    "not-allowed": "no-drop forbidden crossed_circle circle dnd-no-drop dnd-none",
    "crosshair": "cross cross_reverse diamond_cross tcross plus",
    "cell": "",
    "move": "fleur size_all all-scroll all-resize dnd-move",
    "grab": "openhand",
    "grabbing": "closedhand",
    "zoom-in": "",
    "zoom-out": "",
    "ew-resize": "sb_h_double_arrow h_double_arrow size_hor",
    "ns-resize": "sb_v_double_arrow v_double_arrow size_ver",
    "nwse-resize": "bd_double_arrow size_fdiag",
    "nesw-resize": "fd_double_arrow size_bdiag",
    "col-resize": "split_h",
    "row-resize": "split_v",
    "n-resize": "top_side up-arrow center_ptr sb_up_arrow",
    "s-resize": "bottom_side down-arrow sb_down_arrow",
    "w-resize": "left_side left-arrow sb_left_arrow",
    "e-resize": "right_side right-arrow sb_right_arrow",
    "ne-resize": "top_right_corner ur_angle",
    "nw-resize": "top_left_corner ul_angle",
    "se-resize": "bottom_right_corner lr_angle",
    "sw-resize": "bottom_left_corner ll_angle",
    "X_cursor": "x-cursor pirate",
    "pencil": "draft",
    "color-picker": "eyedropper",
}
INDEX = """# SPDX-FileCopyrightText: 2027 VectorFrost contributors
# SPDX-License-Identifier: GPL-3.0-or-later
[Icon Theme]
Name=VectorFrost Cursors
Comment=Ink outline, ice highlights and a rotating tide indicator
Inherits=Adwaita
"""


def draw(name, size, frame=0):
    image = cairo.ImageSurface(cairo.FORMAT_ARGB32, size, size)
    c = cairo.Context(image)
    c.scale(size / 32, size / 32)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    hot = (16, 16)

    def color(value):
        c.set_source_rgb(*(v / 255 for v in bytes.fromhex(value)))

    def path(*points):
        c.new_sub_path()
        for x, y in points:
            c.line_to(x, y)

    def ring(x, y, radius):
        c.new_sub_path()
        c.arc(x, y, radius, 0, math.tau)

    def stroke(width, paint):
        color(paint)
        c.set_line_width(width)
        c.stroke()

    def outline(width=2.6):
        saved = c.copy_path()
        stroke(width + 2.5, SNOW)
        c.append_path(saved)
        stroke(width, INK)

    def shape(fill=SNOW):
        c.close_path()
        saved = c.copy_path()
        stroke(4.4, SNOW)
        c.append_path(saved)
        color(fill)
        c.fill_preserve()
        stroke(2.1, INK)

    def spinner(x, y, radius):
        ring(x, y, radius)
        outline(3.8)
        phase = frame * math.tau / 16 - math.pi / 2
        c.arc(x, y, radius, phase, phase + math.pi * 0.72)
        stroke(2.2, ICE)

    if name in (
        "left_ptr",
        "right_ptr",
        "progress",
        "copy",
        "alias",
        "help",
        "context-menu",
    ):
        hot = (5, 3)
        if name == "right_ptr":
            c.translate(32, 0)
            c.scale(-1, 1)
            hot = (27, 3)
        path(
            (5, 3),
            (5, 24),
            (10.4, 19.6),
            (15.3, 29),
            (19.8, 26.6),
            (15, 17.6),
            (23, 17),
        )
        shape(INK)
        path((7, 9), (7, 19.8), (10, 17.3), (16.8, 15.8))
        color(ICE)
        c.fill()
        if name == "progress":
            spinner(23, 23, 5)
        elif name not in ("left_ptr", "right_ptr"):
            ring(23, 23, 6.4)
            shape(TEAL)
            if name == "copy":
                path((20, 23), (26, 23))
                path((23, 20), (23, 26))
            elif name == "alias":
                path((20.5, 25.5), (25.5, 20.5), (21.5, 20.5))
                path((25.5, 20.5), (25.5, 24.5))
            elif name == "help":
                c.arc(23, 21.3, 1.8, -2.95, 1.4)
                c.line_to(23, 23.8)
                path((23, 26.2), (23, 26.3))
            else:
                for y in (20.5, 23, 25.5):
                    path((20.4, y), (25.6, y))
            stroke(1.6, SNOW)
    elif name == "wait":
        spinner(16, 16, 10)
    elif name in ("pointer", "grab", "grabbing"):
        if name == "pointer":
            hot = (11, 4)
            c.move_to(9, 17)
            c.line_to(9, 6)
            c.curve_to(9, 2, 14, 2, 14, 6)
            c.line_to(14, 14)
            c.curve_to(14, 10, 19, 10, 19, 14)
            c.curve_to(19, 11, 24, 12, 24, 16)
            c.curve_to(25, 14, 28, 15, 28, 18)
            c.line_to(27, 22)
        else:
            c.move_to(9, 17)
            for x, top in zip(
                (9, 14, 19, 24),
                (10, 9, 10, 12) if name == "grabbing" else (6, 3, 5, 9),
                strict=True,
            ):
                c.line_to(x, top + 3)
                c.curve_to(x, top - 1, x + 4, top - 1, x + 4, top + 3)
                c.line_to(x + 4, 15)
            c.line_to(27, 22)
        c.line_to(23, 28)
        c.line_to(13, 28)
        c.line_to(4, 18)
        c.curve_to(2, 15, 5, 13, 9, 17)
        shape()
        path((14, 24.6), (22, 24.6))
        stroke(2.4, TEAL)
    elif name in ("text", "vertical-text"):
        if name == "vertical-text":
            c.translate(32, 0)
            c.rotate(math.pi / 2)
        path((16, 6), (16, 26))
        path((11, 4), (16, 6), (21, 4))
        path((11, 28), (16, 26), (21, 28))
        outline()
        path((16, 10), (16, 22))
        stroke(1, ICE)
    elif name in ("crosshair", "cell", "move", "X_cursor"):
        c.translate(16, 16)
        if name == "X_cursor":
            c.rotate(math.pi / 4)
        for _ in range(4):
            path((0, -12), (0, -4 if name == "crosshair" else 0))
            if name == "move":
                path((-3.5, -8.5), (0, -12), (3.5, -8.5))
            c.rotate(math.pi / 2)
        outline(4 if name in ("cell", "X_cursor") else 2.4)
        ring(0, 0, 1.5)
        color(TEAL if name == "crosshair" else ICE)
        c.fill()
    elif name == "not-allowed":
        ring(16, 16, 10)
        path((9, 9), (23, 23))
        outline(5)
        ring(16, 16, 10)
        path((9, 9), (23, 23))
        stroke(2.8, RED)
    elif name.startswith("zoom"):
        hot = (13, 13)
        path((19, 19), (27, 27))
        outline(5)
        ring(13, 13, 9)
        shape()
        path((9, 13), (17, 13))
        if name == "zoom-in":
            path((13, 9), (13, 17))
        stroke(2.3, TEAL)
    elif name in ("pencil", "color-picker"):
        hot = (4, 28)
        path((4, 28), (6, 21), (23, 4), (28, 9), (11, 26))
        shape(ICE)
        path((6, 21), (11, 26))
        if name == "color-picker":
            path((15, 8), (24, 17))
        stroke(2.5, INK)
    else:
        direction = name.split("-")[0]
        axes = ("e", "se", "s", "sw", "w", "nw", "n", "ne")
        angle = (
            axes.index(direction)
            if direction in axes
            else {"ew": 0, "col": 0, "ns": 2, "row": 2, "nwse": 1, "nesw": 3}[direction]
        )
        c.translate(16, 16)
        c.rotate(angle * math.pi / 4)
        path((-11, 0), (12, 0))
        path((7, -5), (12, 0), (7, 5))
        if direction not in axes:
            path((-7, -5), (-12, 0), (-7, 5))
        if direction in ("row", "col"):
            path((0, -7), (0, 7))
        outline(2.9)
        path((-4, 0), (4, 0))
        stroke(1.2, ICE)
    image.flush()
    return image, tuple(int(n * size / 32) for n in hot)


def encode(name):
    # Cairo ARGB32 and Xcursor both use premultiplied alpha.
    if sys.byteorder != "little":
        raise SystemExit("This generator targets little-endian Arch Linux.")
    chunks = []
    frames = 16 if name in ANIMATED else 1
    for size in SIZES:
        for frame in range(frames):
            image, (x, y) = draw(name, size, frame)
            header = struct.pack(
                "<9I",
                36,
                0xFFFD0002,
                size,
                1,
                size,
                size,
                x,
                y,
                60 if frames > 1 else 0,
            )
            chunks.append((size, header + bytes(image.get_data())))
    offset = 16 + 12 * len(chunks)
    toc = bytearray(struct.pack("<4sIII", b"Xcur", 16, 0x10000, len(chunks)))
    for size, chunk in chunks:
        toc.extend(struct.pack("<III", 0xFFFD0002, size, offset))
        offset += len(chunk)
    return bytes(toc) + b"".join(chunk for _, chunk in chunks)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="New theme directory")
    dest = parser.parse_args().destination
    dest.mkdir()
    (dest / "index.theme").write_text(INDEX)
    cursors = dest / "cursors"
    cursors.mkdir()
    for name, aliases in NAMES.items():
        (cursors / name).write_bytes(encode(name))
        for alias in aliases.split():
            (cursors / alias).symlink_to(name)


if __name__ == "__main__":
    main()

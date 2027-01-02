#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2027 VectorFrost contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Decode generated cursor files with the system Xcursor library."""

import ctypes as C
import runpy
import sys
from pathlib import Path

source = runpy.run_path(str(Path(__file__).with_name("cursors.py")))


class Image(C.Structure):
    _fields_ = [
        (name, C.c_uint)
        for name in ("version", "size", "width", "height", "xhot", "yhot", "delay")
    ]
    _fields_ += [("pixels", C.c_void_p)]


class Images(C.Structure):
    _fields_ = [
        ("count", C.c_int),
        ("images", C.POINTER(C.POINTER(Image))),
        ("name", C.c_char_p),
    ]


lib = C.CDLL("libXcursor.so.1")
lib.XcursorFilenameLoadImages.argtypes = [C.c_char_p, C.c_int]
lib.XcursorFilenameLoadImages.restype = C.POINTER(Images)
lib.XcursorImagesDestroy.argtypes = [C.POINTER(Images)]
lib.XcursorImagesDestroy.restype = None


def verify(root):
    cursors = root / "cursors"
    names = set()
    for name, aliases in source["NAMES"].items():
        file = cursors / name
        assert file.is_file() and not file.is_symlink(), name
        names.add(name)
        for alias in aliases.split():
            assert (cursors / alias).readlink() == Path(name), alias
            names.add(alias)
        for size in source["SIZES"]:
            handle = lib.XcursorFilenameLoadImages(bytes(file), size)
            assert handle, (name, size)
            try:
                animated = name in source["ANIMATED"]
                assert handle.contents.count == (16 if animated else 1)
                frames = set()
                for n in range(handle.contents.count):
                    im = handle.contents.images[n].contents
                    assert im.size == im.width == im.height == size
                    assert im.delay == (60 if animated else 0)
                    assert 0 <= im.xhot < size and 0 <= im.yhot < size
                    image, hot = source["draw"](name, size, n)
                    assert hot == (im.xhot, im.yhot)
                    pixels = C.string_at(im.pixels, size * size * 4)
                    assert pixels == bytes(image.get_data()) and any(pixels)
                    frames.add(pixels)
                assert len(frames) == handle.contents.count
            finally:
                lib.XcursorImagesDestroy(handle)
    assert names == {p.name for p in cursors.iterdir()}
    print(f"Checked {len(names)} cursor names at {len(source['SIZES'])} sizes.")


if __name__ == "__main__":
    verify(Path(sys.argv[1]))

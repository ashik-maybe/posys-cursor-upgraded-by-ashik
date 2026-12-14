"""Cursor file parsing/building library.

Handles Windows .cur/.ani (BMP-DIB, 1bpp and 32bpp frames, plus PNG frames)
and Xcursor output. Pure stdlib + Pillow for resize/PNG decode only.
"""

import io
import struct

from PIL import Image

PNG_SIG = b"\x89PNG\r\n\x1a\n"


def parse_cur(data):
    """Return list of frame dicts: size, hotspot (x,y), image bytes."""
    _res, _typ, count = struct.unpack_from("<HHH", data, 0)
    frames = []
    for i in range(count):
        w, h, _cc, _rsv, x, y, sz, off = struct.unpack_from(
            "<BBBBHHII", data, 6 + i * 16
        )
        frames.append(
            {
                "size": w or 256,
                "width": w or 256,
                "height": h or 256,
                "hotspot": (x, y),
                "image": data[off : off + sz],
            }
        )
    return frames


def _decode_dib(img, width, height):
    """Decode a BMP-DIB frame (1bpp or 32bpp XOR+AND) to RGBA Pillow image."""
    hdr_size, _w, dib_h, _planes, bits = struct.unpack_from("<IiiHH", img, 0)
    assert abs(dib_h) == 2 * height, (dib_h, height)
    rows_xor = height
    if bits == 32:
        palette = []
        xor_off = hdr_size
        row_bytes = width * 4
        px = []
        for r in range(rows_xor - 1, -1, -1):
            base = xor_off + r * row_bytes
            for c in range(width):
                b, g, rr, a = img[base + c * 4 : base + c * 4 + 4]
                px.append((rr, g, b, a))
        and_off = xor_off + row_bytes * height
        and_row = ((width + 31) // 32) * 4
        out = []
        for r in range(height):
            arow = img[
                and_off + (height - 1 - r) * and_row : and_off + (height - r) * and_row
            ]
            for c in range(width):
                bit = (arow[c // 8] >> (7 - (c % 8))) & 1
                p = px[r * width + c]
                # AND=1 -> transparent; AND=0 -> opaque if alpha byte unused(0)
                a = 0 if bit else (p[3] if p[3] else 255)
                out.append((p[0], p[1], p[2], a))
        im = Image.new("RGBA", (width, height))
        im.putdata(out)
        return im
    if bits == 1:
        pal = []
        for i in range(2):
            b, g, r, _a = img[hdr_size + i * 4 : hdr_size + i * 4 + 4]
            pal.append((r, g, b, 255))
        xor_off = hdr_size + 8
        row_bytes = ((width + 31) // 32) * 4
        and_off = xor_off + row_bytes * height
        out = []
        for r in range(height):
            src_r = height - 1 - r
            xrow = img[xor_off + src_r * row_bytes : xor_off + (src_r + 1) * row_bytes]
            arow = img[
                and_off + src_r * and_row_pad(width) : and_off
                + (src_r + 1) * and_row_pad(width)
            ]
            for c in range(width):
                bit = (arow[c // 8] >> (7 - (c % 8))) & 1
                if bit:
                    out.append((0, 0, 0, 0))
                else:
                    idx = (xrow[c // 8] >> (7 - (c % 8))) & 1
                    out.append(pal[idx])
        im = Image.new("RGBA", (width, height))
        im.putdata(out)
        return im
    raise ValueError(f"unsupported DIB bitcount {bits}")


def and_row_pad(width):
    return ((width + 31) // 32) * 4


def decode_frame(frame):
    """Pillow RGBA image for a parse_cur frame dict."""
    img = frame["image"]
    if img[:8] == PNG_SIG:
        im = Image.open(io.BytesIO(img))
        im.load()
        return im.convert("RGBA").copy()
    return _decode_dib(img, frame["width"], frame["height"])


def _encode_dib32(im):
    """RGBA Pillow image -> 32bpp BMP-DIB bytes (XOR BGRA bottom-up + AND)."""
    width, height = im.size
    px = im.convert("RGBA")
    data = px.tobytes()
    xor = bytearray()
    for r in range(height - 1, -1, -1):
        row = data[r * width * 4 : (r + 1) * width * 4]
        for c in range(width):
            rr, g, b, a = row[c * 4 : c * 4 + 4]
            xor += bytes((b, g, rr, a))
    and_row = ((width + 31) // 32) * 4
    andmask = bytearray()
    alphas = px.split()[3].tobytes()
    for r in range(height - 1, -1, -1):
        row = bytearray(and_row)
        for c in range(width):
            if alphas[r * width + c] == 0:
                row[c // 8] |= 1 << (7 - (c % 8))
        andmask += row
    header = struct.pack(
        "<IiiHHIIiiII",
        40,
        width,
        height * 2,
        1,
        32,
        0,
        len(xor) + len(andmask),
        0,
        0,
        0,
        0,
    )
    return header + bytes(xor) + bytes(andmask)


def _encode_png(im):
    buf = io.BytesIO()
    im.convert("RGBA").save(buf, format="PNG")
    return buf.getvalue()


def write_cur(frames, png_threshold=192):
    """frames: list of (Pillow RGBA image, hotspot (x,y)). Sizes from images.

    Sizes >= png_threshold are PNG-compressed (Vista+); smaller stay BMP-DIB
    for maximum (XP-era) compatibility, matching upstream file conventions.
    """
    count = len(frames)
    header = struct.pack("<HHH", 0, 2, count)
    entries = b""
    blobs = []
    offset = 6 + count * 16
    for im, hot in frames:
        w, h = im.size
        dib = _encode_png(im) if w >= png_threshold else _encode_dib32(im)
        entries += struct.pack(
            "<BBBBHHII", w % 256, h % 256, 0, 0, hot[0], hot[1], len(dib), offset
        )
        blobs.append(dib)
        offset += len(dib)
    return header + entries + b"".join(blobs)


def parse_ani(data):
    """Return (list of per-frame cur bytes, list of rates ms)."""
    assert data[:4] == b"RIFF" and data[8:12] == b"ACON"
    pos = 12
    anih = None
    fram = b""
    rate = []
    while pos + 8 <= len(data):
        cid = data[pos : pos + 4]
        sz = struct.unpack_from("<I", data, pos + 4)[0]
        body = data[pos + 8 : pos + 8 + sz]
        if cid == b"anih":
            vals = struct.unpack(
                "<%dI" % (len(body) // 4), body[: len(body) - len(body) % 4]
            )
            anih = list(vals) + [0] * (10 - len(vals))
        elif cid == b"LIST" and body[:4] == b"fram":
            fram = _parse_fram_list(body[4:])
        elif cid == b"fram":
            fram += body
        elif cid == b"rate":
            rate = list(struct.unpack("<%dI" % (sz // 4), body))
        pos += 8 + sz + (sz & 1)
    nframes = anih[1]
    default_rate = anih[7] or 33
    if isinstance(fram, list):
        frames = fram[:nframes]
    else:
        frames = []
        off = 0
        for _i in range(nframes):
            _r, _t, count = struct.unpack_from("<HHH", fram, off)
            extent = 0
            for j in range(count):
                _w, _h, _c, _v, _x, _y, sz, ioff = struct.unpack_from(
                    "<BBBBHHII", fram, off + 6 + j * 16
                )
                extent = max(extent, ioff + sz)
            frames.append(fram[off : off + extent])
            off += extent
    if not rate or len(rate) < len(frames):
        # anih nRate is in jiffies (1/60s) when no rate chunk (value 2 -> 33ms,
        # matching existing win2xcur conversions). Prefer explicit rate chunk.
        rate_ms = (
            round(default_rate * 1000 / 60) if 0 < default_rate < 100 else default_rate
        )
        rate = (rate + [rate_ms] * len(frames))[: len(frames)]
    return frames, rate


def _parse_fram_list(payload):
    frames = []
    pos = 0
    while pos + 8 <= len(payload):
        cid = payload[pos : pos + 4]
        sz = struct.unpack_from("<I", payload, pos + 4)[0]
        if cid == b"icon":
            frames.append(payload[pos + 8 : pos + 8 + sz])
        pos += 8 + sz + (sz & 1)
    return frames


def write_ani(frame_curs, rates):
    """frame_curs: list of .cur bytes (one frame each); rates in ms."""
    steps = len(frame_curs)
    avg_jiffies = round((sum(rates) / len(rates)) * 60 / 1000) if rates else 2
    anih = struct.pack("<9I", 36, steps, steps, 0, 0, 0, 0, avg_jiffies, 1)
    fram_payload = b""
    for cur in frame_curs:
        fram_payload += b"icon" + struct.pack("<I", len(cur)) + cur
        if len(cur) % 2:
            fram_payload += b"\x00"
    list_payload = b"fram" + fram_payload
    chunks = b"anih" + struct.pack("<I", len(anih)) + anih
    chunks += b"LIST" + struct.pack("<I", len(list_payload)) + list_payload
    if len(list_payload) % 2:
        chunks += b"\x00"
    rate_payload = struct.pack("<%dI" % len(rates), *rates)
    chunks += b"rate" + struct.pack("<I", len(rate_payload)) + rate_payload
    riff = b"RIFF" + struct.pack("<I", 4 + len(chunks)) + b"ACON" + chunks
    return riff


def write_xcursor(images):
    """images: list of (Pillow RGBA image, hotspot (x,y), delay_ms).

    subtype = nominal size (image width). delay 0 for static.
    """
    n = len(images)
    header_size = 16
    toc_size = n * 12
    chunks = []
    offset = header_size + toc_size
    toc = b""
    body = b""
    for im, hot, delay in images:
        w, h = im.size
        toc += struct.pack("<III", 0xFFFD0002, w, offset)
        # to ARGB uint32 LE (bytes B,G,R,A per pixel) via channel merge
        rgba = im.convert("RGBA")
        b_ch, g_ch, r_ch, a_ch = rgba.split()
        argb = Image.merge("RGBA", (b_ch, g_ch, r_ch, a_ch)).tobytes()
        chunk_head = struct.pack(
            "<9I", 36, 0xFFFD0002, w, 1, w, h, hot[0], hot[1], delay
        )
        chunk = chunk_head + bytes(argb)
        chunks.append(chunk)
        body += chunk
        offset += len(chunk)
    header = struct.pack("<4I", 0x72756358, 16, 0x00010000, n)
    return header + toc + body

# -*- coding: utf-8 -*-
"""云端真实渲染作业：纯标准库生成确定性 PNG 帧，零 WB 积分、零本地渲染。"""
import os, json, zlib, struct

jid = os.environ.get("CLOUD_JOB_ID", "local-probe")
out = os.environ.get("CLOUD_RESULT_DIR", ".")
W, H = 640, 360
raw = bytearray()
for y in range(H):
    raw.append(0)
    for x in range(W):
        r = (x * 255) // W
        g = (y * 255) // H
        b = ((x + y) * 127) // (W + H)
        if ((x - 320) ** 2 + (y - 180) ** 2) ** 0.5 < 90:
            r, g, b = 240, 90, 60
        raw.extend((r, g, b))

def chunk(t, d):
    return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)

sig = bytes([137, 80, 78, 71, 13, 10, 26, 10])
png = (sig + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(bytes(raw), 6)) + chunk(b"IEND", b""))
with open(os.path.join(out, "frame.png"), "wb") as f:
    f.write(png)
with open(os.path.join(out, "render_meta.json"), "w", encoding="utf-8") as f:
    json.dump({"job_id": jid, "renderer": "cloud-python-stdlib", "pixels": W * H,
               "bytes": len(png), "host": "github-actions"}, f, indent=2)
print("CLOUD_RENDER_OK", jid, len(png))

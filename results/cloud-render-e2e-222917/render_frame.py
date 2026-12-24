import os, json, zlib, struct, time
jid=os.environ["CLOUD_JOB_ID"]
out=os.environ["CLOUD_RESULT_DIR"]
W,H=640,360
raw=bytearray()
for y in range(H):
    raw.append(0)
    for x in range(W):
        r=(x*255)//W; g=(y*255)//H; b=((x+y)*127)//(W+H)
        if ((x-320)**2+(y-180)**2)**0.5 < 90: r,g,b=240,90,60
        raw.extend((r,g,b))
def chunk(t,d):
    return struct.pack(">I",len(d))+t+d+struct.pack(">I",zlib.crc32(t+d)&0xffffffff)
png=b"PNG

"+chunk(b"IHDR",struct.pack(">IIBBBBB",W,H,8,2,0,0,0))+chunk(b"IDAT",zlib.compress(bytes(raw),6))+chunk(b"IEND",b"")
open(os.path.join(out,"frame.png"),"wb").write(png)
open(os.path.join(out,"render_meta.json"),"w").write(json.dumps({"job_id":jid,"renderer":"cloud-python-stdlib","pixels":W*H,"bytes":len(png),"host":"github-actions"},indent=2))
print("CLOUD_RENDER_OK",jid,len(png))

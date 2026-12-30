"""Render the optional README animation and vertical reel. Requires Pillow, FFmpeg and Windows fonts."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
import subprocess
import sys
import math

ROOT = Path(__file__).resolve().parents[1]
MEDIA = ROOT / "media"
MEDIA.mkdir(exist_ok=True)
lines = subprocess.check_output([sys.executable, ROOT / "yours-yesterday/scripts/yy.py", "demo"]).decode().splitlines()
assert lines[-1].startswith("CHANGED")
PAPER, INK, RUST, MUTED = "#fbf6e9", "#103d34", "#c2431f", "#527065"
GREEN, PEACH = "#bce8bd", "#ffab85"


@lru_cache(None)
def font(face, size):
    return ImageFont.truetype("C:/Windows/Fonts/" + face + ".ttf", size)


def label(d, x, y, value, size, color=INK, face="segoeui", anchor="lt"):
    d.text((x, y), value, fill=color, font=font(face, size), anchor=anchor)


def ease(t):
    return 1 - (1 - min(1, max(0, t))) ** 3


def envelope(d, x, y, w, body=RUST):
    h = int(w * .71)
    d.rounded_rectangle((x, y, x+w, y+h), w//8, body)
    d.line([(x+5, y+7), (x+w//2, y+h*.6), (x+w-5, y+7)], PAPER, max(3, w//30))


def card(i, t):
    im = Image.new("RGB", (900, 565), "#fffdf6")
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 900, 8), RUST)
    label(d, 44, 47, ["01    /    SAVE", "02    /    CHANGE", "03    /    RESUME", "04    /    REVIEW"][i], 28, RUST, "segoeuib")
    label(d, 850, 47, "CHECKOUT.PY", 28, MUTED, "consola", "rt")
    d.line((44, 110, 852, 110), "#c5d2c1", 2)
    cmd = ['save "Refunds use cents"', "checkout.py", "resume", "dashboard"][i]
    label(d, 45, 156, ("> "+cmd)[:int(46*t)+2], 44, INK, "consolab")
    values = [
        ['--next "Test split payments"', '--file checkout.py', lines[0].split(" · ")[1]],
        ["−  fee = 25", "+  fee = 30", "File edited after saving"],
        [lines[2].split(" · ")[1], lines[3], lines[4]],
        ["Search your notes", "Filter checkpoints", "Open the local HTML file"]
    ][i]
    for j, value in enumerate(values):
        step = ease((t-.48-j*.35)*2.8)
        if step <= 0:
            continue
        y = int(260+j*90+18*(1-step))
        if j == 2:
            d.rounded_rectangle((40, y-16, 850, y+53), 12, "#fde4d5" if i==2 else "#e3f1df")
        label(d, 57, y, value, 41, RUST if (i,j) in [(2,2),(1,0)] else INK, "consolab" if j==2 else "consola")
    return im


def frame(seconds, wide):
    w, h = (1260, 620) if wide else (1080, 1920)
    step = min(int(seconds/4), 4)
    t = seconds - step*4
    bg = INK if step in (0,2,4) else PAPER
    fg = PAPER if bg == INK else INK
    accent = PEACH if bg == INK else RUST
    im = Image.new("RGB", (w,h), bg)
    d = ImageDraw.Draw(im)
    x, y = (55, 56) if wide else (84, 210)
    envelope(d,x,y,58)
    label(d,x+78,y+1,"Yours, Yesterday",38,fg,"georgiaz")
    title = [("New chat,", "same task."), ("Something", "changed."), ("Where", "were we?"), ("Your notes,", "offline."), ("Try it in", "one command.")][step]
    size = (62 if step!=4 else 53) if wide else (115 if step!=4 else 100)
    baseline = (185 if wide else 410) + int(38*(1-ease(t*2)))
    label(d,x,baseline,title[0],size,fg,"georgia")
    label(d,x,baseline+int(size*1.15),title[1],size,accent,"georgiai")
    sub = ["Save a handoff.", "The file was edited.", "Recheck the file first.", "Search by keyword.", "No account needed."][step]
    label(d,x,410 if wide else 720,sub,31 if wide else 48,fg)
    if step < 4:
        pane = card(step,t) if step!=3 else preview.copy()
    else:
        pane = Image.new("RGB",(900,565),PAPER)
        q = ImageDraw.Draw(pane)
        envelope(q,385,65,130)
        label(q,450,232,"Yours, Yesterday",65,INK,"georgiaz","mt")
        label(q,450,342,"python yy.py demo"[:int(18*t)+1],54,RUST,"consolab","mt")
        label(q,450,458,"Run in the skill’s scripts folder",34,INK,"segoeui","mt")
    width = 675 if wide else 914
    height = round(width*pane.height/pane.width)
    pane = pane.resize((width,height),Image.Resampling.LANCZOS)
    left = 532 if wide else 83
    top = int((h-height)/2 if wide else 890) + int(65*(1-ease(t*2.1)))
    d.rounded_rectangle((left+8,top+10,left+width+8,top+height+10),10,"#092b26" if bg==INK else "#d4d5bf")
    im.paste(pane,(left,top))
    if not wide:
        label(d,84,1555,"ANTIGRAVITY    /    LOCAL DEMO",28,fg,"segoeuib")
    yy = 536 if wide else 1630
    total = 412 if wide else 895
    for i in range(5):
        start=x+i*total//5
        end=start+total//5-10
        d.rounded_rectangle((start,yy,end,yy+7),3,MUTED if bg==INK else "#dfdecd")
        if i<=step:
            d.rounded_rectangle((start,yy,start+int((end-start)*(1 if i<step else t/4)),yy+7),3,accent)
    return im


preview=Image.open(ROOT / "example.png").convert("RGB")
for wide in (True, False):
    fps = 8 if wide else 24
    output = MEDIA / ("demo.gif" if wide else "yours-yesterday.mp4")
    options = (["-filter_complex","scale=840:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96[p];[b][p]paletteuse=dither=bayer:bayer_scale=4","-loop","0"]
               if wide else ["-c:v","libx264","-preset","veryfast","-crf","17","-pix_fmt","yuv420p","-movflags","+faststart"])
    proc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1260x620" if wide else "1080x1920","-r",str(fps),"-i","-",*options,output],stdin=subprocess.PIPE)
    for n in range(20*fps):
        image=frame(n/fps,wide)
        proc.stdin.write(image.tobytes())
    proc.stdin.close()
    if proc.wait():
        raise RuntimeError("FFmpeg failed")
    print(output.name,output.stat().st_size)

import json, sys
from PIL import Image, ImageDraw, ImageFont
W, H, M = 1072, 1448, 48
D = "/usr/share/fonts/opentype/inter/"
def F(w, s): return ImageFont.truetype(D + f"Inter-{w}.otf", s)
data = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "data.json", encoding="utf-8"))
out = sys.argv[2] if len(sys.argv) > 2 else "kindle.png"
im = Image.new("L", (W, H), 255); d = ImageDraw.Draw(im)
def fit(t, f, mw):
    if d.textlength(t, font=f) <= mw: return t
    while t and d.textlength(t + "…", font=f) > mw: t = t[:-1]
    return t + "…"
def rtext(x, y, t, f, fill=0): d.text((x - d.textlength(t, font=f), y), t, font=f, fill=fill)
def rule(y, w=4): d.rectangle([M, y, W - M, y + w - 1], fill=0)
def bar(x, y, w, h, pct, ticks=0):
    d.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, outline=0, width=4, fill=255)
    fw = max(h, int(w * pct / 100)) if pct else 0
    if pct is not None and fw: d.rounded_rectangle([x, y, x + fw, y + h], radius=h // 2, fill=0)
    for i in range(1, ticks + 1):
        tx = x + w * i // (ticks + 1); d.line([tx, y + h + 6, tx, y + h + 22], fill=120, width=3)
def head(y, title, right=""):
    d.text((M, y), title, font=F("Bold", 30), fill=0)
    if right: rtext(W - M, y + 4, right, F("Regular", 26), 110)
    rule(y + 46, 3); return y + 62
d.text((M, 34), "Claude", font=F("Black", 64), fill=0)
rtext(W - M, 34, f"CẬP NHẬT · {data['updated']}", F("Bold", 28))
rule(120, 6)
wip = data.get("wip", []); wmore = data.get("wip_more", 0)
d.text((M, 140), "ĐANG LÀM DỞ VỚI CLAUDE", font=F("Black", 40), fill=0)
rtext(W - M, 150, f"{len(wip) + wmore} việc", F("Regular", 28), 110)
y = 204
cols = 1 if len(wip) <= 5 else 2
if cols == 1:
    for i, w_ in enumerate(wip):
        d.rounded_rectangle([M, y + 4, M + 44, y + 48], radius=10, fill=0)
        n = str(i + 1); f = F("Black", 28); d.text((M + 22 - d.textlength(n, font=f) / 2, y + 8), n, font=f, fill=255)
        d.text((M + 62, y), fit(w_["t"], F("Bold", 32), W - 2 * M - 62), font=F("Bold", 32), fill=0)
        d.text((M + 62, y + 38), fit("→ " + w_["next"], F("Regular", 24), W - 2 * M - 62), font=F("Regular", 24), fill=80)
        y += 76
else:
    cw = (W - 2 * M - 30) // 2; rows = min(6, (len(wip) + 1) // 2); shown = wip[:rows * 2]
    for i, w_ in enumerate(shown):
        c, r = i // rows, i % rows; x = M + c * (cw + 30); yy = y + r * 62
        d.rounded_rectangle([x, yy + 3, x + 34, yy + 37], radius=8, fill=0)
        n = str(i + 1); f = F("Black", 22); d.text((x + 17 - d.textlength(n, font=f) / 2, yy + 7), n, font=f, fill=255)
        d.text((x + 46, yy), fit(w_["t"], F("Bold", 26), cw - 46), font=F("Bold", 26), fill=0)
        d.text((x + 46, yy + 32), fit("→ " + w_["next"], F("Regular", 20), cw - 46), font=F("Regular", 20), fill=80)
    d.line([M + cw + 15, y, M + cw + 15, y + rows * 62 - 8], fill=160, width=2)
    y += rows * 62 + 4
extra = wmore + max(0, len(wip) - (5 if cols == 1 else 12))
if extra: d.text((M, y - 6), f"+ {extra} việc nữa", font=F("Regular", 22), fill=110); y += 22
y = max(y + 24, 584)
wx = data["weather"]
d.text((M, y - 4), f"{wx['temp']}", font=F("Black", 66), fill=0)
tx = M + d.textlength(f"{wx['temp']}", font=F("Black", 66)) + 28
d.text((tx, y + 4), fit(wx["desc"], F("Bold", 34), 420), font=F("Bold", 34), fill=0)
d.text((tx, y + 46), wx.get("place", "Hà Nội"), font=F("Regular", 24), fill=110)
rtext(W - M, y - 2, f"AQI {wx['aqi']}", F("Black", 52))
rtext(W - M, y + 54, wx.get("aqi_label", "chất lượng không khí"), F("Regular", 24), 110)
y += 116
# Claude jobs
s = data["sessions"]; jobs = data["claude_jobs"]
bad = sum(1 for j in jobs if j["state"] != "ok")
y = head(y, "CLAUDE ĐANG LÀM", f"{len(jobs)} tác vụ · {s['running']} phiên chạy · {bad} lỗi")
for j in jobs:
    ok = j["state"] == "ok"
    d.ellipse([M, y + 12, M + 24, y + 36], fill=0 if ok else 255, outline=0, width=4)
    d.text((M + 42, y + 4), fit(j["name"], F("Medium", 30), 520), font=F("Medium", 30), fill=0)
    rtext(W - M, y + 8, f"xong {j['last']} · tiếp {j['next']}" if ok else f"LỖI · {j['last']}", F("Regular", 24), 90)
    y += 46
y += 10
un = data["unread"]
y = head(y, "BẢN TIN CHƯA ĐỌC", f"{len(un)} thư")
for n in un[:3]:
    d.rectangle([M, y + 12, M + 22, y + 34], fill=0)
    d.text((M + 42, y + 2), fit(n["title"], F("Medium", 28), 700), font=F("Medium", 28), fill=0)
    rtext(W - M, y + 8, n["from"], F("Regular", 22), 110); y += 44
y += 10
if data["tasks"]: y = head(y, "VIỆC CẦN LÀM", f"{len(data['tasks']) + data['tasks_more']} việc")
for t in data["tasks"][:3]:
    d.rounded_rectangle([M, y + 6, M + 30, y + 36], radius=6, outline=0, width=4)
    d.text((M + 48, y + 4), fit(t["t"], F("Regular", 28), 640), font=F("Regular", 28), fill=0)
    f = F("Bold", 22); tw = d.textlength(t["tag"], font=f) + 30; hot = t["tag"] in ("Quá hạn", "Hôm nay")
    d.rounded_rectangle([W - M - tw, y + 6, W - M, y + 38], radius=16, fill=0 if hot else 255, outline=0, width=3)
    d.text((W - M - tw + 15, y + 9), t["tag"], font=f, fill=255 if hot else 0); y += 44
if data["tasks_more"]: d.text((M, y), f"+ {data['tasks_more'] + len(data['tasks']) - 3} việc nữa", font=F("Regular", 24), fill=110); y += 38
y += 10 if data["tasks"] else 0
# calendar two columns
col = (W - 2 * M - 30) // 2
for i, (title, ev) in enumerate((("HÔM NAY", data["today"]), ("NGÀY MAI", data["tomorrow"]))):
    x = M + i * (col + 30); yy = y
    d.text((x, yy), title, font=F("Bold", 30), fill=0); d.rectangle([x, yy + 42, x + col, yy + 44], fill=0); yy += 56
    for e in ev[:3]:
        d.text((x, yy), e["time"], font=F("Bold", 27), fill=0)
        d.text((x + 92, yy), fit(e["t"], F("Regular", 27), col - 96), font=F("Regular", 27), fill=40); yy += 42
    if not ev: d.text((x, yy), "Không có sự kiện", font=F("Regular", 27), fill=120)
w = data["weather"]
im.save(out); print("ok", out)

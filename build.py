"""ridersensetr: ilk 10 karusel, v2 (ferah dil).
Açık zemin, bol boşluk, slayt başına tek görsel + tek cümle. Gölge/VHS yok.
Kullanım: python3 build.py <scratchpad yolu> [01 02 ...]
Çıktı: <slug>/v2-NN.png, caption.txt, slides.html; posts.json
"""
import sys, pathlib, json, math, random

SCR = pathlib.Path(sys.argv[1])
OUT = pathlib.Path(__file__).parent
MT07 = ((SCR / 'canvas/mt07.jpg').as_uri(), 1920, 1440)
ROAD = ((SCR / 'artifact-files/f80e4b5b-cbba-44ac-8700-8de54009d7d8/2fa6bc45af15ad4c5d09ecb7817fbc49.jpg').as_uri(), 1920, 1275)
HELM = ((SCR / 'canvas/helmet_cut.png').as_uri(), 1400, 1387)
CR_MT = 'Foto: Chanokchon, CC BY-SA 4.0'
CR_RD = 'Foto: shankar s., CC BY 2.0'
CR_HE = 'Foto: Ashley Pomeroy, CC BY-SA 4.0'

PAPER, MIST, INK, SUB, LINE = '#f7f8f4', '#e9ece4', '#0f110d', '#5d6258', '#d3d8cc'
LIME, ORANGE, BLUE, SKY = '#d4ff3a', '#ff8c2b', '#3d8ed3', '#dcebf7'

CSS = f"""
*{{box-sizing:border-box}} body{{margin:0;background:#999}}
.s{{position:relative;width:1080px;height:1350px;overflow:hidden;font-family:Saira,sans-serif;color:{INK};margin-bottom:20px}}
.d{{font-family:'Saira Extra Condensed',sans-serif;font-weight:800;letter-spacing:-0.005em;line-height:.9}}
.hl{{background:linear-gradient(transparent 60%, {LIME} 60%, {LIME} 92%, transparent 92%);padding:0 6px;margin:0 -6px}}
.ab{{position:absolute}}
.chip{{display:inline-flex;align-items:center;gap:12px;height:64px;padding:0 28px;border-radius:32px;font-weight:600;font-size:28px;white-space:nowrap}}
"""

# ---------- çerçeve ----------
def frame(bg, label, idx, n, inner, credit=''):
    dots = ''.join(
        f'<span style="display:inline-block;height:10px;border-radius:5px;width:{44 if i == idx else 10}px;background:{INK if i == idx else LINE}"></span>'
        for i in range(1, n + 1))
    return f"""<section class="s" style="background:{bg}">
<div class="ab" style="left:56px;right:56px;top:50px;display:flex;justify-content:space-between;align-items:center">
<span style="font-weight:700;font-size:26px">@ridersensetr</span>
<span style="display:flex;align-items:center;gap:12px;font-weight:500;font-size:24px;color:{SUB}"><i style="width:14px;height:14px;border-radius:7px;background:{LIME};box-shadow:0 0 0 2px {INK} inset"></i>{label}</span></div>
{inner}
<div class="ab" style="left:56px;right:56px;bottom:46px;display:flex;justify-content:space-between;align-items:center">
<span style="display:flex;gap:8px;align-items:center">{dots}</span>
<span style="font-weight:500;font-size:18px;color:{SUB}">{credit}</span></div>
</section>"""

def crop(img, x, y, w, h, fx, fy, scale=1.0, r=40, filt='none', extra=''):
    """img'i (fx,fy) odak noktası çerçevenin ortasına gelecek şekilde kırp."""
    src, iw, ih = img
    W = w * scale
    H = W * ih / iw
    if H < h:
        H = h; W = H * iw / ih
    ox = min(0, max(w - W, w / 2 - fx * W))
    oy = min(0, max(h - H, h / 2 - fy * H))
    return (f'<div class="ab" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:{r}px;overflow:hidden;'
            f'background:url({src}) no-repeat;background-size:{W:.0f}px {H:.0f}px;background-position:{ox:.0f}px {oy:.0f}px;filter:{filt};{extra}"></div>')

def text_block(num, title, sentence, top=905, tsize=112):
    n = f'<span class="d" style="font-size:44px;color:{SUB};margin-bottom:14px;display:block">{num}</span>' if num else ''
    t = f'<h2 class="d" style="margin:0 0 24px;font-size:{tsize}px">{title}</h2>' if title else ''
    return f"""<div class="ab" style="left:56px;right:56px;top:{top}px">{n}{t}
<p style="margin:0;font-weight:400;font-size:36px;line-height:1.38;color:{SUB};max-width:900px">{sentence}</p></div>"""

def chip(t, bg=INK, fg=PAPER, extra=''):
    return f'<span class="chip" style="background:{bg};color:{fg};{extra}">{t}</span>'

def end(q, sub, accent=LIME):
    return f"""<div class="ab" style="right:-260px;bottom:-200px;width:980px;height:980px;border-radius:50%;background:{accent}"></div>
<div class="ab" style="left:-120px;top:620px;width:240px;height:240px;border-radius:50%;border:3px solid {INK}"></div>
<div class="ab" style="left:56px;right:120px;top:200px">
<h2 class="d" style="margin:0;font-size:132px">{q}</h2>
<p style="margin:32px 0 0;font-size:36px;line-height:1.38;color:{SUB};max-width:720px">{sub}</p></div>
<div class="ab" style="left:56px;bottom:130px;display:flex;flex-direction:column;align-items:flex-start;gap:16px">
{chip('Yorumlara yaz')}
<span style="display:flex;gap:16px">{chip('Kaydet', PAPER, INK, f'box-shadow:0 0 0 2px {INK} inset')}{chip('Paylaş', PAPER, INK, f'box-shadow:0 0 0 2px {INK} inset')}</span></div>"""

def cover(visual, kicker, title, sub, ttop=980, tsize=150):
    return visual + f"""<div class="ab" style="left:56px;right:56px;top:{ttop}px">
<span style="font-weight:600;font-size:24px;letter-spacing:.12em;color:{SUB}">{kicker}</span>
<h1 class="d" style="margin:10px 0 0;font-size:{tsize}px">{title}</h1>
<p style="margin:18px 0 0;font-size:36px;color:{SUB}">{sub}</p></div>"""

def svg(x, y, w, h, body, vb=None):
    vb = vb or f'0 0 {w} {h}'
    return f'<svg class="ab" style="left:{x}px;top:{y}px" width="{w}" height="{h}" viewBox="{vb}" font-family="Saira, sans-serif">{body}</svg>'

def title_top(t, size=112, top=150, sub=''):
    s = f'<p style="margin:20px 0 0;font-size:34px;color:{SUB}">{sub}</p>' if sub else ''
    return f'<div class="ab" style="left:56px;right:56px;top:{top}px"><h2 class="d" style="margin:0;font-size:{size}px">{t}</h2>{s}</div>'

def check(ok):
    if ok:
        return f'<svg width="56" height="56" viewBox="0 0 56 56" style="flex:none"><circle cx="28" cy="28" r="28" fill="{LIME}"/><path d="M16 29 l8 8 l16 -18" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    return f'<svg width="56" height="56" viewBox="0 0 56 56" style="flex:none"><circle cx="28" cy="28" r="26" fill="none" stroke="{INK}" stroke-width="3"/><path d="M19 19 L37 37 M37 19 L19 37" stroke="{INK}" stroke-width="4" stroke-linecap="round"/></svg>'

def row_items(items, ok, size=34):
    return ''.join(f'<div style="display:flex;gap:22px;align-items:center;padding:22px 0;border-top:2px solid {LINE}">{check(ok)}<span style="font-weight:500;font-size:{size}px;line-height:1.25">{t}</span></div>' for t in items)

# ---------- görseller ----------
def gauge(x, y, w=984, kw=54):
    cx, cy, R = 500, 470, 400
    def pt(v, r):
        a = math.radians(180 - v * 3)
        return cx + r * math.cos(a), cy - r * math.sin(a)
    def arc(v0, v1, col, sw=54):
        x0, y0 = pt(v0, R); x1, y1 = pt(v1, R)
        return f'<path d="M{x0:.1f} {y0:.1f} A{R} {R} 0 0 1 {x1:.1f} {y1:.1f}" fill="none" stroke="{col}" stroke-width="{sw}"/>'
    b = arc(0, 10.6, LINE) + arc(11.4, 34.6, LIME) + arc(35.4, 60, MIST)
    for v in range(0, 61, 10):
        x0, y0 = pt(v, R - 50); x1, y1 = pt(v, R - 68)
        tx, ty = pt(v, R - 104)
        b += f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="{INK}" stroke-width="3"/>'
        b += f'<text x="{tx:.1f}" y="{ty:.1f}" text-anchor="middle" dominant-baseline="middle" font-size="28" fill="{SUB}">{v}</text>'
    for v, t in [(5.5, 'A1'), (23, 'A2'), (47.5, 'A')]:
        tx, ty = pt(v, R)
        b += f'<text x="{tx:.1f}" y="{ty:.1f}" text-anchor="middle" dominant-baseline="middle" font-size="30" font-weight="700" fill="{INK}">{t}</text>'
    nx, ny = pt(kw, R - 40)
    b += f'<line x1="{cx}" y1="{cy}" x2="{nx:.1f}" y2="{ny:.1f}" stroke="{ORANGE}" stroke-width="10" stroke-linecap="round"/><circle cx="{cx}" cy="{cy}" r="22" fill="{INK}"/>'
    b += f'<text x="{cx}" y="{cy - 120}" text-anchor="middle" font-family="Saira Extra Condensed" font-weight="800" font-size="150" fill="{INK}">{kw}<tspan font-size="60" dx="10">kW</tspan></text>'
    b += f'<text x="{cx}" y="{cy - 60}" text-anchor="middle" font-size="26" fill="{SUB}">MT-07, standart</text>'
    return svg(x, y, w, int(w * .5), b, '0 0 1000 500')

def chain_svg(n=9, pitch=110, col=INK, roller=LIME):
    b = ''
    for i in range(n):
        x = i * pitch
        if i % 2 == 0:
            b += f'<rect x="{x - 18}" y="-42" width="{pitch + 36}" height="84" rx="42" fill="none" stroke="{col}" stroke-width="18"/>'
        else:
            b += f'<rect x="{x - 6}" y="-30" width="{pitch + 12}" height="60" rx="30" fill="{col}"/>'
    for i in range(n + 1):
        b += f'<circle cx="{i * pitch}" cy="0" r="17" fill="{roller}" stroke="{col}" stroke-width="5"/>'
    return b

def sprocket(cx, cy, r, teeth, col=INK):
    b = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{col}" stroke-width="6"/>'
    for k in range(teeth):
        a = 2 * math.pi * k / teeth
        x0, y0 = cx + r * math.cos(a), cy + r * math.sin(a)
        x1, y1 = cx + (r + 16) * math.cos(a), cy + (r + 16) * math.sin(a)
        b += f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="{col}" stroke-width="10" stroke-linecap="round"/>'
    b += f'<circle cx="{cx}" cy="{cy}" r="{r * .28:.0f}" fill="{col}"/>'
    return b

JACKET = 'M190 70 L300 46 L410 70 L540 150 L600 430 L512 452 L470 262 L466 610 L134 610 L130 262 L88 452 L0 430 L60 150 Z'

def jacket(x, y, scale=1.0, dots=False, tag=None):
    b = f'<path d="{JACKET}" fill="{PAPER}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
    b += f'<path d="M250 52 L300 120 L350 52" fill="none" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/><line x1="300" y1="120" x2="300" y2="610" stroke="{INK}" stroke-width="4" stroke-dasharray="10 10"/>'
    if dots:
        b += f'<rect x="214" y="214" width="172" height="272" rx="30" fill="{LIME}"/><rect x="200" y="200" width="200" height="300" rx="40" fill="none" stroke="{INK}" stroke-width="5" stroke-dasharray="16 12"/>'
        for cx, cy, r in [(112, 150, 40), (488, 150, 40), (62, 330, 34), (538, 330, 34)]:
            b += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{ORANGE}"/>'
    if tag:
        b += f'<line x1="300" y1="120" x2="300" y2="160" stroke="{INK}" stroke-width="3"/><rect x="215" y="160" width="170" height="96" rx="14" fill="{LIME}" stroke="{INK}" stroke-width="4"/><text x="300" y="196" text-anchor="middle" font-size="22" fill="{INK}">EN 17092</text><text x="300" y="242" text-anchor="middle" font-family="Saira Extra Condensed" font-weight="800" font-size="44" fill="{INK}">{tag}</text>'
    return svg(x, y, int(620 * scale), int(600 * scale), b, '-10 30 620 600')

# ---------- içerik ----------
POSTS = []
def post(slug, label, slides, brand):
    POSTS.append(dict(slug=slug, label=label, slides=slides, brand=brand))

OUTL = f'box-shadow:0 0 0 2px {INK} inset'

# ===== 01 Model Dosyası: MT-07 =====
SPEC = lambda n, u, t: f'''<div style="background:{MIST};border-radius:40px;padding:40px 44px;display:flex;flex-direction:column;justify-content:space-between">
<span class="d" style="font-size:150px">{n}<span style="font-size:56px;margin-left:10px">{u}</span></span>
<span style="font-size:30px;color:{SUB}">{t}</span></div>'''
post('01-model-dosyasi-mt07', 'Model Dosyası', [
    (PAPER, cover(crop(MT07, 56, 130, 968, 800, .5, .55, 1.0), 'MODEL DOSYASI · SAYI 01', 'YAMAHA <span class="hl">MT-07</span>', 'Herkesin ilk büyük motoru mu?', ttop=968, tsize=140), CR_MT),
    (PAPER, crop(MT07, 56, 140, 700, 700, .41, .64, 2.6, r=350)
        + f'<div class="ab" style="left:660px;top:250px">{chip("689 cc")}</div><div class="ab" style="left:720px;top:350px">{chip("270° krank", LIME, INK)}</div><div class="ab" style="left:680px;top:450px">{chip("2014", PAPER, INK, OUTL)}</div>'
        + text_block('01', 'NEDEN SEVİLİYOR?', 'İki silindirli CP2 motorun 270° krankı, sesine ve alt devir çekişine V2 karakteri verir.'), CR_MT),
    (PAPER, title_top('RAKAMLARLA', sub='2025 MT-07, Yamaha teknik verileri')
        + f'<div class="ab" style="left:56px;right:56px;top:360px;bottom:150px;display:grid;grid-template-columns:1fr 1fr;grid-template-rows:1fr 1fr;gap:24px">'
        + SPEC('689', 'cc', 'İki silindir, sıvı soğutma') + SPEC('73,4', 'PS', '8.750 dev/dk')
        + SPEC('68', 'Nm', '6.500 dev/dk') + SPEC('805', 'mm', 'Sele yüksekliği') + '</div>', ''),
    (PAPER, title_top('KİME UYAR?')
        + f'<div class="ab" style="left:56px;right:56px;top:320px"><span class="d" style="font-size:56px">UYAR</span><div style="margin-top:16px">{row_items(["İlk büyük motoruna geçen", "Şehirde her gün süren", "Hafta sonu viraj arayan"], True)}</div>'
        + f'<span class="d" style="display:block;margin-top:50px;font-size:56px;color:{SUB}">PEK UYMAZ</span><div style="margin-top:16px">{row_items(["İki kişi, bagajla uzun yol", "Rüzgâr koruması isteyen", "Pist zamanı kovalayan"], False)}</div></div>', ''),
    (PAPER, crop(MT07, 56, 140, 968, 720, .69, .5, 2.2)
        + f'<div class="ab" style="left:96px;top:760px;display:flex;gap:14px">{chip("41 mm ters çatal", PAPER, INK)}{chip("Y-AMT seçeneği", LIME, INK)}</div>'
        + text_block('02', "2025'TE NE DEĞİŞTİ?", 'Y-AMT seçeneğinde debriyaj kolu yok: vitesi ister elle ister otomatik değiştiriyorsun.'), CR_MT),
    (PAPER, gauge(48, 200) + text_block('03', 'A2 İLE OLUR MU?', "Standart hâli 54 kW, A2 sınırı 35 kW. Ancak 35 kW'a kısıtlanmış sürümle.", top=820), ''),
    (PAPER, end('SENİN İLK BÜYÜK MOTORUN NEYDİ?', 'Karşılaştırırken lazım olur, kaydet.'), ''),
], True)

# ===== 02 Ekipman: full face =====
def tile(glyph, text, bg=PAPER):
    return f'''<div style="background:{bg};border-radius:40px;padding:40px;display:flex;flex-direction:column;justify-content:space-between">
<div style="height:150px;display:flex;align-items:center">{glyph}</div><span style="font-weight:500;font-size:34px;line-height:1.25">{text}</span></div>'''
G_TAG = f'<svg width="200" height="120" viewBox="0 0 200 120"><path d="M30 10 H190 V110 H30 L4 60 Z" fill="{LIME}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/><circle cx="34" cy="60" r="8" fill="{PAPER}" stroke="{INK}" stroke-width="3"/><text x="115" y="74" text-anchor="middle" font-family="Saira Extra Condensed" font-weight="800" font-size="44" fill="{INK}">22.06</text></svg>'
G_SHAKE = f'<svg width="200" height="120" viewBox="0 0 200 120"><circle cx="100" cy="60" r="44" fill="{MIST}" stroke="{INK}" stroke-width="4"/><path d="M38 60 h-30 m10 -10 l-10 10 l10 10 M162 60 h30 m-10 -10 l10 10 l-10 10" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg>'
G_VISOR = f'<svg width="200" height="120" viewBox="0 0 200 120"><path d="M10 40 Q100 0 190 40 L180 96 Q100 70 20 96 Z" fill="{SKY}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/><path d="M34 50 Q100 22 166 50 L160 82 Q100 62 40 82 Z" fill="none" stroke="{BLUE}" stroke-width="4" stroke-dasharray="8 7"/></svg>'
G_TIME = f'<svg width="200" height="120" viewBox="0 0 200 120"><circle cx="60" cy="60" r="48" fill="none" stroke="{LINE}" stroke-width="12"/><path d="M60 12 A48 48 0 0 1 108 60" fill="none" stroke="{ORANGE}" stroke-width="12" stroke-linecap="round"/><text x="130" y="80" font-family="Saira Extra Condensed" font-weight="800" font-size="58" fill="{INK}">10′</text></svg>'
def timeline():
    b = f'<line x1="40" y1="120" x2="940" y2="120" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>'
    for i in range(6):
        x = 40 + i * 180
        b += f'<circle cx="{x}" cy="120" r="{34 if i == 5 else 16}" fill="{LIME if i == 5 else PAPER}" stroke="{INK}" stroke-width="5"/>'
        b += f'<text x="{x}" y="206" text-anchor="middle" font-size="30" fill="{SUB}">{i}. yıl</text>'
    b += f'<text x="940" y="54" text-anchor="end" font-weight="700" font-size="32" fill="{INK}">yenileme zamanı</text>'
    return b
post('02-ekipman-full-face', 'Ekipman Masası', [
    (MIST, cover(f'<img class="ab" src="{HELM[0]}" style="left:170px;top:140px;width:740px">', 'EKİPMAN MASASI · KASK', '<span class="hl">FULL FACE</span>', 'Neden, nasıl seçilir, ne zaman değişir?', ttop=940, tsize=180), CR_HE),
    (MIST, f'<img class="ab" src="{HELM[0]}" style="left:230px;top:130px;width:620px">'
        + svg(0, 0, 1080, 900, f'<ellipse cx="700" cy="640" rx="200" ry="120" fill="none" stroke="{ORANGE}" stroke-width="7" stroke-dasharray="18 14"/>')
        + f'<div class="ab" style="left:820px;top:740px">{chip("çene", ORANGE, INK)}</div>'
        + text_block('01', 'NEDEN FULL FACE?', 'Düşüşte en çok darbe alan yerlerden biri çene. Full face onu da kabukla birlikte korur.', top=860), CR_HE),
    (MIST, title_top('ALMADAN ÖNCE<br>4 KONTROL', size=104)
        + f'<div class="ab" style="left:56px;right:56px;top:400px;bottom:140px;display:grid;grid-template-columns:1fr 1fr;grid-template-rows:1fr 1fr;gap:24px">'
        + tile(G_TAG, 'Etikette ECE 22.06') + tile(G_SHAKE, 'Başını sallayınca kaymasın') + tile(G_VISOR, 'Vizör Pinlock uyumlu') + tile(G_TIME, 'Mağazada 10 dk tak') + '</div>', ''),
    (MIST, title_top('ARTI, EKSİ')
        + f'<div class="ab" style="left:56px;right:56px;top:320px;background:{PAPER};border-radius:40px;padding:10px 40px">{row_items(["En bütün koruma", "Daha az rüzgâr sesi", "Yüksek hızda daha sakin"], True).replace(f"border-top:2px solid {LINE}", "border-top:none", 1)}</div>'
        + f'<div class="ab" style="left:56px;right:56px;top:760px;padding:0 40px">{row_items(["Yazın daha sıcak", "Molada su içmek zor", "Gözlükle takmak zor olabilir"], False).replace(f"border-top:2px solid {LINE}", "border-top:none", 1)}</div>', ''),
    (MIST, f'<div class="ab" style="left:56px;top:160px">{chip("Darbe aldıysa: hemen", ORANGE, INK)}</div>' + svg(50, 340, 980, 240, timeline(), '0 0 980 240')
        + text_block('02', 'NE ZAMAN DEĞİŞİR?', 'Darbe aldıysa dışı sağlam görünse de değiştir; içteki köpük ezilmiştir. Almadıysa 5 yılda bir yenilemek yaygın öneri.', top=700), ''),
    (PAPER, end('SEN HANGİSİNİ TAKIYORSUN?', 'Full face, modüler ya da jet. Sıradaki sayfa: modüler.'), ''),
], True)

# ===== 03 Yol Notu: ilk soğuk sabah =====
def pressure_dial():
    cx, cy, R = 300, 300, 240
    b = f'<circle cx="{cx}" cy="{cy}" r="{R + 30}" fill="{PAPER}" stroke="{INK}" stroke-width="6"/>'
    for k in range(0, 41):
        a = math.radians(225 - k * 270 / 40)
        r0 = R - (30 if k % 10 == 0 else 14)
        b += f'<line x1="{cx + R * math.cos(a):.1f}" y1="{cy - R * math.sin(a):.1f}" x2="{cx + r0 * math.cos(a):.1f}" y2="{cy - r0 * math.sin(a):.1f}" stroke="{INK}" stroke-width="{5 if k % 10 == 0 else 2}"/>'
    for k, v in zip(range(0, 41, 10), '01234'):
        a = math.radians(225 - k * 270 / 40)
        b += f'<text x="{cx + (R - 62) * math.cos(a):.1f}" y="{cy - (R - 62) * math.sin(a):.1f}" text-anchor="middle" dominant-baseline="middle" font-size="30" fill="{SUB}">{v}</text>'
    def needle(v, col, w):
        a = math.radians(225 - v * 270 / 4)
        return f'<line x1="{cx}" y1="{cy}" x2="{cx + (R - 40) * math.cos(a):.1f}" y2="{cy - (R - 40) * math.sin(a):.1f}" stroke="{col}" stroke-width="{w}" stroke-linecap="round"/>'
    b += needle(2.5, LINE, 10) + needle(2.2, BLUE, 10) + f'<circle cx="{cx}" cy="{cy}" r="20" fill="{INK}"/><text x="{cx}" y="{cy + 130}" text-anchor="middle" font-size="30" font-weight="600" fill="{INK}">bar</text>'
    return b
def layers():
    rows = [('Rüzgâr kesen mont', INK, PAPER), ('Polar', BLUE, PAPER), ('Termal içlik', SKY, INK)]
    return ''.join(f'<div class="ab" style="left:{56 + i * 70}px;right:{56 + i * 70}px;top:{170 + i * 190}px;height:300px;border-radius:44px;background:{bg};color:{fg};padding:34px 44px;font-weight:600;font-size:36px">{t}</div>' for i, (t, bg, fg) in enumerate(rows))
def visor():
    return (f'<defs><clipPath id="vz"><path d="M40 170 Q480 -40 920 170 L880 470 Q480 360 80 470 Z"/></clipPath>'
            f'<linearGradient id="fog" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity=".93"/><stop offset=".46" stop-color="#fff" stop-opacity=".85"/><stop offset=".54" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            f'<filter id="bl"><feGaussianBlur stdDeviation="8"/></filter></defs>'
            f'<g clip-path="url(#vz)"><image href="{ROAD[0]}" x="-40" y="-60" width="1040" height="690" preserveAspectRatio="xMidYMid slice"/>'
            f'<rect x="-20" y="-20" width="1000" height="560" fill="url(#fog)" filter="url(#bl)"/></g>'
            f'<path d="M40 170 Q480 -40 920 170 L880 470 Q480 360 80 470 Z" fill="none" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>'
            f'<text x="240" y="290" text-anchor="middle" font-weight="700" font-size="34" fill="{SUB}">buğu</text>')
post('03-yol-notu-soguk-sabah', 'Yol Notu', [
    (PAPER, cover(crop(ROAD, 56, 130, 968, 800, .5, .45, 1.0) + f'<div class="ab" style="left:96px;top:170px">{chip("4 °C", BLUE, PAPER)}</div>',
        'YOL NOTU · SAYI 03', 'İLK <span class="hl">SOĞUK</span> SABAH', 'Kontağı açmadan önce 5 kontrol.', ttop=968, tsize=140), CR_RD),
    (PAPER, svg(150, 160, 600, 600, pressure_dial()) + f'<div class="ab" style="left:720px;top:300px">{chip("−0,1 bar", BLUE, PAPER)}</div><div class="ab" style="left:720px;top:390px">{chip("her −10 °C", PAPER, INK, OUTL)}</div>'
        + text_block('01', 'LASTİK BASINCI', 'Hava 10 °C soğuyunca basınç yaklaşık 0,1 bar düşer. Sabah, lastik soğukken ölç.', top=840), ''),
    (PAPER, crop(ROAD, 56, 140, 968, 720, .47, .66, 2.4) + text_block('02', 'LASTİK ISINSIN', 'Soğuk lastik az tutar. İlk kilometrelerde sert fren ve derin yatış yok.'), CR_RD),
    (PAPER, layers() + text_block('03', 'KATMAN KATMAN', 'Seyirde hissettiğin soğuk, termometredekinden çok daha fazladır.')),
    (PAPER, svg(60, 220, 960, 520, visor()) + text_block('04', 'VİZÖR BUĞUSU', 'Pinlock ya da buğu önleyici sprey. Nefesi aşağı yönlendiren burun parçası da işe yarar.', top=840), CR_RD),
    (PAPER, crop(ROAD, 56, 140, 968, 720, .72, .38, 2.0) + f'<div class="ab" style="left:96px;top:760px;display:flex;gap:14px">{chip("köprü", BLUE, PAPER)}{chip("gölge", PAPER, INK)}</div>'
        + text_block('05', 'GÖLGEDEKİ VİRAJ', 'İlk donan yerler. Parlak asfalt görürsen ani fren ve gaz yok, motoru dik tut.'), CR_RD),
    (PAPER, end('KAÇ DERECEDE MOTORU BIRAKIYORSUN?', 'Kış sürüşü serisi devam edecek.', SKY), ''),
], False)

# ===== 04 Bir Bakışta: A2 =====
def kw_bar():
    s = 15.5
    b = ''
    for v0, v1, col, t in [(0, 11, LINE, 'A1'), (11, 35, LIME, 'A2'), (35, 60, MIST, 'A')]:
        b += f'<rect x="{v0 * s + 2}" y="120" width="{(v1 - v0) * s - 4}" height="110" rx="20" fill="{col}"/><text x="{(v0 + v1) / 2 * s}" y="192" text-anchor="middle" font-family="Saira Extra Condensed" font-weight="800" font-size="56" fill="{INK}">{t}</text>'
    for v in range(0, 61, 10):
        b += f'<text x="{v * s}" y="284" text-anchor="middle" font-size="26" fill="{SUB}">{v}</text>'
    for v, t, col in [(35, '35 kW sürüm', INK), (54, 'MT-07 · 54', ORANGE)]:
        b += f'<line x1="{v * s}" y1="70" x2="{v * s}" y2="244" stroke="{col}" stroke-width="6"/><circle cx="{v * s}" cy="64" r="12" fill="{col}"/><text x="{v * s}" y="36" text-anchor="middle" font-weight="700" font-size="28" fill="{col}">{t}</text>'
    b += f'<text x="940" y="320" text-anchor="end" font-size="24" fill="{SUB}">kW</text>'
    return b
post('04-bir-bakista-a2', 'Bir Bakışta', [
    (PAPER, gauge(48, 190) + f'''<div class="ab" style="left:56px;right:56px;top:830px">
<span style="font-weight:600;font-size:24px;letter-spacing:.12em;color:{SUB}">BİR BAKIŞTA · EHLİYET</span>
<h1 class="d" style="margin:10px 0 0;font-size:140px"><span class="hl">A2</span> EHLİYETLE<br>MT-07 SÜRÜLÜR MÜ?</h1></div>''', ''),
    (PAPER, title_top('A1, A2 VE A') + svg(70, 400, 940, 340, kw_bar(), '-20 0 990 340')
        + text_block('', '', "A1: 125 cc ve 11 kW'a kadar. A2: 35 kW'a kadar. A: güç sınırı yok.<br><span style='font-size:24px'>Kaynak: 2918 sayılı KTK md. 39. Kesin şartlar için güncel mevzuata bak.</span>", top=860), ''),
    (PAPER, crop(MT07, 56, 140, 968, 720, .5, .55, 1.15) + f'<div class="ab" style="left:96px;top:180px">{chip("35 kW sürüm", LIME, INK)}</div>'
        + text_block('01', '35 KW SÜRÜMÜ', "Gücü 35 kW'a sınırlanmış MT-07, A2 ile sürülür. Türkiye'deki durumu bayiye sor."), CR_MT),
    (PAPER, svg(56, 260, 968, 400, f'''<rect x="0" y="100" width="300" height="200" rx="100" fill="{LIME}"/><text x="150" y="238" text-anchor="middle" font-family="Saira Extra Condensed" font-weight="800" font-size="120" fill="{INK}">A2</text>
<path d="M350 200 H600 m-40 -40 l40 40 l-40 40" fill="none" stroke="{INK}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
<rect x="668" y="100" width="300" height="200" rx="100" fill="{INK}"/><text x="818" y="238" text-anchor="middle" font-family="Saira Extra Condensed" font-weight="800" font-size="120" fill="{PAPER}">A</text>
<text x="475" y="150" text-anchor="middle" font-size="30" font-weight="600" fill="{SUB}">yetkili servis</text>''')
        + text_block('02', 'SINIR KALKAR MI?', 'A sınıfına geçince kısıtlama yetkili serviste kaldırılabilir. Satarken servis kaydıyla belgele.', top=760), ''),
    (PAPER, end('SENİN EHLİYETİN HANGİ SINIF?', 'Bir sonraki Bir Bakışta: lastik kodu nasıl okunur.'), ''),
], True)

# ===== 05 Atölye: anatomi =====
ANAT = [(.234, .40), (.47, .34), (.69, .50), (.745, .77), (.41, .64)]
def anatomy_cover():
    x, y, w, h = 56, 140, 968, 726
    dots = ''.join(f'<div class="ab" style="left:{x + fx * w - 34:.0f}px;top:{y + fy * h - 34:.0f}px;width:68px;height:68px;border-radius:34px;background:{LIME};box-shadow:0 0 0 5px {INK};display:flex;align-items:center;justify-content:center;font-weight:800;font-size:32px">{i + 1}</div>' for i, (fx, fy) in enumerate(ANAT))
    return crop(MT07, x, y, w, h, .5, .5, 1.0) + dots
def part(i, num, unit, title, sentence):
    fx, fy = ANAT[i]
    return (crop(MT07, 56, 150, 620, 620, fx, fy, 3.0, r=310)
            + f'<div class="ab" style="left:56px;top:150px;width:620px;height:620px;border-radius:310px;box-shadow:0 0 0 10px {LIME} inset"></div>'
            + f'<div class="ab" style="left:716px;top:300px;display:flex;flex-direction:column"><span class="d" style="font-size:{150 if len(num) > 3 else 180}px">{num}</span><span style="font-weight:600;font-size:34px;color:{SUB};margin-top:10px">{unit}</span></div>'
            + text_block(f'0{i + 1}', title, sentence, top=860))
post('05-atolye-anatomi', 'Atölye', [
    (PAPER, cover(anatomy_cover(), 'ATÖLYE · SAYI 05', 'NAKED MOTORUN <span class="hl">ANATOMİSİ</span>', '5 parça, 5 rakam. Örnek: MT-07 (2025).', ttop=900, tsize=116), CR_MT),
    (PAPER, part(0, '805', 'mm', 'SELE', 'Ayak yere basma hissini belirler. Genişlik de önemli: bayide otur, iki ayağını dene.'), CR_MT),
    (PAPER, part(1, '14', 'litre', 'DEPO', "100 km'de 4,5 litre yakarsan bir depo yaklaşık 300 km gider."), CR_MT),
    (PAPER, part(2, 'Ø41', 'mm, ters çatal', 'ÖN ÇATAL', 'Kalın gövde üstte. Daha rijit: sert frende ve virajda daha az esner.'), CR_MT),
    (PAPER, part(3, '2×298', 'mm, çift disk', 'ÖN FREN', 'Çift disk, sıcakta da tutarlı fren demek. ABS standart.'), CR_MT),
    (PAPER, part(4, '689', 'cc, CP2', 'MOTOR', 'İki silindir, 270° krank. Alt devirde dolu tork, şehirde az vites.'), CR_MT),
    (PAPER, end('HANGİ PARÇAYI AÇALIM?', 'En çok istenen, bir sonraki Atölye. Sıradaki: zincir bakımı.'), ''),
], True)

# ===== 06 Garaj Kartları =====
STATS = [('GÜÇ', 7, '73 PS', True), ('TORK', 7, '68 Nm', True), ('ÇEVİKLİK', 8, '8/10', False), ('KONFOR', 6, '6/10', False), ('CEP DOSTU', 8, '8/10', False)]
def stat_rows(size=1.0, notes=False):
    out = ''
    for lab, n, val, real in STATS:
        blocks = ''.join(f'<i style="flex:1;height:{int(26 * size)}px;border-radius:{int(6 * size)}px;background:{INK if k < n else LINE}"></i>' for k in range(10))
        out += f'''<div style="display:grid;grid-template-columns:{int(190 * size)}px 1fr {int(110 * size)}px;gap:{int(18 * size)}px;align-items:center">
<span style="font-weight:700;font-size:{int(26 * size)}px">{lab}</span><span style="display:flex;gap:{int(5 * size)}px">{blocks}</span><span style="font-weight:600;font-size:{int(26 * size)}px;text-align:right">{val}</span></div>'''
        if notes:
            out += f'<div style="margin:-14px 0 0 {int(190 * size) + 25}px"><span style="font-size:24px;font-weight:600;padding:6px 16px;border-radius:18px;background:{LIME if real else MIST}">{"gerçek veri" if real else "editör puanı"}</span></div>'
    return out
def card(x, y, rot=-3):
    return f'''<div class="ab" style="left:{x}px;top:{y}px;width:760px;height:1010px;transform:rotate({rot}deg);background:{PAPER};border-radius:44px;box-shadow:0 30px 70px rgba(60,70,40,.18);padding:36px 40px;display:flex;flex-direction:column;gap:22px">
<div style="display:flex;justify-content:space-between;align-items:center"><span class="d" style="font-size:54px">#007</span><span style="font-size:36px;color:{ORANGE};letter-spacing:4px">★★★</span></div>
<div style="position:relative;height:430px;flex:none">{crop(MT07, 0, 0, 680, 430, .5, .55, 1.05, r=28)}</div>
<div><span style="font-weight:600;font-size:22px;color:{SUB};letter-spacing:.1em">YAMAHA</span><div class="d" style="font-size:84px">MT-07</div></div>
<div style="display:flex;flex-direction:column;gap:12px">{stat_rows(.85)}</div></div>'''
post('06-garaj-karti-mt07', 'Garaj Kartları', [
    (MIST, f'<div class="ab" style="left:440px;top:110px;width:760px;height:760px;border-radius:50%;background:{LIME}"></div>' + card(160, 170)
        + f'<div class="ab" style="left:56px;top:1222px;font-weight:600;font-size:24px;letter-spacing:.12em;color:{SUB}">GARAJ KARTLARI · SERİ 1</div>', CR_MT),
    (PAPER, title_top('KART NASIL OKUNUR?') + f'<div class="ab" style="left:56px;right:56px;top:370px;display:flex;flex-direction:column;gap:34px">{stat_rows(1.4, True)}</div>'
        + f'<div class="ab" style="left:56px;right:56px;top:1100px;display:flex;align-items:center;gap:20px"><span style="font-size:44px;color:{ORANGE};letter-spacing:4px">★★★</span><span style="font-size:32px;color:{SUB}">Sınıfının referans modellerinden biri.</span></div>', ''),
    (PAPER, svg(290, 170, 500, 500, f'<circle cx="250" cy="250" r="240" fill="{LIME}"/><path d="M250 92 L292 200 L408 204 L318 276 L350 388 L250 324 L150 388 L182 276 L92 204 L208 200 Z" fill="{INK}"/>')
        + text_block('ÖZEL YETENEK', 'DÜŞÜK DEVİR ÇEKİŞİ', "68 Nm tork 6.500 dev/dk'da. Trafikte vites küçültmeden toparlar.", top=770), ''),
    (PAPER, end('SIRADAKİ KART HANGİ MOTOR?', 'En çok istenen bir sonraki kart olur.'), ''),
], True)

# ===== 07 Atölye: zincir bakımı =====
def chain_band(y, rot=-12, col=INK, roller=LIME):
    return f'<svg class="ab" style="left:-120px;top:{y}px;transform:rotate({rot}deg)" width="1320" height="200" viewBox="-60 -100 1320 200">{chain_svg(12, 110, col, roller)}</svg>'
def odo():
    d = lambda t, bg, fg: f'<span class="d" style="display:inline-flex;width:116px;height:170px;border-radius:24px;background:{bg};color:{fg};align-items:center;justify-content:center;font-size:130px">{t}</span>'
    return (f'<div class="ab" style="left:56px;top:230px;display:flex;gap:10px;align-items:center">{d("5", INK, PAPER)}{d("0", INK, PAPER)}{d("0", INK, PAPER)}'
            f'<span class="d" style="font-size:90px;margin:0 14px">–</span>{d("1", LIME, INK)}{d("0", LIME, INK)}{d("0", LIME, INK)}{d("0", LIME, INK)}</div>'
            f'<div class="ab" style="left:56px;top:430px;font-weight:600;font-size:36px;color:{SUB}">km</div>')
def drive_diagram(spray=False, slack=False):
    b = sprocket(200, 260, 90, 14) + sprocket(780, 260, 170, 24)
    b += f'<line x1="200" y1="160" x2="780" y2="80" stroke="{INK}" stroke-width="22" stroke-linecap="round"/>'
    if slack:
        b += f'<line x1="200" y1="360" x2="780" y2="440" stroke="{SUB}" stroke-width="3" stroke-dasharray="10 8"/>'
        b += f'<path d="M200 360 Q490 500 780 440" fill="none" stroke="{INK}" stroke-width="22" stroke-linecap="round"/>'
        b += f'<path d="M490 410 V 452" stroke="{ORANGE}" stroke-width="7" stroke-linecap="round"/>'
        b += f'<rect x="520" y="500" width="230" height="64" rx="32" fill="{ORANGE}"/><text x="635" y="543" text-anchor="middle" font-weight="700" font-size="30" fill="{INK}">orta nokta</text>'
    else:
        b += f'<line x1="200" y1="360" x2="780" y2="440" stroke="{INK}" stroke-width="22" stroke-linecap="round"/>'
    if spray:
        b += f'<path d="M520 590 L 505 470" stroke="{ORANGE}" stroke-width="8" stroke-linecap="round" stroke-dasharray="4 14"/><path d="M490 486 l14 -22 l16 20" fill="none" stroke="{ORANGE}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>'
        b += f'<rect x="450" y="590" width="140" height="70" rx="18" fill="{LIME}" stroke="{INK}" stroke-width="5"/><text x="520" y="636" text-anchor="middle" font-weight="700" font-size="28" fill="{INK}">sprey</text><text x="615" y="638" font-weight="700" font-size="32" fill="{INK}">iç yüze sık</text>'
    return b
def tools():
    t = [('Zincir temizleyici', True), ('Yumuşak fırça', True), ('Tel fırça', False), ('Basınçlı su', False)]
    return ''.join(f'<div style="display:flex;gap:22px;align-items:center;padding:28px 36px;border-radius:40px;background:{MIST if ok else PAPER};box-shadow:{"none" if ok else f"0 0 0 2px {LINE} inset"}">{check(ok)}<span style="font-weight:500;font-size:38px">{n}</span></div>' for n, ok in t)
post('07-atolye-zincir-bakimi', 'Atölye', [
    (PAPER, chain_band(330) + chain_band(560, -12, LINE, PAPER) + f'''<div class="ab" style="left:56px;right:56px;top:900px">
<span style="font-weight:600;font-size:24px;letter-spacing:.12em;color:{SUB}">ATÖLYE · SAYI 06</span>
<h1 class="d" style="margin:10px 0 0;font-size:170px"><span class="hl">ZİNCİR</span> BAKIMI</h1><p style="margin:26px 0 0;font-size:36px;color:{SUB}">5 adımda: ne zaman, nasıl, ne kadar.</p></div>''', ''),
    (PAPER, odo() + text_block('01', 'NE ZAMAN?', "Çoğu üretici 500–1.000 km'de bir yağlamayı önerir. Yağmurda sürdüysen hemen. Esas olan kendi kılavuzun.", top=640), ''),
    (PAPER, f'<div class="ab" style="left:56px;right:56px;top:160px;display:flex;flex-direction:column;gap:18px">{tools()}</div>'
        + text_block('02', 'ÖNCE TEMİZLE', 'O-ring contalar hassas. Tel fırça ve basınçlı su contalara zarar verir.', top=860), ''),
    (PAPER, svg(56, 140, 968, 680, drive_diagram(spray=True), '0 0 1000 700') + text_block('03', 'ILIKKEN YAĞLA', 'Kısa bir sürüşten sonra yağ daha iyi işler. Dişliye değen iç yüze sık.', top=860), ''),
    (PAPER, svg(290, 160, 500, 500, f'<circle cx="250" cy="250" r="210" fill="none" stroke="{LINE}" stroke-width="44"/><path d="M250 40 A210 210 0 0 1 460 250" fill="none" stroke="{ORANGE}" stroke-width="44" stroke-linecap="round"/><text x="250" y="275" text-anchor="middle" font-family="Saira Extra Condensed" font-weight="800" font-size="140" fill="{INK}">10–15</text><text x="250" y="335" text-anchor="middle" font-size="36" fill="{SUB}">dakika</text>')
        + text_block('04', 'BEKLET, SİL', 'Sonra fazlasını bezle al. Fazla yağ toz ve kum toplar, zinciri hızlı aşındırır.', top=760), ''),
    (PAPER, svg(56, 140, 968, 680, drive_diagram(slack=True), '0 0 1000 700') + text_block('05', 'GERGİNLİK', 'Boşluğu alt kolun orta noktasından ölç. Doğru aralık kılavuzunda yazar.', top=860), ''),
    (PAPER, end('ZİNCİRİ EN SON NE ZAMAN YAĞLADIN?', 'Dürüst ol. Kaydet, bir dahakine bak.'), ''),
], False)

# ===== 08 Bir Bakışta: lastik kodu =====
def tire_cover():
    cx, cy, R = 540, 1330, 760
    b = (f'<defs><path id="tp" d="M {cx - 652} {cy} A 652 652 0 0 1 {cx + 652} {cy}"/></defs>'
         f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="{INK}"/><circle cx="{cx}" cy="{cy}" r="560" fill="{MIST}"/><circle cx="{cx}" cy="{cy}" r="530" fill="none" stroke="{LINE}" stroke-width="6"/>'
         f'<text font-family="Saira Extra Condensed" font-weight="800" font-size="88" fill="{PAPER}" letter-spacing="3"><textPath href="#tp" startOffset="50%" text-anchor="middle"><tspan fill="{LIME}">180/55 ZR17 73W</tspan>  ·  DOT 2324</textPath></text>')
    for k in range(4, 33):
        a = math.radians(k * 5.6)
        px, py = cx + (R - 4) * math.cos(a), cy - (R - 4) * math.sin(a)
        b += f'<rect x="{px - 12:.0f}" y="{py - 12:.0f}" width="24" height="24" rx="4" fill="{MIST}" transform="rotate({-k * 5.6:.1f} {px:.0f} {py:.0f})"/>'
    return svg(0, 0, 1080, 1350, b)
DEC = [('180', 'genişlik, mm'), ('55', 'yanak oranı, %'), ('ZR', 'radyal, 240 km/s üstü'), ('17', 'jant, inç'), ('73', 'yük: 365 kg'), ('W', 'hız: 270 km/s')]
def decode():
    tiles = ''.join(f'<div style="background:{MIST if i in (0, 3, 4) else PAPER};box-shadow:0 0 0 2px {LINE} inset;border-radius:36px;padding:28px 34px;display:flex;flex-direction:column;justify-content:space-between"><span class="d" style="font-size:110px">{k}</span><span style="font-weight:500;font-size:30px;color:{SUB}">{v}</span></div>' for i, (k, v) in enumerate(DEC))
    return (f'<div class="ab" style="left:56px;right:56px;top:150px"><span class="d" style="font-size:136px;white-space:nowrap">180/55 <span class="hl">ZR17</span> 73W</span></div>'
            f'<div class="ab" style="left:56px;right:56px;top:350px;bottom:180px;display:grid;grid-template-columns:1fr 1fr;grid-template-rows:repeat(3,1fr);gap:20px">{tiles}</div>'
            f'<div class="ab" style="left:56px;bottom:116px;font-size:24px;color:{SUB}">Örnek: MT-07 arka lastik. Ön lastik 120/70 ZR17.</div>')
def dot_strip():
    return (f'<div class="ab" style="left:56px;right:56px;top:240px;height:260px;border-radius:130px;background:{INK};display:flex;align-items:center;justify-content:center;gap:34px">'
            f'<span class="d" style="font-size:110px;color:#8a8f84">DOT ···</span><span class="d" style="font-size:160px"><span style="color:{LIME}">23</span><span style="color:{ORANGE}">24</span></span></div>'
            f'<div class="ab" style="right:96px;top:540px;display:flex;gap:16px">{chip("23. hafta", LIME, INK)}{chip("2024", ORANGE, INK)}</div>')
post('08-bir-bakista-lastik-kodu', 'Bir Bakışta', [
    (PAPER, tire_cover() + f'''<div class="ab" style="left:56px;right:56px;top:150px">
<span style="font-weight:600;font-size:24px;letter-spacing:.12em;color:{SUB}">BİR BAKIŞTA · LASTİK</span>
<h1 class="d" style="margin:10px 0 0;font-size:140px">LASTİĞİNDEKİ KOD<br><span class="hl">NE DİYOR?</span></h1></div>''', ''),
    (PAPER, decode(), ''),
    (PAPER, dot_strip() + text_block('DOT', 'KAÇ YAŞINDA?', "Son 4 hane üretim tarihi: 2324, 2024'ün 23. haftası. Kauçuk zamanla sertleşir.", top=760), ''),
    (PAPER, crop(MT07, 56, 140, 968, 720, .74, .75, 2.4) + f'<div class="ab" style="left:96px;top:760px;display:flex;gap:14px">{chip("ön 120/70 ZR17", PAPER, INK)}{chip("arka 180/55 ZR17", LIME, INK)}</div>'
        + text_block('!', 'ÖLÇÜYÜ DEĞİŞTİRME', 'Ön ve arka ölçüyü üretici belirler. Farklı ölçüden önce kılavuza ve ruhsata bak.'), CR_MT),
    (PAPER, end('LASTİĞİNİN DOT KODU KAÇ?', 'Yanağa bak, yorumlara yaz. Birlikte okuyalım.'), ''),
], True)

# ===== 09 Yol Notu: yağmur =====
def rain(x, y, w, h, n=80, col='rgba(255,255,255,.8)'):
    rnd = random.Random(7)
    b = ''
    for _ in range(n):
        xx, yy = rnd.uniform(0, w + 200), rnd.uniform(-40, h)
        b += f'<line x1="{xx:.0f}" y1="{yy:.0f}" x2="{xx - 22:.0f}" y2="{yy + 70:.0f}" stroke="{col}" stroke-width="3" stroke-linecap="round"/>'
    return f'<div class="ab" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:40px;overflow:hidden"><svg width="{w}" height="{h}">{b}</svg></div>'
def hazards():
    g1 = f'<svg width="270" height="270" viewBox="0 0 220 220"><rect width="220" height="220" rx="36" fill="#6b6f68"/><rect x="20" y="96" width="50" height="28" rx="4" fill="{PAPER}"/><rect x="85" y="96" width="50" height="28" rx="4" fill="{PAPER}"/><rect x="150" y="96" width="50" height="28" rx="4" fill="{PAPER}"/></svg>'
    g2 = f'<svg width="270" height="270" viewBox="0 0 220 220"><rect width="220" height="220" rx="36" fill="#6b6f68"/><circle cx="110" cy="110" r="76" fill="#3b3e39" stroke="{LINE}" stroke-width="6"/>' + ''.join(f'<line x1="{60 + k * 25}" y1="{110 - math.sqrt(max(0, 70 ** 2 - (k * 25 - 50) ** 2)):.0f}" x2="{60 + k * 25}" y2="{110 + math.sqrt(max(0, 70 ** 2 - (k * 25 - 50) ** 2)):.0f}" stroke="{LINE}" stroke-width="5"/>' for k in range(5)) + '</svg>'
    g3 = f'<svg width="270" height="270" viewBox="0 0 220 220"><rect width="220" height="220" rx="36" fill="#6b6f68"/>' + ''.join(f'<rect x="{18 + k * 40}" y="40" width="22" height="140" fill="#8c7a63"/>' for k in range(5)) + f'<line x1="10" y1="80" x2="210" y2="80" stroke="{LINE}" stroke-width="12"/><line x1="10" y1="140" x2="210" y2="140" stroke="{LINE}" stroke-width="12"/></svg>'
    cell = lambda g, t: f'<div style="display:flex;flex-direction:column;gap:22px;align-items:center">{g}<span style="font-weight:600;font-size:34px">{t}</span></div>'
    return f'<div class="ab" style="left:56px;right:56px;top:220px;display:flex;justify-content:space-between">{cell(g1, "yol boyası")}{cell(g2, "rögar")}{cell(g3, "ray")}</div>'
def distance():
    def lane(y, w, t, col):
        return (f'<div class="ab" style="left:56px;top:{y}px;font-weight:700;font-size:34px">{t}</div>'
                f'<div class="ab" style="left:56px;top:{y + 60}px;width:{w}px;height:100px;border-radius:50px;background:{col}"></div>'
                f'<div class="ab" style="left:{56 + w + 20}px;top:{y + 60}px;width:100px;height:100px;border-radius:26px;background:{INK}"></div>')
    return lane(200, 380, 'Kuru · 1×', MIST) + lane(430, 800, 'Islak · 2×', SKY)
def softhands():
    b = f'<line x1="60" y1="420" x2="940" y2="420" stroke="{LINE}" stroke-width="4"/><line x1="60" y1="40" x2="60" y2="420" stroke="{LINE}" stroke-width="4"/>'
    b += f'<path d="M60 420 L240 420 L270 70 L330 420" fill="none" stroke="{ORANGE}" stroke-width="10" stroke-linejoin="round" stroke-linecap="round"/><text x="300" y="60" font-weight="700" font-size="34" fill="{ORANGE}">ani</text>'
    b += f'<path d="M420 420 C 560 420, 620 140, 920 130" fill="none" stroke="{INK}" stroke-width="10" stroke-linecap="round"/><text x="720" y="104" font-weight="700" font-size="34" fill="{INK}">kademeli</text>'
    b += f'<text x="940" y="470" text-anchor="end" font-size="26" fill="{SUB}">zaman</text><text x="80" y="30" font-size="26" fill="{SUB}">fren basıncı</text>'
    return b
def vest():
    p = 'M170 40 L250 40 L300 150 L350 40 L430 40 L480 120 L480 560 L120 560 L120 120 Z'
    return (f'<path d="{p}" fill="{LIME}" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>'
            f'<rect x="123" y="330" width="354" height="44" fill="#c9ccc4"/><rect x="123" y="430" width="354" height="44" fill="#c9ccc4"/>'
            f'<line x1="300" y1="150" x2="300" y2="557" stroke="{INK}" stroke-width="5"/>')
post('09-yol-notu-yagmur', 'Yol Notu', [
    (PAPER, cover(crop(ROAD, 56, 130, 968, 800, .55, .55, 1.0, filt='saturate(.65)') + rain(56, 130, 968, 800)
        + f'<div class="ab" style="left:96px;top:170px">{chip("yağmur", BLUE, PAPER)}</div>', 'YOL NOTU · SAYI 04', '<span class="hl">YAĞMURDA</span> 5 KURAL', 'Hangisini zaten yapıyorsun?', ttop=968, tsize=150), CR_RD),
    (PAPER, svg(320, 150, 440, 580, f'<defs><linearGradient id="dg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{SKY}"/><stop offset="1" stop-color="{BLUE}"/></linearGradient></defs><path d="M220 20 C 300 160, 420 280, 420 370 A200 200 0 0 1 20 370 C 20 280, 140 160, 220 20 Z" fill="url(#dg)"/><ellipse cx="160" cy="400" rx="64" ry="24" fill="{LIME}" opacity=".75"/><ellipse cx="275" cy="460" rx="46" ry="17" fill="{ORANGE}" opacity=".6"/>', '0 0 440 580')
        + text_block('01', 'İLK YAĞMUR EN KAYGAN', 'İlk dakikalar asfalttaki yağı ve tozu yüzeye çıkarır. Yavaşla.', top=800), ''),
    (PAPER, hazards() + text_block('02', 'BOYA, RÖGAR, RAY', 'Islakken en çok bunlar kayar. Geçmen gerekiyorsa motor dik, gaz sabit.', top=720), ''),
    (PAPER, distance() + text_block('03', 'MESAFEYİ İKİYE KATLA', 'Islak zeminde fren mesafesi uzar. Öndeki araçla aranı iki katına çıkar.', top=720), ''),
    (PAPER, svg(56, 200, 968, 484, softhands(), '0 0 1000 500') + text_block('04', 'YUMUŞAK ELLER', 'Frene kademeli bas, gazı yumuşak aç. Asıl freni motor dikken yap.', top=760), ''),
    (PAPER, svg(300, 150, 480, 560, vest(), '100 20 400 560') + text_block('05', 'GÖRÜNÜR OL', 'Reflektif yelek ya da parlak yağmurluk giy. Far her zaman açık.', top=800), ''),
    (PAPER, end('YAĞMURDA SÜRER MİSİN, BEKLER MİSİN?', 'Yağmurda süren bir arkadaşına gönder.', SKY), ''),
], False)

# ===== 10 Ekipman: mont sınıfları =====
def ladder():
    rows = [('C', 'içlik', 130), ('B', 'sürtünme', 210), ('A', 'temel', 300), ('AA', 'yüksek', 390), ('AAA', 'en yüksek', 480)]
    return '<div class="ab" style="left:56px;right:56px;top:330px;height:560px;display:flex;align-items:flex-end;gap:18px">' + ''.join(
        f'<div style="flex:1;display:flex;flex-direction:column;gap:14px"><div style="height:{h}px;border-radius:30px;background:{LIME if k == "AAA" else (MIST if k in ("B", "C") else INK)};display:flex;justify-content:center;padding-top:22px">'
        f'<span class="d" style="font-size:64px;color:{PAPER if k in ("A", "AA") else INK}">{k}</span></div><span style="font-weight:600;font-size:28px;text-align:center">{t}</span></div>' for k, t, h in rows) + '</div>'
def use_rows():
    r = [('Şehir, günlük', 'A / AA'), ('Tur', 'AA'), ('Sportif, uzun yol', 'AAA')]
    return '<div class="ab" style="left:56px;right:56px;top:170px">' + ''.join(f'<div style="display:flex;justify-content:space-between;align-items:center;padding:36px 0;border-top:2px solid {LINE}"><span style="font-weight:500;font-size:40px">{a}</span><span class="d" style="font-size:100px">{b}</span></div>' for a, b in r) + '</div>'
post('10-ekipman-mont-siniflari', 'Ekipman Masası', [
    (MIST, jacket(230, 130, 1.0, tag='AAA') + f'''<div class="ab" style="left:56px;right:56px;top:860px">
<span style="font-weight:600;font-size:24px;letter-spacing:.12em;color:{SUB}">EKİPMAN MASASI · MONT</span>
<h1 class="d" style="margin:10px 0 0;font-size:140px">ETİKETTEKİ <span class="hl">HARFLER</span></h1><p style="margin:18px 0 0;font-size:36px;color:{SUB}">AAA, AA, A, B, C ne demek?</p></div>''', ''),
    (PAPER, title_top('EN 17092: 5 SINIF') + ladder() + text_block('', '', "A, AA ve AAA'da darbe koruması var. B yalnızca sürtünmeye dayanır, C tek başına koruma değil.", top=960), ''),
    (MIST, jacket(230, 130, 1.0, dots=True) + f'<div class="ab" style="left:56px;top:770px;display:flex;gap:14px">{chip("omuz, dirsek: EN 1621-1", ORANGE, INK)}{chip("sırt: EN 1621-2", LIME, INK)}</div>'
        + text_block('01', 'KORUMALAR AYRI ETİKET', "Seviye 2, seviye 1'den daha çok darbe emer.", top=890), ''),
    (PAPER, use_rows() + text_block('02', 'AAA HER ZAMAN ŞART DEĞİL', 'Şehir içinde A ya da AA çoğu sürücüye yeter. Asıl önemli olan her sürüşte giymek.', top=840), ''),
    (PAPER, end('SENİN MONTUNDA HANGİ HARF VAR?', 'Etikete bak, yaz. Bilmiyorsan fotoğrafını at.'), ''),
], False)

# ---------- üretim ----------
def build():
    from playwright.sync_api import sync_playwright
    old = {p['slug']: p for p in json.loads((OUT / 'posts.json').read_text())} if (OUT / 'posts.json').exists() else {}
    only = sys.argv[2:] or None
    meta = []
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome')
        pg = b.new_page(viewport={'width': 1080, 'height': 1350}, reduced_motion='reduce')
        for po in POSTS:
            d = OUT / po['slug']
            num = po['slug'][:2]
            n = len(po['slides'])
            if not only or num in only:
                d.mkdir(exist_ok=True)
                for f in list(d.glob('*.png')) + list(d.glob('*.jpg')):
                    f.unlink()
                secs = [frame(sl[0], po['label'], i, n, sl[1], sl[2] if len(sl) > 2 else '') for i, sl in enumerate(po['slides'], 1)]
                doc = d / 'slides.html'
                doc.write_text('<!doctype html><html lang="tr"><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Saira+Extra+Condensed:wght@700;800;900&family=Saira:wght@400;500;600;700;800&display=swap" rel="stylesheet">'
                               f'<style>{CSS}</style></head><body>{"".join(secs)}</body></html>', encoding='utf-8')
                pg.goto(doc.as_uri()); pg.wait_for_load_state('networkidle'); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(300)
                loc = pg.locator('section.s')
                for i in range(n):
                    loc.nth(i).screenshot(path=str(d / f'v2-{i + 1:02d}.png'))
            cap = old.get(po['slug'], {}).get('caption') or (d / 'caption.txt').read_text(encoding='utf-8')
            (d / 'caption.txt').write_text(cap, encoding='utf-8')
            meta.append(dict(slug=po['slug'], slides=n, brand=po['brand'], caption=cap))
        b.close()
    (OUT / 'posts.json').write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding='utf-8')
    print('ok', len(meta))

if __name__ == '__main__':
    build()

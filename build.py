"""ridersensetr: ilk 10 karusel. HTML üretir, Playwright ile her slaytı 1080x1350 PNG yapar.
Kullanım: python3 build.py <scratchpad yolu>
"""
import sys, pathlib, html, shutil, subprocess

SCR = pathlib.Path(sys.argv[1])
OUT = pathlib.Path(__file__).parent
MT07 = (SCR / 'canvas/mt07.jpg').as_uri()
ROAD = (SCR / 'artifact-files/f80e4b5b-cbba-44ac-8700-8de54009d7d8/2fa6bc45af15ad4c5d09ecb7817fbc49.jpg').as_uri()
CR_MT = 'Foto: Chanokchon, CC BY-SA 4.0'
CR_RD = 'Foto: shankar s., CC BY 2.0'

G, L, O, A, B, DO = '#0f110d', '#d4ff3a', '#ff8c2b', '#2b2e27', '#eef0e6', '#c4520a'
TH = {
    'bone':   dict(bg=B, fg=G, sub='rgba(15,17,13,.74)', k=O, vhs=f'5px 4px 0 {O}, 10px 8px 0 {L}'),
    'gece':   dict(bg=G, fg=B, sub='#b9bcb0', k=L, vhs=f'6px 5px 0 {O}, 12px 10px 0 {DO}'),
    'orange': dict(bg=O, fg=G, sub='rgba(15,17,13,.76)', k=G, vhs=f'5px 4px 0 {L}, 10px 8px 0 {DO}'),
    'lime':   dict(bg=L, fg=G, sub='rgba(15,17,13,.74)', k=G, vhs=f'6px 5px 0 {O}, 12px 10px 0 {DO}'),
}
E = html.escape

CSS = f"""
*{{box-sizing:border-box}} body{{margin:0;background:#888}}
.s{{position:relative;width:1080px;height:1350px;overflow:hidden;font-family:Saira,sans-serif;margin-bottom:20px}}
.ec{{font-family:'Saira Extra Condensed',sans-serif;font-weight:900;letter-spacing:-0.01em}}
.top{{position:absolute;left:48px;right:48px;top:34px;height:52px;display:flex;justify-content:space-between;align-items:center;border-bottom:2px solid currentColor}}
.top b{{font-weight:800;font-size:30px}} .top span{{font-weight:500;font-size:26px}}
.foot{{position:absolute;left:48px;right:48px;bottom:30px;display:flex;justify-content:space-between;font-weight:500;font-size:18px}}
.body{{font-weight:500;font-size:34px;line-height:1.38}}
.ph{{background-repeat:no-repeat}}
"""

def page(theme, inner, label, idx, n, credit=''):
    t = TH[theme]
    return f"""<section class="s" style="background:{t['bg']};color:{t['fg']}">
<div class="top"><b>@ridersensetr</b><span>{E(label)}</span></div>
{inner}
<div class="foot" style="color:{t['sub']}"><span>{E(credit)}</span><span style="font-weight:700">{idx:02d} / {n:02d}</span></div>
</section>"""

def photo(src, pos, size, top, h, filt='none'):
    return (f'<div class="ph" style="position:absolute;left:0;top:{top}px;width:1080px;height:{h}px;'
            f'background-image:url({src});background-size:{size};background-position:{pos};filter:{filt}"></div>')

# ---------- slayt tipleri ----------
def big(theme, num, title, body, ph=None):
    t = TH[theme]
    if ph:
        img = photo(*ph)
        txt_top = ph[3] + ph[4] + 44
        return img + f"""<div style="position:absolute;left:48px;right:48px;top:{txt_top}px;display:flex;flex-direction:column;gap:20px">
<div style="display:flex;align-items:baseline;gap:24px"><span class="ec" style="font-size:96px;line-height:.8;color:{t['k']}">{num}</span>
<span class="ec" style="font-size:100px;line-height:.9;text-shadow:{t['vhs']}">{title}</span></div>
<p class="body" style="margin:0;color:{t['sub']};max-width:960px;font-size:38px">{body}</p></div>"""
    return f"""<div class="ec" style="position:absolute;left:40px;top:110px;font-size:300px;line-height:.82;color:{t['k']}">{num}</div>
<div style="position:absolute;left:48px;right:48px;bottom:110px;display:flex;flex-direction:column;gap:30px">
<h2 class="ec" style="margin:0;font-size:158px;line-height:.86;text-shadow:{t['vhs']}">{title}</h2>
<p class="body" style="margin:0;color:{t['sub']};max-width:960px;font-size:40px">{body}</p></div>"""

def listing(theme, title, items, note=''):
    t = TH[theme]
    rows = ''.join(f"""<div style="display:grid;grid-template-columns:170px 1fr;gap:20px;align-items:baseline;border-top:2px solid {t['fg']};padding:30px 0">
<span class="ec" style="font-size:84px;line-height:.9;color:{t['k']}">{k}</span>
<span style="font-weight:600;font-size:40px;line-height:1.28">{v}</span></div>""" for k, v in items)
    nt = f'<p style="margin:18px 0 0;font-weight:500;font-size:24px;color:{t["sub"]}">{note}</p>' if note else ''
    return f"""<div style="position:absolute;left:48px;right:48px;top:124px;bottom:96px;display:flex;flex-direction:column;justify-content:space-between">
<h2 class="ec" style="margin:0;font-size:120px;line-height:.88;text-shadow:{t['vhs']}">{title}</h2>
<div>{rows}{nt}</div></div>"""

def twocol(theme, title, lh, li, rh, ri):
    t = TH[theme]
    col = lambda h, items, c: f"""<div style="display:flex;flex-direction:column;gap:18px">
<span class="ec" style="font-size:88px;line-height:.9;color:{c}">{h}</span>
{''.join(f'<span style="font-weight:600;font-size:40px;line-height:1.25;border-top:2px solid {t["fg"]};padding-top:18px">{x}</span>' for x in items)}</div>"""
    return f"""<div style="position:absolute;left:48px;right:48px;top:124px;bottom:110px;display:flex;flex-direction:column;justify-content:space-between">
<h2 class="ec" style="margin:0;font-size:124px;line-height:.88;text-shadow:{t['vhs']}">{title}</h2>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:48px">{col(lh, li, t['k'])}{col(rh, ri, t['fg'])}</div></div>"""

def end(question, sub):
    t = TH['lime']
    return f"""<div style="position:absolute;left:48px;right:48px;top:150px;display:flex;flex-direction:column;gap:36px">
<h2 class="ec" style="margin:0;font-size:150px;line-height:.86;text-shadow:{t['vhs']}">{question}</h2>
<p class="body" style="margin:0;color:{t['sub']};max-width:900px">{sub}</p></div>
<div style="position:absolute;left:48px;right:48px;bottom:96px;border-top:3px solid {G};padding-top:22px;display:flex;justify-content:space-between;align-items:baseline">
<span class="ec" style="font-size:88px;line-height:.9;text-shadow:5px 4px 0 {O}">@ridersensetr</span>
<span style="font-weight:600;font-size:28px;text-align:right">Kaydet, paylaş,<br>takipte kal.</span></div>"""

def cover(theme, big_word, title, sub, ph=None, size=330):
    t = TH[theme]
    img = photo(*ph) if ph else ''
    return img + f"""<div class="ec" style="position:absolute;left:36px;top:150px;font-size:{size}px;line-height:.8;text-shadow:{t['vhs'].replace('5px 4px','10px 9px').replace('10px 8px','20px 18px').replace('6px 5px','10px 9px').replace('12px 10px','20px 18px')}">{big_word}</div>
<div style="position:absolute;left:0;right:0;bottom:0;height:330px;padding:34px 48px;background:{G if theme!='gece' else O};color:{B if theme!='gece' else G};display:flex;flex-direction:column;gap:14px">
<h1 class="ec" style="margin:0;font-size:104px;line-height:.88;text-shadow:5px 4px 0 {O if theme!='gece' else L}">{title}</h1>
<span style="font-weight:500;font-size:28px">{sub}</span></div>"""

# ---------- MT-07 kırpımları (konum %, boyut) ----------
MT = lambda pos, size='240%', top=110, h=600, f='none': (MT07, pos, size, top, h, f)
RD = lambda pos, size='170%', top=110, h=600, f='none': (ROAD, pos, size, top, h, f)
BW = 'grayscale(1) contrast(1.15) brightness(.9)'

POSTS = []
def post(slug, label, slides, caption, brand, cover_from=None):
    POSTS.append(dict(slug=slug, label=label, slides=slides, caption=caption, brand=brand, cover_from=cover_from))

# 1 Model Dosyası
post('01-model-dosyasi-mt07', 'Model Dosyası, sayı 01', [
    None,
    ('gece', big('gece', '01', 'NEDEN BU KADAR SEVİLİYOR?', '2014\'te çıktı. Kalbi 689 cc\'lik iki silindirli CP2 motor. 270° krank aralığı sayesinde sesi ve çekişi bir V2\'yi andırır.', MT('40% 70%')), CR_MT),
    ('bone', listing('bone', 'RAKAMLARLA', [('689', 'cc, iki silindir, sıvı soğutmalı'), ('73,4', 'PS güç, 8.750 dev/dk\'da'), ('68', 'Nm tork, 6.500 dev/dk\'da'), ('805', 'mm sele yüksekliği'), ('14', 'litre depo')], 'Kaynak: Yamaha, 2025 MT-07 teknik verileri'), ''),
    ('orange', twocol('orange', 'KİME UYAR, KİME UYMAZ', 'UYAR', ['İlk büyük motoruna geçen', 'Şehirde her gün süren', 'Hafta sonu viraj arayan'], 'UYMAZ', ['İki kişi ve bagajla uzun yol', 'Rüzgâr koruması isteyen', 'Pist zamanı kovalayan']), ''),
    ('gece', big('gece', '02', '2025\'TE NE DEĞİŞTİ?', 'Önde 41 mm ters çatal var. Y-AMT seçeneğiyle debriyaj kolu da kalkıyor: vitesi elle ya da otomatik değiştiriyorsun.', MT('66% 48%')), CR_MT),
    ('bone', big('bone', '03', 'A2 EHLİYETİN VARSA', 'Standart MT-07 54 kW. A2 sınırı 35 kW. Yani ancak 35 kW\'a kısıtlanmış sürümle sürebilirsin. Detay Bir Bakışta köşesinde.'), ''),
    ('lime', end('SENİN İLK BÜYÜK MOTORUN NEYDİ?', 'Yorumlara yaz. Karşılaştırırken lazım olur, kaydet.'), ''),
], """MT-07 neden bu kadar çok kişinin ilk büyük motoru? 🏍️

689 cc, iki silindir, 270° krank. Sesiyle, alt devirdeki çekişiyle ve sakin karakteriyle yıllardır orta sınıfın referanslarından biri.

Bu karuselde: hikâye, rakamlar, kime uyar kime uymaz, 2025'te gelen değişiklikler ve A2 ehliyet notu.

Senin ilk büyük motorun neydi? Yorumlara yaz 👇

Kaynak: Yamaha 2025 MT-07 teknik verileri. Foto: Chanokchon, CC BY-SA 4.0 (Wikimedia Commons).""",
    brand=True, cover_from='K1-Model')

# 2 Ekipman: full face
post('02-ekipman-full-face', 'Ekipman Masası, kask', [
    None,
    ('gece', big('gece', '01', 'NEDEN FULL FACE?', 'Düşüşlerde en çok darbe alan bölgelerden biri çene. Full face kask çeneyi kabuğun geri kalanıyla tek parça korur.'), ''),
    ('bone', listing('bone', 'ALMADAN ÖNCE 4 KONTROL', [('01', 'Etikette ECE 22.06 yazsın.'), ('02', 'Yanakları sıkı sarsın, başını sallayınca kaymasın.'), ('03', 'Vizör Pinlock uyumlu olsun, buğuyu çözer.'), ('04', 'Mağazada 10 dakika tak. Uzun yolda ağırlığı boynun hisseder.')]), ''),
    ('orange', twocol('orange', 'ARTI VE EKSİ', 'ARTI', ['En bütün koruma', 'Daha az rüzgâr sesi', 'Yüksek hızda daha sakin'], 'EKSİ', ['Yazın daha sıcak', 'Molada çıkarmadan su içilmez', 'Gözlükle takması zor olabilir']), ''),
    ('gece', big('gece', '02', 'NE ZAMAN DEĞİŞİR?', 'Ciddi bir darbe aldıysa, dışı sağlam görünse bile değiştir. İçteki köpük ezilir, aynı korumayı bir daha vermez. Darbe almasa da 5 yılda bir yenilemek yaygın öneri.'), ''),
    ('lime', end('SEN HANGİSİNİ TAKIYORSUN?', 'Full face, modüler ya da jet. Yorumlara yaz, sıradaki sayfa modüler.'), ''),
], """Full face kask: neden, nasıl seçilir, ne zaman değişir? 🪖

Düşüşte en çok darbe alan yerlerden biri çene. Full face bu yüzden en bütün koruma.

Almadan önce 4 kontrol, artılar ve eksiler, değiştirme zamanı karuselde.

Sen hangisini takıyorsun: full face, modüler, jet? 👇

Foto: Ashley Pomeroy, CC BY-SA 4.0 (Wikimedia Commons).""",
    brand=True, cover_from='K2-Ekipman')

# 3 Yol Notu: ilk soğuk sabah
post('03-yol-notu-soguk-sabah', 'Yol Notu, sayı 03', [
    None,
    ('bone', big('bone', '01', 'LASTİK BASINCI', 'Hava soğudukça basınç düşer: 10 °C\'lik düşüşte yaklaşık 0,1 bar. Sabah sürmeden önce soğukken ölç.'), ''),
    ('gece', big('gece', '02', 'LASTİK ISINSIN', 'Soğuk lastik daha az tutar. İlk birkaç kilometre sert frenden ve derin yatıştan kaçın.', RD('30% 70%', f=BW)), CR_RD),
    ('orange', big('orange', '03', 'KATMAN KATMAN', 'Termal içlik, polar, rüzgâr kesen mont. Seyir halinde hissettiğin sıcaklık termometredekinden çok daha düşük.'), ''),
    ('bone', big('bone', '04', 'VİZÖR BUĞUSU', 'Pinlock ya da buğu önleyici sprey. Nefesini aşağı yönlendiren burun parçası da işe yarar.'), ''),
    ('gece', big('gece', '05', 'GÖLGEDEKİ VİRAJ', 'Köprü üstleri ve güneş görmeyen virajlar ilk donan yerler. Parlak asfalt görürsen ani fren ve gaz yok, motoru dik tut.', RD('75% 40%', f=BW)), CR_RD),
    ('lime', end('KAÇ DERECEDE MOTORU BIRAKIYORSUN?', 'Yorumlara yaz. Kış sürüşü serisi devam edecek.'), ''),
], """İlk soğuk sabah geldi. Kontağı açmadan önce 5 kontrol ❄️

1. Lastik basıncı
2. Lastiğin ısınması
3. Katman katman giyinmek
4. Vizör buğusu
5. Gölgedeki virajlar

Sen kaç derecede motoru bırakıyorsun? 👇

Foto: shankar s., CC BY 2.0 (Wikimedia Commons).""",
    brand=False, cover_from='K3-Yol')

# 4 Bir Bakışta: A2
post('04-bir-bakista-a2', 'Bir Bakışta, ehliyet', [
    None,
    ('bone', listing('bone', 'A1, A2 VE A', [('A1', '125 cc\'ye ve 11 kW\'a kadar motosiklet'), ('A2', '35 kW\'a kadar motosiklet, A1 sınıfı da dahil'), ('A', 'Güç sınırı yok')], 'Kaynak: 2918 sayılı KTK md. 39 ve ilgili yönetmelik. Kesin şartlar için güncel mevzuata bak.'), ''),
    ('gece', big('gece', '01', '35 KW SÜRÜMÜ NE?', 'Motorun gücü mekanik ya da elektronik olarak 35 kW\'a sınırlanır. Yamaha birçok pazarda MT-07\'nin A2 sürümünü sunuyor. Türkiye\'deki durum için bayiye sor.'), ''),
    ('orange', big('orange', '02', 'SINIR KALKAR MI?', 'A sınıfına geçtiğinde kısıtlama yetkili serviste kaldırılabilir. Motoru satarken bu bilgiyi ruhsat ve servis kaydıyla belgele.'), ''),
    ('lime', end('SENİN EHLİYETİN HANGİ SINIF?', 'Yorumlara yaz. Bir sonraki Bir Bakışta: lastik kodu nasıl okunur.'), ''),
], """A2 ehliyetle MT-07 sürülür mü? ⚡

Kısa cevap: standart hâliyle hayır. MT-07 54 kW, A2 sınırı 35 kW. Kısıtlanmış sürümle mümkün.

A1, A2 ve A farkı, 35 kW sürümü ve kısıtlamanın kalkması karuselde.

Senin ehliyetin hangi sınıf? 👇

Kaynak: 2918 sayılı Karayolları Trafik Kanunu md. 39, Yamaha. Kesin şartlar için güncel mevzuata bak.""",
    brand=True, cover_from='K4-Bakista')

# 5 Atölye: anatomi
post('05-atolye-anatomi', 'Atölye, sayı 05', [
    None,
    ('gece', big('gece', '01', 'SELE, 805 MM', 'Ayak yere basma hissini belirler. Rakam tek başına yetmez: sele genişliği de önemli. Bayide otur, iki ayağını dene.', MT('24% 42%', f=BW)), CR_MT),
    ('bone', big('bone', '02', 'DEPO, 14 L', '100 km\'de 4,5 litre yakarsan bir depo 300 km civarı eder. Sürüşüne göre değişir, kendi tüketimini bir kez ölç.', MT('47% 38%')), CR_MT),
    ('gece', big('gece', '03', 'ÖN ÇATAL, Ø41', 'Ters çatalda kalın gövde üstte durur. Daha rijit olduğu için sert frende ve virajda daha az esner.', MT('66% 50%', f=BW)), CR_MT),
    ('orange', big('orange', '04', 'ÖN FREN, 2 × Ø298', 'Çift disk, sıcakta da tutarlı fren demek. ABS standart.', MT('80% 74%')), CR_MT),
    ('gece', big('gece', '05', 'MOTOR, 689 CC', 'CP2: iki silindir, 270° krank. Alt devirde dolu tork, şehirde daha az vites değişimi.', MT('40% 66%', f=BW)), CR_MT),
    ('lime', end('HANGİ PARÇAYI AÇALIM?', 'Yorumlara yaz, bir sonraki Atölye o parça. Sıradaki: zincir bakımı.'), ''),
], """Bir naked motorun anatomisi: 5 parça, 5 rakam 🔧

Sele, depo, ön çatal, ön fren, motor. Her parça ne işe yarıyor, rakam sana ne söylüyor?

Örnek motor: Yamaha MT-07 (2025).

Hangi parçayı daha derin açalım? 👇

Veri: Yamaha. Foto: Chanokchon, CC BY-SA 4.0 (Wikimedia Commons).""",
    brand=True, cover_from='K5-Atolye')

# 6 Garaj Kartları
post('06-garaj-karti-mt07', 'Garaj Kartları, S1', [
    None,
    ('bone', listing('bone', 'KART NASIL OKUNUR?', [('GÜÇ', 'Gerçek veri. 73 PS, 10 üzerinden 7.'), ('TORK', 'Gerçek veri. 68 Nm, 10 üzerinden 7.'), ('DİĞER', 'Çeviklik, konfor, cep dostu: editör puanı.'), ('NADİR', '★★★: sınıfının referans modellerinden biri.')]), ''),
    ('gece', big('gece', '★', 'ÖZEL YETENEK', 'Düşük devir çekişi. 68 Nm tork 6.500 dev/dk\'da geliyor. Trafikte vites küçültmeden toparlıyor.'), ''),
    ('lime', end('SIRADAKİ KART HANGİ MOTOR?', 'Yorumlara yaz, en çok istenen bir sonraki kart olsun. Hangisi senin garajında?'), ''),
], """Garaj Kartları serisi başlıyor: #007 Yamaha MT-07 🃏

Güç ve tork gerçek veri. Çeviklik, konfor ve cep dostu editör puanı.

Sıradaki kart hangi motor olsun? En çok istenen bir sonraki kart 👇

Foto: Chanokchon, CC BY-SA 4.0 (Wikimedia Commons). Çeviklik, konfor, cep dostu: editör puanı.""",
    brand=True, cover_from='K6-Garaj')

# 7 Atölye: zincir bakımı
CHAIN = ''.join(f'<div style="position:absolute;left:{x}px;top:{y}px;width:150px;height:70px;border:16px solid {O};border-radius:40px"></div>' for x, y in [(-30, 620), (100, 620), (230, 620), (360, 620), (490, 620), (620, 620), (750, 620), (880, 620), (1010, 620)])
post('07-atolye-zincir-bakimi', 'Atölye, sayı 06', [
    ('gece', CHAIN + cover('gece', 'ZİNCİR', 'ZİNCİR BAKIMI 5 ADIMDA', 'Kaydır: ne zaman, nasıl, ne kadar.', size=380), ''),
    ('bone', big('bone', '01', 'NE ZAMAN?', 'Çoğu üretici 500 ila 1.000 km\'de bir yağlamayı önerir. Yağmurda sürdüysen hemen. Esas olan kendi kılavuzundaki değer.'), ''),
    ('gece', big('gece', '02', 'ÖNCE TEMİZLE', 'Zincir temizleyici ve yumuşak fırça. O-ring zincirde tel fırça ve basınçlı su kullanma, contalara zarar verir.'), ''),
    ('orange', big('orange', '03', 'ILIKKEN YAĞLA', 'Kısa bir sürüşten sonra yağ daha iyi işler. Spreyi zincirin iç yüzüne, dişliye değdiği tarafa sık.'), ''),
    ('bone', big('bone', '04', 'BEKLET, SİL', '10 ila 15 dakika bekle, fazlasını bezle al. Fazla yağ toz ve kum toplar, zinciri daha hızlı aşındırır.'), ''),
    ('gece', big('gece', '05', 'GERGİNLİK', 'Boşluğu alt koldaki orta noktadan ölç. Doğru aralık kılavuzunda yazar. Çok gergin de çok gevşek de zarar.'), ''),
    ('lime', end('ZİNCİRİ EN SON NE ZAMAN YAĞLADIN?', 'Dürüst ol. Yorumlara yaz, kaydet, bir dahakine bak.'), ''),
], """Zincir bakımı 5 adımda ⛓️

1. Ne zaman?
2. Önce temizle
3. Ilıkken yağla
4. Beklet, sil
5. Gerginliği kontrol et

Zincirini en son ne zaman yağladın? Dürüst ol 👇

Not: Aralık ve gerginlik değerleri motora göre değişir, esas olan kendi kullanım kılavuzun.""",
    brand=False)

# 8 Bir Bakışta: lastik kodu
def tire_decode():
    parts = [('180', 'Taban genişliği, mm'), ('55', 'Yanak yüksekliği, genişliğin %55\'i'), ('ZR', 'Z: 240 km/s üstüne uygun. R: radyal yapı'), ('17', 'Jant çapı, inç'), ('73', 'Yük indeksi: lastik başına 365 kg'), ('W', 'Hız indeksi: 270 km/s\'ye kadar')]
    t = TH['bone']
    code = f'<div class="ec" style="font-size:150px;line-height:.9;white-space:nowrap;text-shadow:{t["vhs"]}">180/55 ZR17 73W</div>'
    rows = ''.join(f"""<div style="display:grid;grid-template-columns:150px 1fr;gap:20px;align-items:baseline;border-top:2px solid {G};padding:22px 0">
<span class="ec" style="font-size:76px;line-height:.9;color:{O}">{k}</span><span style="font-weight:600;font-size:37px;line-height:1.25">{v}</span></div>""" for k, v in parts)
    return f"""<div style="position:absolute;left:48px;right:48px;top:124px;bottom:96px;display:flex;flex-direction:column;justify-content:space-between">
{code}<div>{rows}<p style="margin:14px 0 0;font-weight:500;font-size:24px;color:{t['sub']}">Örnek: MT-07 arka lastik ölçüsü. Ön lastik 120/70 ZR17.</p></div></div>"""
post('08-bir-bakista-lastik-kodu', 'Bir Bakışta, lastik', [
    ('bone', cover('bone', '180/55', 'LASTİĞİNDEKİ KOD NE DİYOR?', 'Kaydır: 6 parça, 1 tarih.', ph=MT('80% 74%', size='300%', top=420, h=600), size=300), CR_MT),
    ('bone', tire_decode(), ''),
    ('gece', big('gece', 'DOT', '2324 NE DEMEK?', 'DOT kodunun son 4 hanesi üretim tarihi: 2324, 2024\'ün 23. haftası. Kauçuk zamanla sertleşir; yeni aldığın lastik çok eski olmasın.'), ''),
    ('orange', big('orange', '!', 'ÖLÇÜYÜ DEĞİŞTİRME', 'Ön ve arka ölçüyü üretici belirler. Farklı ölçü takmadan önce kullanım kılavuzuna ve ruhsata bak.'), ''),
    ('lime', end('LASTİĞİNİN DOT KODU KAÇ?', 'Yanağa bak, yorumlara yaz. Kaç yaşında olduğunu birlikte okuyalım.'), ''),
], """Lastiğinin yanağındaki kod ne diyor? 🛞

180/55 ZR17 73W: genişlik, yanak oranı, yapı, jant, yük ve hız. Bir de DOT kodundaki üretim tarihi.

Lastiğinin DOT kodu kaç? Yorumlara yaz, birlikte okuyalım 👇

Örnek ölçü: Yamaha MT-07 arka lastik. Foto: Chanokchon, CC BY-SA 4.0 (Wikimedia Commons).""",
    brand=True)

# 9 Yol Notu: yağmur
post('09-yol-notu-yagmur', 'Yol Notu, sayı 04', [
    ('orange', cover('orange', 'YAĞMUR', 'YAĞMURDA 5 KURAL', 'Kaydır: hangisini zaten yapıyorsun?', ph=RD('60% 55%', top=420, h=600, f=BW), size=380), CR_RD),
    ('gece', big('gece', '01', 'İLK YAĞMUR EN KAYGAN', 'Yağmurun ilk dakikaları asfalttaki yağı ve tozu yüzeye çıkarır. En tehlikeli an budur, yavaşla.'), ''),
    ('bone', big('bone', '02', 'BOYA, RÖGAR, RAY', 'Yol çizgisi, metal kapak ve ray ıslakken çok kayar. Üstünden geçmen gerekiyorsa motoru dik, gazı sabit tut.'), ''),
    ('orange', big('orange', '03', 'MESAFEYİ İKİYE KATLA', 'Islak zeminde fren mesafesi uzar. Öndeki araçla aranı kuru havadakinin iki katına çıkar.'), ''),
    ('gece', big('gece', '04', 'YUMUŞAK ELLER', 'Frene kademeli bas, gazı yumuşak aç. Asıl freni motor dikken yap, yatarken değil.'), ''),
    ('bone', big('bone', '05', 'GÖRÜNÜR OL', 'Yağmurda seni görmek zorlaşır. Reflektif yelek ya da parlak renkli yağmurluk giy, farın açık olsun.'), ''),
    ('lime', end('YAĞMURDA SÜRER MİSİN, BEKLER MİSİN?', 'Yorumlara yaz. Bu karuseli yağmurda süren bir arkadaşına gönder.'), ''),
], """Yağmurda 5 kural 🌧️

1. İlk yağmur en kaygan
2. Boya, rögar, ray
3. Mesafeyi ikiye katla
4. Yumuşak eller
5. Görünür ol

Yağmurda sürer misin, bekler misin? 👇

Foto: shankar s., CC BY 2.0 (Wikimedia Commons).""",
    brand=False)

# 10 Ekipman: mont seviyeleri
def ladder():
    t = TH['bone']
    rows = [('AAA', 'En yüksek koruma. Sürtünme ve darbe, sportif ve uzun yol.'), ('AA', 'Yüksek koruma. Tur ve günlük kullanım.'), ('A', 'Temel koruma. Şehir içi, daha hafif.'), ('B', 'Sürtünmeye dayanır ama darbe koruması yok.'), ('C', 'Tek başına koruma değil. Korumalı içlik gibi.')]
    r = ''.join(f"""<div style="display:grid;grid-template-columns:220px 1fr;gap:20px;align-items:center;border-top:2px solid {G};padding:24px 0">
<span class="ec" style="font-size:104px;line-height:.85;color:{O if i == 0 else G}">{k}</span><span style="font-weight:600;font-size:37px;line-height:1.25">{v}</span></div>""" for i, (k, v) in enumerate(rows))
    return f"""<div style="position:absolute;left:48px;right:48px;top:124px;bottom:96px;display:flex;flex-direction:column;justify-content:space-between">
<h2 class="ec" style="margin:0;font-size:120px;line-height:.88;text-shadow:{t['vhs']}">EN 17092 SINIFLARI</h2><div>{r}</div></div>"""
post('10-ekipman-mont-siniflari', 'Ekipman Masası, mont', [
    ('lime', cover('lime', 'AAA', 'MONT ETİKETİNDEKİ HARFLER', 'Kaydır: AAA, AA, A, B, C ne demek?', size=520), ''),
    ('bone', ladder(), ''),
    ('gece', big('gece', '01', 'KORUMALAR AYRI ETİKET', 'Omuz ve dirsek korumaları EN 1621-1, sırt koruması EN 1621-2. Seviye 2, seviye 1\'den daha fazla darbe emer.'), ''),
    ('orange', big('orange', '02', 'AAA HER ZAMAN ŞART DEĞİL', 'Şehir içi günlük kullanımda A ya da AA çoğu sürücüye yeter. Asıl önemli olan her sürüşte giymek.'), ''),
    ('lime', end('SENİN MONTUNDA HANGİ HARF VAR?', 'Etikete bak, yorumlara yaz. Bilmiyorsan fotoğrafını at, birlikte bakalım.'), ''),
], """Mont etiketindeki AAA, AA, A ne demek? 🧥

EN 17092 standardı montları koruma seviyesine göre 5 sınıfa ayırır. Omuz, dirsek ve sırt korumalarının da ayrı etiketi var.

Senin montunda hangi harf var? Etikete bak, yorumlara yaz 👇""",
    brand=False)

TAGS_BASE = '#motosiklet #motor #motorcu #motosikletci #motosikletsürüşü #ridersensetr'
EXTRA = {
    '01': '#yamaha #mt07 #nakedbike #ilkmotor', '02': '#kask #motosikletkaski #fullface #motorekipmani',
    '03': '#kışsürüşü #motorbakımı #güvenlisürüş', '04': '#a2ehliyet #motorehliyeti #mt07',
    '05': '#mt07 #motoranatomisi #teknik', '06': '#mt07 #garajkartları #motorkoleksiyonu',
    '07': '#zincirbakımı #motorbakımı #kendinyap', '08': '#motorlastiği #lastik #teknik',
    '09': '#yağmurdasürüş #güvenlisürüş #motorcuipuçları', '10': '#motormontu #motorekipmani #güvenlik',
}

def build():
    import json
    from playwright.sync_api import sync_playwright
    review = SCR / 'review'
    meta = []
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome')
        pg = b.new_page(viewport={'width': 1080, 'height': 1350}, reduced_motion='reduce')
        for po in POSTS:
            d = OUT / po['slug']
            if d.exists(): shutil.rmtree(d)
            d.mkdir(parents=True)
            n = len(po['slides'])
            secs = []
            for i, sl in enumerate(po['slides'], 1):
                if sl is None:
                    secs.append(None); continue
                theme, inner, credit = sl
                secs.append(page(theme, inner, po['label'], i, n, credit))
            doc = d / 'slides.html'
            body = ''.join(s for s in secs if s)
            doc.write_text(f'<!doctype html><html lang="tr"><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Saira+Extra+Condensed:wght@700;800;900&family=Saira:wght@400;500;600;700;800;900&display=swap" rel="stylesheet"><style>{CSS}</style></head><body>{body}</body></html>', encoding='utf-8')
            pg.goto(doc.as_uri()); pg.wait_for_load_state('networkidle'); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(300)
            loc = pg.locator('section.s')
            k = 0
            for i, s in enumerate(secs, 1):
                outp = d / f'{i:02d}.png'
                if s is None:
                    src = review / f"{po['cover_from']}.png"
                    shutil.copy(src, outp)
                else:
                    loc.nth(k).screenshot(path=str(outp)); k += 1
            num = po['slug'][:2]
            tags = ('#reklam ' if po['brand'] else '') + TAGS_BASE + ' ' + EXTRA[num]
            cap = ('#reklam\n\n' if po['brand'] else '') + po['caption'].strip() + '\n\n' + tags
            (d / 'caption.txt').write_text(cap, encoding='utf-8')
            meta.append(dict(slug=po['slug'], slides=n, brand=po['brand'], caption=cap))
        b.close()
    (OUT / 'posts.json').write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding='utf-8')
    print('ok', len(meta))

if __name__ == '__main__':
    build()

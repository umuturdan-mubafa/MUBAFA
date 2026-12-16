"""Siteyi icerik/ ve veri/ dosyalarindan _site/ klasorune kurar."""
import html, os, pathlib, re, shutil, urllib.parse
import markdown, yaml
from PIL import Image, ImageOps

ROOT = pathlib.Path(__file__).parent
OUT = ROOT / "_site"
BASE = os.environ.get("BASE", "").rstrip("/")
AY = yaml.safe_load((ROOT / "veri/ayarlar.yml").read_text(encoding="utf-8"))
TEMA = os.environ.get("TEMA") or AY.get("tasarim") or ""
ANA = yaml.safe_load((ROOT / "veri/anasayfa.yml").read_text(encoding="utf-8"))

def e(v):
    return html.escape(str(v or ""), quote=True)

def u(path):
    """Site ici adresi alt klasor yayinina uygun hale getirir."""
    path = str(path or "")
    if path.startswith("/") and not path.startswith("//"):
        return e(BASE + urllib.parse.quote(path, safe="/#?=&%"))
    return e(path)

def md(text):
    out = markdown.markdown(text or "", extensions=["tables", "nl2br"])
    return re.sub(r'(src|href)="/(?!/)', lambda m: f'{m[1]}="{BASE}/', out)

def load(folder):
    items = []
    for f in sorted((ROOT / "icerik" / folder).glob("*.md")):
        parts = re.split(r"^---\s*$", f.read_text(encoding="utf-8"), maxsplit=2, flags=re.M)
        meta = yaml.safe_load(parts[1]) or {}
        meta.update(slug=f.stem, body=parts[2] if len(parts) > 2 else "")
        items.append(meta)
    return items

URUNLER = sorted((p for p in load("urunler") if p.get("yayinda", True)),
                 key=lambda p: (p.get("sira") if p.get("sira") is not None else 999, p.get("title", "")))
YAZILAR = sorted(load("yazilar"), key=lambda p: str(p.get("date", "")), reverse=True)
SAYFALAR = load("sayfalar")

def soru(urun=None):
    konu = f"{urun} hakkında bir sorum var." if urun else "Bir sorum var."
    number = re.sub(r"\D", "", str(AY.get("whatsapp", "")))
    return e(f"https://wa.me/{number}?text={urllib.parse.quote('Merhaba, web sitenizden yazıyorum. ' + konu)}")

def wa(urun=None):
    text = AY.get("whatsapp_mesaji", "").replace("{urun}", urun) if urun else "Merhaba, bir sorum var."
    number = re.sub(r"\D", "", str(AY.get("whatsapp", "")))
    return e(f"https://wa.me/{number}?text={urllib.parse.quote(text)}")

def img(src, alt="", cls="", lazy=True):
    if not src:
        return ""
    return f'<img src="{u(src)}" alt="{e(alt)}" class="{cls}"' + (' loading="lazy">' if lazy else ">")

def page(path, title, body, desc=None, urun=None):
    menu = [("Dükkan", "/zeytinyagi/"), ("Çiftliğimiz", "/blog/ciftligimiz/"),
            ("Polifenol Hakkında", "/blog/yuksek-polifenollu-zeytinyagi/"), ("Blog Yazılarımız", "/blog/")]
    if TEMA == "hikaye":
        menu = [("Hikayemiz", "/blog/munun-cocuklari/"), ("Çiftliğimiz", "/blog/ciftligimiz/"),
                ("Yazılar", "/blog/"), ("Yağlarımız", "/zeytinyagi/")]
    nav = "".join(f'<a href="{u(h)}">{t}</a>' for t, h in menu)
    full = AY["site_adi"] if not title else f'{title} | {AY["site_adi"]}'
    extra = f'<link rel="stylesheet" href="{u("/tema/" + TEMA + ".css")}">' if TEMA else ""
    if TEMA == "hikaye":
        extra = f'<link rel="stylesheet" href="{u("/tema/butik.css")}">' + extra
    doc = f'''<!doctype html>
<html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(full)}</title><meta name="description" content="{e(desc or AY["aciklama"])}">
<link rel="icon" href="{u(AY["logo"])}">
<link rel="stylesheet" href="{u("/tema/font.css")}"><link rel="stylesheet" href="{u("/tema/stil.css")}">{extra}</head><body class="{"butik hikaye" if TEMA == "hikaye" else TEMA}">
<div class="duyuru">{e(AY.get("duyuru"))}</div>
<header><a href="{u("/")}" class="logo">{img(AY["logo"], AY["site_adi"], lazy=False)}</a><button class="menu-dugme" type="button" aria-label="Menü" aria-expanded="false"><span></span><span></span><span></span></button><nav>{nav}</nav></header>
<main>{body}</main>
<section class="sor"><h2>Bize Her Şeyi Sorun (Zeytinlikten Bildiriyoruz!) 🌿</h2>
<p>Zeytinyağımız kadar berrak bir iletişim için buradayız! İster yeni hasat ne zaman diye sorun, ister "Salatama ne kadar döksem lezzet patlaması yaşarım?" diye danışın.</p>
<a class="btn wa" data-sayfa="{u(path.rstrip("/") + "/")}" href="{soru(urun)}">WhatsApp'tan yazın</a></section>
<footer><div><h3>Mubafa</h3>
<p><b>Meraklısına:</b> <a href="tel:{e(re.sub(r"[^0-9+]", "", str(AY["telefon"])))}">{e(AY["telefon"])}</a></p>
<p><b>Yazmayı Sevenlere:</b> <a href="mailto:{e(AY["eposta"])}">{e(AY["eposta"])}</a></p>
<p><b>Ziyaret Etmek İsteyenlere:</b> {e(AY["adres"])}</p></div>
<div><h3>Alo Zeytin Hattı! 📞</h3>
<p><a href="{u("/pages/kapimiz-ve-siselerimiz-size-hep-acik-/")}">Kapımız (Ve Şişelerimiz) Size Hep Açık! 🏠</a></p>
<p><a href="{u("/pages/gizlilik/")}">Gizlilik Sözleşmesi</a></p>
<p><a href="{e(AY["instagram"])}">Instagram</a> · <a href="{e(AY["youtube"])}">YouTube</a></p></div>
<small>Mubafa. - Tüm Hakları Saklıdır</small></footer>
<script src="{u("/tema/site.js")}"></script></body></html>'''
    target = OUT / path.strip("/") / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(doc, encoding="utf-8")

def govde(p):
    # yazinin basinda basligi tekrar eden satirlari atla
    sade = lambda x: re.sub(r"[#*_\s]", "", str(x)).replace("İ", "i").replace("I", "ı").lower()
    satirlar = str(p["body"]).split("\n")
    while satirlar and (not satirlar[0].strip() or sade(satirlar[0]) == sade(p["title"])):
        satirlar.pop(0)
    return md("\n".join(satirlar))

def buttons(p):
    if p.get("tukendi"):
        return '<div class="butonlar"><span class="tukendi">Tükendi</span></div>'
    sayfa = u("/" + p["slug"] + "/")
    b = f'<a class="btn wa" data-sayfa="{sayfa}" href="{wa(p["title"])}"><span class="uzun">WhatsApp\'tan </span>sipariş ver</a>'
    link = p.get("trendyol") or AY.get("trendyol_magaza")
    if link:
        b += f'<a class="btn ty" href="{e(link)}">Trendyol\'da incele</a>'
    return f'<div class="butonlar">{b}</div>'

def price(p):
    return f'<p class="fiyat">{e(p["fiyat"])} TL</p>' if AY.get("fiyat_goster") and p.get("fiyat") else ""

def cards(liste=None):
    out = ""
    for p in liste or URUNLER:
        link = u(f'/{p["slug"]}/')
        pics = p.get("gorseller") or []
        year = f'<span class="hasat">{e(p["hasat_yili"])} hasadı</span>' if p.get("hasat_yili") else ""
        out += f'<article><a href="{link}">{img(pics[0] if pics else "", p["title"])}{year}<h3>{e(p["title"])}</h3></a>{price(p)}{buttons(p)}</article>'
    return f'<div class="urunler">{out}</div>'

def posts():
    return '<div class="yazilar">' + "".join(
        f'<a href="{u("/blog/" + p["slug"] + "/")}">{img(p.get("gorsel"), p["title"])}<h3>{e(p["title"])}</h3><p>{e(p.get("ozet"))}</p></a>'
        for p in YAZILAR) + "</div>"

def home():
    slides = ""
    for s in ANA["slaytlar"]:
        card = ""
        if s.get("baslik"):
            card = f'<div class="kart"><h2>{e(s["baslik"])}</h2><p>{e(s.get("altbaslik"))}</p><a class="btn" href="{u(s.get("baglanti"))}">{e(s.get("dugme"))}</a></div>'
        mobile = f'<source media="(max-width:700px)" srcset="{u(s["gorsel_mobil"])}">' if s.get("gorsel_mobil") else ""
        slides += f'<div class="slayt"><picture>{mobile}{img(s["gorsel"], s.get("baslik"), lazy=False)}</picture>{card}</div>'
    tiles = "".join(f'<a class="kutu" href="{u(k["baglanti"])}">{img(k["gorsel"], k["baslik"])}<div><strong>{e(k["baslik"])}</strong><span>{e(k["altbaslik"])}</span><em>{e(k["dugme"])}</em></div></a>' for k in ANA["kutular"])
    icons = "".join(f'<a href="{u(i["baglanti"])}">{img(i["gorsel"], i["baslik"])}<span>{e(i["baslik"])}</span></a>' for i in ANA["yazi_simgeleri"])
    stories = "".join(f'<article>{img(h["gorsel"], h["baslik"])}<h2>{e(h["baslik"])}</h2>{md(h["metin"])}<a class="btn" href="{u(h["baglanti"])}">{e(h["dugme"])}</a></article>' for h in ANA["hikayeler"])
    band = "".join(f"<span>{e(x)}</span>" for x in ANA["sloganlar"])
    t = ANA["tanitim"]
    gallery = "".join(img(g, "Mubafa") for g in ANA["galeri"])
    bant = f'<div class="serit">{band}</div>'
    urunler = f'<section><h2>DÜKKAN</h2>{cards()}</section>'
    hikaye = f'<div class="hikayeler">{stories}</div>'
    kutu = f'<div class="kutular">{tiles}</div>'
    blog = f'<section><h2>BLOG YAZILARIMIZ</h2><div class="simgeler">{icons}</div></section>'
    tanit = f'<section class="orta"><h2>{e(t["baslik"])}</h2>{md(t["metin"])}<a class="btn" href="{u(t["baglanti"])}">{e(t["dugme"])}</a></section>'
    galeri = f'<section><h2><a href="{e(AY["instagram"])}">@MUBAFA</a></h2><div class="galeri">{gallery}</div></section>'
    sira = [bant, tanit, hikaye, urunler, kutu, blog, galeri] if TEMA == "dogal" else [bant, urunler, kutu, blog, tanit, bant, hikaye, galeri]
    if TEMA != "hikaye":
        page("/", "", f'<div class="slider">{slides}</div>' + "".join(sira))
        return
    k, bio = ANA["kapak"], ANA["biyodinamik"]
    k2 = ANA.get("kapak2") or {"gorsel": "/gorseller/38e48a26.webp", "baslik": "Yağlarımız", "altbaslik": "Erken hasat, soğuk sıkım", "dugme": "Yağlarımızı keşfedin", "baglanti": "/zeytinyagi/"}
    kareler = "".join(
        f'<div class="kare{" acik" if i == 0 else ""}">{img(x["gorsel"], x["baslik"], lazy=False)}<div><h1>{e(x["baslik"])}</h1><p>{e(x.get("altbaslik"))}</p><a class="btn" href="{u(x["baglanti"])}">{e(x["dugme"])}</a></div></div>'
        for i, x in enumerate([k, k2]))
    kapak = f'<div class="kapak-alani">{kareler}<span class="noktalar"><button type="button" aria-label="1. görsel" class="acik"></button><button type="button" aria-label="2. görsel"></button></span></div>'
    biyo = f'<section class="orta biyo"><h2>{e(bio["baslik"])}</h2>{md(bio["metin"])}</section>'
    yazilar = f'<section><h2>ZEYTİNLİKTEN YAZILAR</h2><div class="simgeler">{icons}</div></section>'
    y = ANA.get("yaglar") or {"gorsel": "/gorseller/e9e3a696.webp", "dugme": "Tüm yağlarımız"}
    yaglar = f'<section class="az"><h2>Erken Hasat Soğuk Sıkım Zeytinyağı</h2><a class="tek" href="{u("/zeytinyagi/")}">{img(y["gorsel"], "Yağlarımız")}<span class="btn">{e(y["dugme"])}</span></a></section>'
    od = ANA["oduller"]
    oduller = f'<section class="oduller"><h2>{e(od["baslik"])}</h2><div>' + "".join(
        f'<figure>{img(o.get("gorsel"), o["ulke"]) or "<span class=bos>★</span>"}<figcaption><b>{e(o["ulke"])}</b>' +
        "".join(f"<span>{e(x)}</span>" for x in [o.get("ad"), " · ".join(str(v) for v in [o.get("derece"), o.get("yil")] if v)] if x) +
        "</figcaption></figure>" for o in od["liste"]) + "</div></section>"
    bs = ANA["basin"]
    basin = f'<section class="basin"><h2>{e(bs["baslik"])}</h2>' + "".join(
        f'<a href="{e(x["baglanti"])}" target="_blank" rel="noopener"><small>{e(x["kaynak"])}</small><strong>{e(x["baslik"])}</strong><span>Haberi oku →</span></a>' for x in bs["haberler"]) + "</section>"
    page("/", "", kapak + yaglar + oduller + tanit + hikaye + biyo + bant + yazilar + galeri + basin)

def copy_images():
    (OUT / "gorseller").mkdir(parents=True, exist_ok=True)
    for f in (ROOT / "gorseller").rglob("*"):
        if not f.is_file():
            continue
        target = OUT / f.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        if f.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp"):
            with Image.open(f) as a:
                if max(a.size) > 2200:  # panelden yuklenen buyuk fotograflar
                    a = ImageOps.exif_transpose(a)
                    a.thumbnail((2200, 2200))
                    a.save(target, quality=85)
                    continue
        shutil.copy(f, target)

shutil.rmtree(OUT, ignore_errors=True)
OUT.mkdir()
copy_images()
shutil.copytree(ROOT / "tema", OUT / "tema")
home()
page("/zeytinyagi", "Erken Hasat Soğuk Sıkım Zeytinyağı", f'<section><h1>Erken Hasat Soğuk Sıkım Zeytinyağı</h1>{cards()}</section>')
for p in URUNLER:
    pics = p.get("gorseller") or []
    thumbs = "".join(f'<button type="button">{img(g, p["title"])}</button>' for g in pics)
    year = f'<p><b>Hasat yılı:</b> {e(p["hasat_yili"])}</p>' if p.get("hasat_yili") else ""
    page("/" + p["slug"], p["title"], f'''<section class="urun"><div class="foto">{img(pics[0] if pics else "", p["title"], "buyuk", False)}<div class="kucukler">{thumbs}</div></div>
<div><h1>{e(p["title"])}</h1>{year}{price(p)}{buttons(p)}<div class="metin">{md(p["body"])}</div></div></section>''', urun=p["title"])
page("/blog", "Blog Yazılarımız", f"<section><h1>Blog Yazılarımız</h1>{posts()}</section>")
for p in YAZILAR:
    page("/blog/" + p["slug"], p["title"], f'<article class="yazi">{img(p.get("gorsel"), p["title"], "kapak", False)}<h1>{e(p["title"])}</h1>{govde(p)}</article>', p.get("ozet"))
for p in SAYFALAR:
    page("/pages/" + p["slug"], p["title"], f'<article class="yazi">{img(p.get("gorsel"), p["title"], "kapak", False)}<h1>{e(p["title"])}</h1>{govde(p)}</article>')
print(f"{len(URUNLER)} urun, {len(YAZILAR)} yazi, {len(SAYFALAR)} sayfa -> {OUT}")

# Piezas del cielo: láminas de Bode (Uranographia VIII, 1801, dominio público) en foil de plata,
# papel del sobre como fondo continuo, cielo real del 7-ago-2027 en CDMX y portada.
# uso: python piezas.py <scratch> <proyecto> [laminas|papel|cielo|portada ...]
import sys, json, math, datetime, numpy as np, cv2
from PIL import Image, ImageOps, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS = None
S, P = sys.argv[1], sys.argv[2]; que = sys.argv[3:] or ['laminas', 'papel', 'cielo', 'portada']
A = P + '/arte/'; __import__('os').makedirs(A, exist_ok=True)

def rgba(rgb, a, f, q=80):
    im = np.dstack([np.broadcast_to(np.asarray(rgb, np.float32), a.shape + (3,)), a * 255])
    Image.fromarray(np.clip(im, 0, 255).astype(np.uint8), 'RGBA').save(A + f, quality=q, method=6, alpha_quality=52); print(f, a.shape[::-1], __import__('os').path.getsize(A + f) // 1024, 'KB')

def oval(h, w, cx=.5, cy=.5, rx=.5, ry=.5, d=.42):
    y, x = np.mgrid[:h, :w]; r = np.hypot((x / w - cx) / rx, (y / h - cy) / ry); t = np.clip((1 - r) / d, 0, 1); return t * t * (3 - 2 * t)

if 'laminas' in que:
    cv2.setNumThreads(2); g = Image.open(S + '/atlas/p8.jpg'); g.draft('L', (4777, 3583)); g = g.convert('L'); k = g.width / 1500.
    rot = [(620, 312, 777, 356), (742, 680, 830, 716), (262, 566, 368, 618), (572, 676, 648, 706), (880, 560, 900, 720)]   # rótulos que no van en una boda (Vultur, Cerberus, Vulpecula, Anser)
    print('lamina', g.size, flush=True)
    def lam(x0, y0, x1, y1, w, f, m, fuerza=1.0):
        c = g.crop((int(x0 * k), int(y0 * k), int(x1 * k), int(y1 * k))); h = round(w * (y1 - y0) / (x1 - x0)); c = np.asarray(c.resize((w, h), Image.LANCZOS), np.float32)
        fondo = cv2.GaussianBlur(cv2.morphologyEx(c, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8)), (0, 0), 18)     # papel sin el doblez central
        a = np.clip((1 - c / np.maximum(fondo, 1) - .035) / .55, 0, 1) ** .86 * fuerza
        q = np.ones((h, w), np.float32); e = w / (x1 - x0)
        for (rx0, ry0, rx1, ry1) in rot: q[max(0, int((ry0 - y0) * e)):max(0, int((ry1 - y0) * e)), max(0, int((rx0 - x0) * e)):max(0, int((rx1 - x0) * e))] = 0
        rgba((226, 233, 245), np.clip(a, 0, 1) * m(h, w) * np.clip(cv2.GaussianBlur(q, (0, 0), 5), 0.10, 1), f)
    # triángulo de verano: Vega (772,427) · Altair (437,968) · Deneb (334,267)
    lam(262, 180, 882, 1040, 800, 'triangulo.webp', lambda h, w: oval(h, w, .5, .5, .56, .54, .36), 1.0)
    lam(548, 300, 898, 712, 660, 'lira.webp', lambda h, w: oval(h, w, .51, .5, .52, .53, .34), 1.08)
    lam(52, 78, 712, 560, 860, 'cisne.webp', lambda h, w: oval(h, w, .5, .5, .53, .54, .40), 1.0)
    json.dump({'Vega': [(772 - 262) / 620, (427 - 180) / 860], 'Altair': [(437 - 262) / 620, (968 - 180) / 860], 'Deneb': [(334 - 262) / 620, (267 - 180) / 860]}, open(P + '/_src/arte/triangulo.json', 'w'))

if 'papel' in que:
    im = np.asarray(Image.open(S + '/sobre/out/sobre.jpg').convert('RGB'), np.float32)
    hoja = im.copy(); H0, W0 = hoja.shape[:2]
    lum = im.mean(2); base = cv2.GaussianBlur(cv2.erode(lum, np.ones((9, 9))), (0, 0), 9)
    foil = np.clip((lum - base - 14) / 120, 0, 1)
    yy, xx = np.mgrid[:H0, :W0]
    foil[np.hypot(xx - 385, yy - 689) < 168] = 0                      # sello
    for (xa, ya, xb, yb) in [(-6, 350, 268, 612), (774, 326, 494, 600)]:   # cordones
        d = np.abs((yb - ya) * xx - (xb - xa) * yy + xb * ya - yb * xa) / math.hypot(yb - ya, xb - xa)
        foil[(d < 17) & (yy > 300) & (yy < 640)] = 0
    # mosaico alto sin costura: parches del propio sobre con bordes suaves, unión por máximo
    W, H = 760, 3000; out = np.zeros((H, W), np.float32); f = cv2.resize(foil, (W, round(H0 * W / W0)), interpolation=cv2.INTER_AREA); hh = f.shape[0]
    def pon(p, y):
        n = p.shape[0]; t = np.clip(np.minimum(np.arange(n), np.arange(n)[::-1]) / 70., 0, 1)[:, None]; p = p * t
        for i in range(n): out[(y + i) % H] = np.maximum(out[(y + i) % H], p[i])
    aba, arr = f[int(hh * .60):], f[:int(hh * .40)]
    y = 0
    for p in [aba, arr[:, ::-1], aba[::-1, ::-1], arr[::-1], aba[:, ::-1], arr[::-1, ::-1]]: pon(p, y); y += H // 6
    rgba((224, 231, 244), out ** .9, 'constelaciones.webp', 74)
    # textura del papel (relieve fino) como mosaico gris neutro
    t = im[20:330, 10:320].mean(2); t = t - cv2.GaussianBlur(t, (0, 0), 14); t[np.abs(t) > 16] = 0; t = cv2.GaussianBlur(t, (0, 0), .6)
    t = np.block([[t, t[:, ::-1]], [t[::-1], t[::-1, ::-1]]]); Image.fromarray(np.clip(128 + t * 3.4, 0, 255).astype(np.uint8)).resize((480, 480)).save(A + 'papel.webp', quality=62); print('papel ok')

if 'cielo' in que:
    lat, lon = math.radians(19.36), -99.03; u = datetime.datetime(2027, 8, 8, 2, 0)            # 7-ago 20:00 en CDMX
    jd = (u - datetime.datetime(2000, 1, 1, 12)).total_seconds() / 86400; lst = math.radians((280.46061837 + 360.98564736629 * jd + lon) % 360)
    N = 1200; R = N * .5 - 50; c = N / 2; s = 2
    def pr(ra, de):
        ra, de = math.radians(ra), math.radians(de); h = lst - ra; al = math.asin(math.sin(lat) * math.sin(de) + math.cos(lat) * math.cos(de) * math.cos(h))
        az = math.atan2(-math.cos(de) * math.sin(h), math.sin(de) * math.cos(lat) - math.cos(de) * math.cos(h) * math.sin(lat)); r = R * math.tan((math.pi / 2 - al) / 2) if al > -1.2 else 9e9
        return c - r * math.sin(az), c - r * math.cos(az), al
    im = Image.new('L', (N * s, N * s), 0); d = ImageDraw.Draw(im)
    vl = Image.new('L', (N, N), 0); dv = ImageDraw.Draw(vl)
    for ft in json.load(open(S + '/cielo/mw.json'))['features']:
        if ft['id'] == 'ol1': continue
        lv = {'ol2': 40, 'ol3': 70, 'ol4': 96, 'ol5': 124}.get(ft['id'], 40)
        for poly in ft['geometry']['coordinates']:
            for ring in poly:
                q = [pr(a, b) for a, b in ring]
                if len(q) > 4 and max(math.hypot(x - c, y - c) for x, y, _ in q) < R * 6: dv.polygon([(x, y) for x, y, _ in q], fill=lv)
    vl = cv2.GaussianBlur(np.asarray(vl, np.float32), (0, 0), 20)
    for ft in json.load(open(S + '/cielo/constellations.lines.json'))['features']:
        for ln in ft['geometry']['coordinates']:
            q = [pr(a, b) for a, b in ln]
            for a, b in zip(q, q[1:]):
                if a[2] > 0 and b[2] > 0: d.line([a[0] * s, a[1] * s, b[0] * s, b[1] * s], fill=104, width=2)
    ns = {}
    for ft in json.load(open(S + '/cielo/stars.6.json'))['features']:
        x, y, al = pr(*ft['geometry']['coordinates']); m = float(ft['properties']['mag'])
        if al <= 0 or m > 5.3: continue
        r = max(.75, 4.9 - .98 * m) * s; d.ellipse([x * s - r, y * s - r, x * s + r, y * s + r], fill=int(min(255, 285 - 30 * max(m, 0))))
        ns[ft['id']] = (x / N, y / N, al)
    print('Vega', ns.get(91262), 'Altair', ns.get(97649), 'Deneb', ns.get(102098))
    a = np.asarray(im.resize((N, N), Image.LANCZOS), np.float32); y, x = np.mgrid[:N, :N]; rr = np.hypot(x - c, y - c)
    a[rr > R] = 0
    # limbo graduado, como el borde de una lámina de atlas
    b = Image.new('L', (N * s, N * s), 0); d = ImageDraw.Draw(b)
    for q, wd in [(R, 3), (R + 14, 2), (R + 40, 4)]: d.ellipse([(c - q) * s, (c - q) * s, (c + q) * s, (c + q) * s], outline=215, width=wd)
    for i in range(360):
        t = math.radians(i); r1 = R + (14 if i % 5 else 26)
        if i % 5 == 0 or i % 2 == 0: d.line([(c + R * math.sin(t)) * s, (c - R * math.cos(t)) * s, (c + r1 * math.sin(t)) * s, (c - r1 * math.cos(t)) * s], fill=190, width=2)
    a = np.maximum(a, np.asarray(b.resize((N, N), Image.LANCZOS), np.float32))
    rgba((228, 235, 247), a / 255, 'cielo.webp', 78)

if 'portada' in que:
    im = ImageOps.exif_transpose(Image.open(S + '/fotos/f3.jpg')).convert('RGB'); w, h = im.size; print('f3', w, h)
    c = im.crop((0, int(h * .10), w, int(h * .86))); c.thumbnail((1080, 1600), Image.LANCZOS)
    f = np.asarray(c, np.float32) / 255; L = f.mean(2, keepdims=True); f = L + (f - L) * .86                       # baja el amarillo del agua hacia la noche
    y = (f[..., 0] + f[..., 1]) / 2 - f[..., 2]; k = np.clip(y * 3.2 - .25, 0, 1)[..., None]; f = f * (1 - k * .55) + (L * np.array([.55, .70, .98])) * k * .55
    f = np.clip(f * np.array([.97, .985, 1.03]), 0, 1); Image.fromarray((f * 255).astype(np.uint8)).save(A + 'portada.jpg', quality=84, optimize=True, progressive=True); print('portada', c.size)

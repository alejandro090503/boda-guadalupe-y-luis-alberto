# Sobre de la plantilla 155 (boda-neidy-y-cesar) → azul marino, constelaciones de plata y sello L&G.
# uso: python sobre.py <trabajo> <salida> [video]
import sys, os, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
T, OUT = sys.argv[1], sys.argv[2]
FONT = os.path.join(os.path.dirname(T.rstrip('/\\')), 'fonts', 'PinyonScript-Regular.ttf')
os.makedirs(OUT, exist_ok=True)

def rampa(pts):
    x = np.linspace(0, 1, 1024); p = np.array([a for a, _ in pts]); c = np.array([b for _, b in pts], float)
    return np.stack([np.interp(x, p, c[:, i]) for i in range(3)], 1).astype(np.float32)
PAPEL = rampa([(0, (7, 19, 52)), (.05, (10, 27, 70)), (.16, (22, 46, 100)), (.34, (92, 108, 142)), (.55, (170, 180, 200)), (.8, (228, 233, 243)), (1, (255, 255, 255))])
ESMALTE = rampa([(0, (1, 12, 48)), (.10, (0, 34, 104)), (.22, (3, 66, 168)), (.45, (96, 140, 222)), (.75, (214, 226, 248)), (1, (255, 255, 255))])

def recolor(rgb):
    f = rgb.astype(np.float32) / 255
    L = f[..., 0] * .36 + f[..., 1] * .5 + f[..., 2] * .14
    i = np.clip(L * 1023, 0, 1023).astype(np.int32)
    rojo = np.clip(((f[..., 0] - f[..., 1]) - 1.15 * (f[..., 1] - f[..., 2]) - .06) * 9, 0, 1) * np.clip(1.3 - L * 1.5, 0, 1)
    rojo = cv2.GaussianBlur(rojo, (0, 0), 1.0)[..., None]
    return PAPEL[i] * (1 - rojo) + ESMALTE[i] * rojo

def interior(rgb, rec, cx, cy, r):
    """disco nuevo: quita C&N del esmalte y graba L&G en plata. Devuelve imagen float y máscara."""
    h, w = rgb.shape[:2]; yy, xx = np.mgrid[:h, :w]; d = np.hypot(xx - cx, yy - cy)
    f = rgb.astype(np.float32); oro = (((f[..., 1] - f[..., 2]) > 14) | (f.sum(2) > 230)) & (d < r)
    nl, lb = cv2.connectedComponents(oro.astype(np.uint8)); den = np.unique(lb[(d < r * .72) & oro]); oro = np.isin(lb, den[den > 0]) & oro
    m = cv2.dilate(oro.astype(np.uint8) * 255, np.ones((9, 9), np.uint8))
    m[d > r + 1] = 0
    x0, x1, y0, y1 = int(cx - r - 20), int(cx + r + 20), int(cy - r - 20), int(cy + r + 20)
    base = rec.copy(); sub = np.clip(base[y0:y1, x0:x1], 0, 255).astype(np.uint8)
    lim = cv2.inpaint(sub, m[y0:y1, x0:x1], 7, cv2.INPAINT_TELEA).astype(np.float32)
    lim = cv2.GaussianBlur(lim, (0, 0), 2.4) + np.random.default_rng(7).normal(0, 2.0, lim.shape[:2] + (1,)).astype(np.float32)
    a = (cv2.GaussianBlur(m[y0:y1, x0:x1], (0, 0), 1.6) / 255.)[..., None]
    base[y0:y1, x0:x1] = base[y0:y1, x0:x1] * (1 - a) + lim * a
    # monograma a 4x con bisel
    k = 4; S = int(2 * r * k); g = Image.new('L', (S, S), 0); dr = ImageDraw.Draw(g)
    F = lambda s: ImageFont.truetype(FONT, int(s * r * k))
    G2 = ImageFont.truetype(FONT.replace('PinyonScript', 'GreatVibes'), int(.60 * r * k))
    dr.text((S * .285, S * .47), 'L', font=F(1.10), fill=255, anchor='mm')
    dr.text((S * .735, S * .53), 'G', font=F(1.06), fill=255, anchor='mm')
    dr.text((S * .505, S * .535), '&', font=G2, fill=255, anchor='mm')
    M = np.asarray(g, np.float32) / 255; M = cv2.dilate(M, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    H = cv2.GaussianBlur(M, (0, 0), 5) * .6 + cv2.GaussianBlur(M, (0, 0), 2) * .4
    gx = cv2.Sobel(H, cv2.CV_32F, 1, 0, ksize=5); gy = cv2.Sobel(H, cv2.CV_32F, 0, 1, ksize=5)
    lz = np.clip(.60 - (gx * .62 + gy * .78) * .16, .10, 1)
    pl = PAPEL[(np.clip(lz * .92 + .06, 0, 1) * 1023).astype(int)]
    n = int(2 * r); pl = cv2.resize(pl, (n, n), interpolation=cv2.INTER_AREA); A = cv2.resize(M, (n, n), interpolation=cv2.INTER_AREA)[..., None]
    som = cv2.GaussianBlur(np.roll(A[..., 0], (3, 2), (0, 1)), (0, 0), 2.2)[..., None] * .42
    ox, oy = int(cx - r), int(cy - r); z = base[oy:oy + n, ox:ox + n]
    base[oy:oy + n, ox:ox + n] = (z * (1 - som)) * (1 - A) + pl * A
    return base, cv2.GaussianBlur((d < r).astype(np.float32), (0, 0), 1.2)

if __name__ == '__main__' and 'video' not in sys.argv:
    im = np.asarray(Image.open(T + '/sobre.jpg').convert('RGB'))
    rec = recolor(im); base, _ = interior(im, rec, 385, 689, 84)
    Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).save(OUT + '/sobre.jpg', quality=88, optimize=True, progressive=True)
    print('sobre ok')

if 'video' in sys.argv:
    W, H = 720, 1280
    cv2.setNumThreads(2)
    def cuadros():
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-threads', '2', '-i', T + '/orig.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
        while True:
            b = p.stdout.read(W * H * 3)
            if len(b) < W * H * 3: break
            yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
    f0 = next(cuadros()).copy(); g0 = cv2.cvtColor(f0, cv2.COLOR_RGB2GRAY)
    cx, cy, R = 360, 641, 128.5          # sello en el primer cuadro
    r = R * 84 / 137.; cx0, cy0 = float(cx), float(cy)
    rec0 = recolor(f0); nuevo, mk = interior(f0, rec0, cx0, cy0, r)
    yy, xx = np.mgrid[:H, :W]; sift = cv2.SIFT_create(700, contrastThreshold=.012); bf = cv2.BFMatcher()
    clahe = cv2.createCLAHE(3.0, (6, 6))
    def rasgos(g, x, y, q):              # recorte en vez de máscara (la máscara de SIFT falla en OpenCV 5)
        a, b = int(max(0, x - q)), int(max(0, y - q)); k, d = sift.detectAndCompute(clahe.apply(g[b:int(y + q), a:int(x + q)]), None)
        pt = np.float32([p.pt for p in k]).reshape(-1, 2) + (a, b) if k else np.zeros((0, 2)); ok = np.hypot(pt[:, 0] - x, pt[:, 1] - y) < q
        return pt[ok], d[ok] if d is not None else None
    k0, d0 = rasgos(g0, cx0, cy0, R * 1.0); print('rasgos', len(k0), flush=True)
    Hs = []; ult = np.eye(3); vivo = True
    for F_ in cuadros():
        g = cv2.cvtColor(F_, cv2.COLOR_RGB2GRAY); q = ult @ np.array([cx0, cy0, 1]); q = q[:2] / q[2]
        if g.mean() > 95: Hs.append(None); continue
        k, d = rasgos(g, q[0], q[1], R * 1.3); M = None
        if d is not None and len(k) > 12:
            ok = [a for a, b in bf.knnMatch(d0, d, k=2) if a.distance < .78 * b.distance]
            if len(ok) >= 10:
                M, inl = cv2.findHomography(np.float32([k0[a.queryIdx] for a in ok]), np.float32([k[a.trainIdx] for a in ok]), cv2.RANSAC, 2.5)
                if M is not None and (inl.sum() < 9 or not .6 < np.linalg.det(M[:2, :2]) < 1.6): M = None
        if M is not None: ult = M
        Hs.append(M)
    N = len(Hs)
    print('seguidos', sum(h is not None for h in Hs), 'de', N, 'primer hueco', next((i for i, h in enumerate(Hs) if h is None), None))
    # suavizar esquinas del sello en el tiempo (rellena huecos por interpolación)
    sq = np.float32([[cx0 - r, cy0 - r], [cx0 + r, cy0 - r], [cx0 + r, cy0 + r], [cx0 - r, cy0 + r]]).reshape(-1, 1, 2)
    P = np.array([cv2.perspectiveTransform(sq, h).reshape(8) if h is not None else np.full(8, np.nan) for h in Hs])
    t = np.arange(N)
    for j in range(8):
        v = ~np.isnan(P[:, j]); P[:, j] = np.interp(t, t[v], P[v, j]); q = np.pad(P[:, j], 3, 'edge'); P[:, j] = np.convolve(q, [.05, .12, .2, .26, .2, .12, .05], 'valid')
    enc = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', '24', '-i', '-', '-an', '-c:v', 'libx264', '-threads', '2', '-preset', 'medium', '-crf', '26',
                            '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT + '/sobre.mp4'], stdin=subprocess.PIPE)
    b0 = int(cx0 - r * 1.12), int(cx0 + r * 1.12), int(cy0 - r * 1.12), int(cy0 + r * 1.12)
    anillo = ((np.hypot(xx - cx0, yy - cy0) > r) & (np.hypot(xx - cx0, yy - cy0) < R * .84)).astype(np.float32)
    luzp = {}
    for i, F_ in enumerate(cuadros()):
        rec = recolor(F_)
        if F_.mean() < 235:
            M = cv2.getPerspectiveTransform(sq.reshape(4, 2), P[i].reshape(4, 2).astype(np.float32))
            x0, x1 = int(max(0, P[i][0::2].min() - 40)), int(min(W, P[i][0::2].max() + 40)); y0, y1 = int(max(0, P[i][1::2].min() - 40)), int(min(H, P[i][1::2].max() + 40))
            Tn = np.array([[1, 0, -x0], [0, 1, -y0], [0, 0, 1.]]) @ M; sz = (x1 - x0, y1 - y0)
            nn = cv2.warpPerspective(nuevo, Tn, sz, flags=cv2.INTER_CUBIC); a = cv2.warpPerspective(mk, Tn, sz)[..., None]
            rr = cv2.warpPerspective(rec0, Tn, sz); an = cv2.warpPerspective(anillo, Tn, sz) > .5
            z = rec[y0:y1, x0:x1]
            for ch in range(3):          # iguala luz del cuadro (destello, sombra) con el aro que rodea al monograma
                u, v = rr[..., ch][an], z[..., ch][an]
                if len(u) > 60:
                    s = np.clip(v.std() / (u.std() + 1e-3), .05, 1.12); mv = v.mean(); pr = luzp.get(ch)
                    if pr: s, mv = pr[0] * .82 + s * .18, pr[1] * .55 + mv * .45      # sin parpadeo
                    luzp[ch] = (s, mv); nn[..., ch] = (nn[..., ch] - u.mean()) * s + mv
            rec[y0:y1, x0:x1] = z * (1 - a) + nn * a
        enc.stdin.write(np.clip(rec, 0, 255).astype(np.uint8).tobytes())
    enc.stdin.close(); enc.wait(); print('video ok')

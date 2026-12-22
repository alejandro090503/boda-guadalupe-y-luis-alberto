# Arma index.html desde _src/pagina + los módulos que se conservan (_src/bloques). Correr después de cada cambio.
import io, re, os
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')) + '/'; A = R + '_src/pagina/'; B = R + '_src/bloques/'
rd = lambda p: io.open(p, encoding='utf-8').read()
def blo(f): return rd(B + f).partition('\n')[2].strip()
U = 'https://boda-guadalupe-y-luis-alberto.vercel.app'

an = ''.join('<div class="an" id="an-%s"><svg viewBox="0 0 132 132" aria-hidden="true"><circle class="c" cx="66" cy="66" r="49"/><circle class="g" cx="66" cy="66" r="62"/><circle class="a" cx="66" cy="66" r="57" stroke-dasharray="358.14" stroke-dashoffset="358.14"/></svg><div class="e" aria-hidden="true"></div><div class="n"><strong>00</strong><small>%s</small></div></div>' % x
             for x in [('d', 'Días'), ('h', 'Horas'), ('m', 'Minutos'), ('s', 'Segundos')])
ico = re.findall(r'<svg viewBox="0 0 64 64">.*?</svg>', blo('C1-itinerario.html'), re.S); assert len(ico) == 5, len(ico)
ico[3] = '<svg viewBox="0 0 64 64"><circle cx="24" cy="36" r="15"/><circle cx="40" cy="36" r="15"/><path d="M19 14 L24 9 L29 14 L24 21 Z"/></svg>'
piezas = ['ico-ceremonia', 'ico-recepcion', 'ico-cena', 'ico-baile', 'ico-fiesta']      # si existe arte/<nombre>.webp sustituye al trazo
ico = ['<img src="arte/%s.webp" alt="" width="140" height="140">' % f if os.path.exists(R + 'arte/%s.webp' % f) else i for f, i in zip(piezas, ico)]
pasos = [('Ceremonia religiosa', ''), ('Recepción', '<p>8:00 <small>pm</small></p>'), ('Cena', ''), ('Primer baile', ''), ('Fiesta', '')]
iti = '\n    '.join('<li class="r">%s<b aria-hidden="true"></b><div><h3>%s</h3>%s</div></li>' % (re.sub(r'\s*\n\s*', '', i).replace('<svg ', '<svg aria-hidden="true" '), n, h) for i, (n, h) in zip(ico, pasos))

gal = blo('C2-galeria.html').replace('<span class="lbl">Nuestros recuerdos</span>', '<p class="k r">Nuestros recuerdos</p>').replace('<h2 class="ttl">Galería</h2>', '<h2 class="t r d1">Galería</h2>').replace('<div class="gline"></div>', '')
rs = blo('C2-rsvp.html').replace('<span class="lbl">Confirmación</span>', '<p class="k r">Confirmación</p>').replace('<h2 class="ttl">¿Nos acompañas?</h2>', '<h2 class="t r d1">¿Nos acompañas?</h2>').replace('<div class="gline"></div>', '')
rs = re.sub(r'\s*<svg class="c2-rs-corner.*?</svg>', '', rs, flags=re.S).replace('<section id="rsvp"', '<section id="rsvp" class="s"').replace('class="c2-rs-card"', 'class="c2-rs-card marco"')
html = rd(A + 'cuerpo.html').replace('{{VINILO}}', blo('C2-vinilo.html')).replace('{{ANILLOS}}', an).replace('{{ITINERARIO}}', iti).replace('{{GALERIA}}', gal).replace('{{SALON}}', '<img class="salon" src="arte/salon.webp" alt="" width="900" height="700" decoding="async">' if os.path.exists(R + 'arte/salon.webp') else '').replace('{{RSVP}}', rs)
assert '{{' not in html

css = '\n'.join([blo('C2-galeria.css'), blo('C2-rsvp.css'), blo('C2-vinilo.css'), rd(A + 'estilo.css')])
sc = lambda s: s if s.lstrip().startswith('<script') else '<script>\n%s\n</script>' % s
viejo = rd(A + 'audio.js')
lim = "<script>window.ELY_LIMITE={url:'%s',base:'2027-07-07',tz:'America/Mexico_City'};</script>\n" % U
lim += sc(rd(os.path.expanduser('~') + '/.claude/skills/invitaciones-elysium/references/celestial/ely_limite.js')) if os.path.exists(os.path.expanduser('~') + '/.claude/skills/invitaciones-elysium/references/celestial/ely_limite.js') else ''
js = '\n'.join([sc(viejo), sc(blo('P-autoscroll.js')), sc(blo('C2-galeria.js')), sc(blo('C2-rsvp.js')), sc(blo('C2-vinilo.js')), sc(rd(A + 'guion.js')), '<!-- ELYSIUM FECHA LÍMITE -->', lim])
head = '''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#0A1B46">
<meta name="format-detection" content="telephone=no">
<title>Guadalupe &amp; Luis Alberto · 7 de agosto de 2027</title>
<meta name="description" content="Invitación de boda de Guadalupe y Luis Alberto. Sábado 7 de agosto de 2027, Ciudad de México.">
<meta property="og:title" content="Boda Guadalupe &amp; Luis Alberto · 7 ago 2027">
<meta property="og:description" content="Nos casamos. Sábado 7 de agosto de 2027, Ciudad de México.">
<meta property="og:type" content="website">
<meta property="og:image" content="%s/og-image.jpg">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<link rel="icon" href="arte/icono.png" type="image/png">
<link rel="preload" as="image" href="arte/sobre.jpg">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700&family=Cormorant+Garamond:ital,wght@0,600;0,700;1,600&family=Great+Vibes&family=Jost:wght@500;600;700&display=swap" rel="stylesheet">
<style>
%s
</style>
</head>
<body>
''' % (U, css)
out = head + html + '\n<script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/gsap.min.js"></script>\n' + js + '\n</body>\n</html>\n'
io.open(R + 'index.html', 'w', encoding='utf-8', newline='\n').write(out); print('index', len(out) // 1024, 'KB')

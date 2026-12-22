# SAVE THE DATE con las mismas piezas: sobre + portada + cuenta + aviso + cierre. Correr después de armar.py
import io, os, shutil
import armar as a

R = a.R
R2 = os.path.expanduser('~').replace('\\', '/') + '/save-the-date-guadalupe-y-luis/'
U2 = 'https://save-the-date-guadalupe-y-luis.vercel.app'


def entre(h, ini, fin):
    i = h.index(ini)
    return h[:i] + h[h.index(fin, i):]


def cambia(h, x, y):
    assert h.count(x) == 1, (h.count(x), x[:60])
    return h.replace(x, y)


h = entre(a.html, '<button id="navBtn"', '<main id="main-content">')
h = entre(h, '<section id="location"', '<footer id="fin">')
h = cambia(h, '<p class="k">Nos casamos</p>', '<p class="k std">Save the Date</p>')
h = cambia(h, 'los invitamos<br>a nuestra boda</h2>', 'nos casamos,<br>guarda la fecha</h2>')
i = h.index('https://calendar.google.com')
h = h[:i] + 'https://calendar.google.com/calendar/render?action=TEMPLATE&amp;text=Boda+de+Guadalupe+%26+Luis+Alberto&amp;dates=20270807/20270808&amp;details=Save+the+Date&amp;location=Ciudad+de+M%C3%A9xico' + h[h.index('"', i):]
AVISO = ('<section class="s" style="padding-top:20px"><p class="k r">Muy pronto</p><h2 class="t r d1">Invitación formal<br>próximamente</h2>'
         '<p class="p r">Te enviaremos los detalles de la ceremonia, la recepción y tu confirmación de asistencia.</p></section>\n')
h = cambia(h, '<footer id="fin">', AVISO + '<footer id="fin">')
h = cambia(h, 'Toca para abrir tu invitación', 'Toca para abrir el save the date')

cab = a.head.replace(a.U, U2).replace('<title>Guadalupe', '<title>Save the Date · Guadalupe').replace('content="Boda Guadalupe', 'content="Save the Date · Guadalupe')
cab = cab.replace('Invitación de boda de', 'Save the Date de').replace('</style>', '#hero .std{font-size:17px}\n</style>')
js = '\n'.join([a.sc(a.viejo), a.sc(a.blo('C2-vinilo.js')), a.sc(a.rd(a.A + 'guion.js'))])
with io.open(R2 + 'index.html', 'w', encoding='utf-8', newline='\n') as f:
    f.write(cab + h + '\n' + js + '\n</body>\n</html>\n')

COPIAR = {'arte': ['sobre.jpg', 'sobre.mp4', 'portada.jpg', 'constelaciones.webp', 'triangulo.webp', 'cielo.webp', 'icono.png'],
          'assets': ['flare-plata.webp', 'flare-plata-mini.webp'], 'img-c2': ['aguja.webp']}
for d, fs in COPIAR.items():
    os.makedirs(R2 + d, exist_ok=True)
    for f in fs:
        shutil.copy2(R + d + '/' + f, R2 + d + '/' + f)
shutil.copy2(R + 'og-image.jpg', R2 + 'og-image.jpg')
print('save the date', len(cab + h) // 1024, 'KB')

# Escribe _src/prompts.json (piezas opcionales que sustituyen a los trazos actuales)
import io, json, os
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')) + '/'
E = ("Style: fine copperplate engraving from an antique celestial atlas of around 1800, delicate parallel hatching and tiny stippling, printed in cool silver foil ink (#E2E9F5) on a flat solid navy blue background (#0A1B46). "
     "Only silver line work on navy: no gray fills, no gold, no other colors, no gradients, no glow, no 3D, no photograph, no text, no letters, no numbers, no border, no watermark.")


def ic(a, q):
    return dict(archivo='arte/%s.webp' % a, tipo='imagen', formato='1:1, 1024x1024', transparente=True, referencias=['arte/lira.webp'],
                prompt="Single centered icon, square 1:1 image, with generous empty margin around it. Subject: %s. Same scale, line weight and frontal view as the rest of its icon family. %s" % (q, E))


L = [
    ic('ico-ceremonia', "a small Mexican colonial parish church facade with one bell tower, a simple cross on top and an arched wooden door, with three tiny six-pointed engraved stars above it"),
    ic('ico-recepcion', "an elegant double door standing half open with light rays coming out as fine engraved lines, framed by two slender columns, with three tiny six-pointed engraved stars above it"),
    ic('ico-cena', "a dinner plate seen from above with a fork on the left and a knife on the right, and a small sprig of olive leaves resting on the plate, with three tiny six-pointed engraved stars above it"),
    ic('ico-baile', "a bride in a long dress and a groom in a suit dancing a waltz, full figures seen from the side, faces without detail, the hem of the dress dissolving into a trail of tiny six-pointed engraved stars"),
    ic('ico-fiesta', "two champagne coupes toasting, with tiny six-pointed engraved stars rising from the glasses like bubbles"),
    dict(archivo='arte/salon.webp', tipo='imagen', formato='9:7 horizontal, 1800x1400', transparente=True,
         referencias=['Foto real de la fachada del Salón Princess (Ermita Iztapalapa 1878, CDMX), tomada de Google Maps y adjunta'],
         prompt="Redraw the building in the attached photo as an engraving, keeping its real architecture, proportions, doors and windows faithful to the photo. Remove cars, people, cables, signs and any text. "
                "Night scene: a sky with a few tiny six-pointed engraved stars above the building. The drawing fades out softly into the empty navy background on all four sides, with no hard edges. " + E),
]
with io.open(R + 'prompts.json', 'w', encoding='utf-8') as f:
    json.dump(L, f, ensure_ascii=False, indent=1)
print('prompts', len(L))

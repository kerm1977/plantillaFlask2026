# ==============================================================
#   RUTAS SEO — montaje pSEO de La Tribu sobre seo_nucleo.py
#   Genera paginas de aterrizaje /cr/... desde la tabla event:
#   por provincia, provincia+dificultad, dificultad, tipo de
#   caminata y tipo de terreno. Anti-canibalizacion: menos de
#   3 eventos -> la pagina existe pero con noindex.
# ==============================================================
import os
import sys
import time
from datetime import datetime

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from flask import Blueprint, url_for
from seo_nucleo import SeoSite, Facet, slugify
from models_core import Event

bp = Blueprint('seo', __name__)

# Secciones standalone bajo /cr/<seccion>/<valor>
FACETAS_SEO = [
    Facet('dificultad', 'Dificultad', 'dificultades'),
    Facet('tipo', 'Tipo de caminata', 'tipos'),
    Facet('terreno', 'Tipo de terreno', 'terrenos'),
]

# Orden preferido de visualizacion; los valores reales se derivan de la
# BD (la tabla guarda 'Dificil' sin tilde, segun el caso).
_ORDEN_PROV = ['Cartago', 'San José', 'Puntarenas', 'Limón', 'Guanacaste',
               'Heredia', 'Internacional']
_ORDEN_DIF = ['paseo', 'basico', 'intermedio', 'dificil', 'avanzado']

ADJETIVO_FEM = {'paseo': 'de paseo', 'basico': 'básicas',
               'intermedio': 'intermedias', 'dificil': 'difíciles',
               'avanzado': 'avanzadas'}

PALABRAS_DIFICULTAD = {
    'paseo': 'suaves, ideales para familias y principiantes',
    'basico': 'accesibles, perfectas para iniciar en el senderismo',
    'intermedio': 'con desniveles moderados, para caminantes con algo de experiencia',
    'dificil': 'exigentes, con desniveles y trayectos largos',
    'avanzado': 'para excursionistas experimentados, alta exigencia física',
}


def _ordenar(valores, orden):
    """Ordena valores reales por su slug segun la lista preferida."""
    def clave(v):
        sl = slugify(v)
        return (orden.index(sl) if sl in orden else 99, sl)
    return sorted(valores, key=clave)

_CACHE_TTL = 600  # 10 min — las caminatas cambian poco


def _cargar_eventos():
    """Eventos publicos: sin Cotizacion (ocultos) ni suspendidos."""
    rows = (Event.query
            .filter(~Event.visitado.like('Cotizaci%'),
                    (Event.suspendida.is_(None)) | (Event.suspendida == False))
            .all())
    out = []
    for e in rows:
        out.append({
            'id': e.id,
            'nombre': (e.nombre_lugar or '').strip(),
            'provincia': (e.provincia or '').strip(),
            'dificultad': (e.dificultad or '').strip(),
            'tipo': (e.tipo_caminata or '').strip(),
            'terreno': (e.tipo_terreno or '').strip(),
            'km': e.kilometros,
            'precio': e.precio,
            'fecha': e.fecha_unica or e.fecha_inicio or '',
            'visitado': e.visitado or '',
        })
    return [r for r in out if r['nombre']]


def _km_texto(evs):
    kms = [e['km'] for e in evs if e['km']]
    if not kms:
        return ''
    return 'distancias promedio de %.1f km' % (sum(kms) / len(kms))


def _item(e):
    desc = ' · '.join(x for x in [
        e['provincia'], e['dificultad'],
        ('%g km' % e['km']) if e['km'] else ''] if x)
    return {
        'title': e['nombre'],
        'url': url_for('main.detalles_evento', event_id=e['id']),
        'desc': desc,
        'meta': {'event_id': e['id']},
    }


def _col(path, title, h1, intro, meta_desc, items, faqs=None,
         breadcrumbs=None, priority=0.6, kind='valor'):
    return {
        'path': path, 'title': title, 'h1': h1, 'intro': intro,
        'kind': kind,
        'meta_desc': meta_desc[:160],
        'breadcrumbs': breadcrumbs,
        'entries': [_item(e) for e in items[:60]],
        'raw_items': items,
        'faqs': faqs or [],
        'jsonld_extra': [],
        'indexable': len(items) >= 3,
        'lastmod': datetime.now().date().isoformat(),
        'priority': priority,
    }


def _faq_genericas(provincia=None, dificultad=None):
    donde = (' en %s' % provincia) if provincia else ' en Costa Rica'
    nivel = (' de dificultad %s' % dificultad.lower()) if dificultad else ''
    return [
        ('¿Cuáles son las mejores caminatas%s?' % donde,
         'La Tribu organiza caminatas%s%s en distintos parques, reservas '
         'y senderos de Costa Rica. Cada evento incluye itinerario, '
         'puntos de recogida y precio según la salida.' % (donde, nivel)),
        ('¿Cómo me apunto a una caminata?',
         'Entrá al detalle de la caminata, revisá fecha, precio y '
         'puntos de recogida, y registrate. Las reservas se confirman '
         'por la plataforma con los datos de pago indicados.'),
        ('¿Qué dificultad tiene cada caminata?',
         'Cada evento indica su nivel (Paseo, Básico, Intermedio, '
         'Difícil o Avanzado), el tipo de terreno y los kilómetros '
         'aproximados para que elijas según tu condición física.'),
        ('¿Cuánto cuestan las caminatas?',
         'El precio varía por evento según distancia, logística y '
         'entradas a parques. En cada página de detalle figura el '
         'monto, la moneda y si aplica precio de buseta aparte.'),
    ]


class Provider:
    """Encapsula los datos de La Tribu para seo_nucleo."""

    def __init__(self):
        self._cache = {'ts': 0.0, 'cols': None}

    def _colecciones(self):
        if self._cache['cols'] is not None and \
                time.time() - self._cache['ts'] < _CACHE_TTL:
            return self._cache['cols']
        self._cache['cols'] = self._construir()
        self._cache['ts'] = time.time()
        return self._cache['cols']

    def collections(self):
        return self._colecciones()

    def collection(self, parts):
        if not parts:
            return None
        key = '/cr/' + '/'.join(parts)
        return self._mapa().get(key)

    def _mapa(self):
        # el mapa se reconstruye junto con las colecciones (mismo TTL)
        if getattr(self, '_map_ts', None) != self._cache['ts'] or self._cache['cols'] is None:
            self._map = {c['path']: c for c in self._colecciones()}
            self._map_ts = self._cache['ts']
        return self._map

    def sitemap_extra(self):
        estaticas = [
            ('main.home', '1.0'),
            ('main.caminatas', '0.9'),
            ('main.caminatas_pendientes', '0.7'),
            ('main.caminatas_anio', '0.6'),
            ('main.caminatas_visitados', '0.6'),
        ]
        out = []
        for endpoint, prio in estaticas:
            try:
                out.append({'loc': url_for(endpoint, _external=True),
                            'changefreq': 'weekly', 'priority': prio})
            except Exception:
                pass
        return out

    # -- construccion de colecciones ----------------------------------

    def _construir(self):
        evs = _cargar_eventos()
        provincias = _ordenar({e['provincia'] for e in evs if e['provincia']},
                              [slugify(p) for p in _ORDEN_PROV])
        dificultades = _ordenar({e['dificultad'] for e in evs if e['dificultad']},
                                _ORDEN_DIF)
        cols = []
        # hub
        cols.append(_col('/cr', 'Guías de caminatas en Costa Rica | La Tribu',
                         'Guías de caminatas en Costa Rica',
                         'Explorá nuestras guías de senderismo organizadas '
                         'por provincia y nivel de dificultad.',
                         'Caminatas y senderismo en Costa Rica: guías por '
                         'provincia, dificultad, tipo de caminata y terreno.',
                         evs[:60], priority=0.9, kind='hub',
                         breadcrumbs=[('Inicio', '/'), ('Guías', '/cr')]))
        # provincias y provincia+dificultad
        for prov in provincias:
            items = [e for e in evs if e['provincia'] == prov]
            if items:
                cols.append(self._provincia(prov, items))
            for dif in dificultades:
                sub = [e for e in items if e['dificultad'] == dif]
                if sub:
                    cols.append(self._provincia_dificultad(prov, dif, sub))
        # secciones standalone
        cols += self._seccion('dificultades', 'Dificultad', dificultades,
                              lambda e, v: e['dificultad'] == v,
                              lambda v: 'Caminatas %s en Costa Rica'
                              % ADJETIVO_FEM.get(slugify(v), v.lower()))
        cols += self._seccion('tipos', 'Tipo de caminata',
                              sorted({e['tipo'] for e in evs if e['tipo']}),
                              lambda e, v: e['tipo'] == v,
                              lambda v: 'Caminatas %s en Costa Rica' % v.lower())
        cols += self._seccion('terrenos', 'Tipo de terreno',
                              sorted({e['terreno'] for e in evs if e['terreno']}),
                              lambda e, v: e['terreno'] == v,
                              lambda v: 'Caminatas en %s en Costa Rica' % v.lower())
        return cols

    def _provincia(self, prov, items):
        slug = slugify(prov)
        intro = ('Todas las caminatas y senderismo que La Tribu ha '
                 'organizado o registrado en %s: %d eventos entre '
                 'parques, reservas y senderos, desde paseos suaves '
                 'hasta rutas exigentes.' % (prov, len(items)))
        kms = _km_texto(items)
        if kms:
            intro += ' Con %s.' % kms
        difs = sorted({e['dificultad'] for e in items if e['dificultad']})
        faqs = _faq_genericas(provincia=prov)
        if difs:
            faqs.append(('¿Qué niveles de dificultad hay en %s?' % prov,
                         'En %s hay caminatas de nivel %s. Cada evento '
                         'muestra su dificultad exacta en el detalle.'
                         % (prov, ', '.join(difs))))
        crumbs = [('Inicio', '/'), ('Guías', '/cr'), (prov, '/cr/' + slug)]
        return _col('/cr/' + slug,
                    'Caminatas en %s | La Tribu' % prov,
                    'Caminatas y senderismo en %s' % prov,
                    intro,
                    'Caminatas en %s: %d eventos de senderismo con '
                    'itinerario, dificultad y puntos de recogida.'
                    % (prov, len(items)),
                    items, faqs=faqs, breadcrumbs=crumbs, priority=0.8,
                    kind='provincia')

    def _provincia_dificultad(self, prov, dif, items):
        pslug, dslug = slugify(prov), slugify(dif)
        nivel = PALABRAS_DIFICULTAD.get(slugify(dif), dif.lower())
        intro = ('Caminatas de dificultad %s en %s: %d eventos %s. '
                 'La Tribu te ayuda a elegir la ruta según tu nivel '
                 'físico y experiencia.' % (dif.lower(), prov, len(items),
                                            nivel))
        crumbs = [('Inicio', '/'), ('Guías', '/cr'),
                  (prov, '/cr/' + pslug),
                  (dif, '/cr/%s/%s' % (pslug, dslug))]
        return _col('/cr/%s/%s' % (pslug, dslug),
                    'Caminatas %s en %s | La Tribu' % (ADJETIVO_FEM.get(slugify(dif), dif.lower()), prov),
                    'Caminatas %s en %s' % (ADJETIVO_FEM.get(slugify(dif), dif.lower()), prov),
                    intro,
                    'Caminatas de dificultad %s en %s: %d eventos con '
                    'itinerario y puntos de recogida.' % (dif.lower(), prov,
                                                         len(items)),
                    items, faqs=_faq_genericas(provincia=prov, dificultad=dif),
                    breadcrumbs=crumbs, priority=0.7, kind='combo')

    def _seccion(self, url_base, label, valores, match, titulo_fn):
        """Indice + una pagina por valor para una seccion standalone."""
        out = []
        path = '/cr/' + url_base
        crumbs = [('Inicio', '/'), ('Guías', '/cr'), (label, path)]
        col = _col(path, '%s de caminatas | La Tribu' % label,
                   'Caminatas por %s' % label.lower(),
                   'Explorá las caminatas de La Tribu organizadas por %s.'
                   % label.lower(),
                   'Caminatas en Costa Rica clasificadas por %s.'
                   % label.lower(),
                   [], faqs=[], breadcrumbs=crumbs, priority=0.6,
                   kind='seccion')
        col['entries'] = [{'title': v, 'url': path + '/' + slugify(v),
                         'desc': '', 'meta': {}} for v in valores]
        col['indexable'] = True
        out.append(col)
        for v in valores:
            items = [e for e in _cargar_eventos() if match(e, v)]
            if not items:
                continue
            slug = slugify(v)
            vpath = path + '/' + slug
            titulo = titulo_fn(v)
            intro = ('%s: %d caminatas organizadas por La Tribu en '
                     'Costa Rica, con itinerario, dificultad y puntos '
                     'de recogida.' % (titulo, len(items)))
            crumbs = [('Inicio', '/'), ('Guías', '/cr'), (label, path),
                      (v, vpath)]
            out.append(_col(vpath, titulo + ' | La Tribu', titulo, intro,
                            '%s: %d caminatas en Costa Rica.'
                            % (titulo, len(items)),
                            items, faqs=_faq_genericas(), breadcrumbs=crumbs,
                            priority=0.7, kind='valor'))
        return out


provider = Provider()
seo_site = SeoSite(
    base_path='/cr',
    site_name='Caminatas La Tribu',
    home_url='/caminatas',
    min_items=3,
    facets=FACETAS_SEO,
    provider=provider,
    template='seo_collection.html',
    max_items=60,
)
seo_site.mount(bp)

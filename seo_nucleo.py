# ==============================================================
#   SEO NUCLEO — nucleo reusable de SEO programatico (pSEO)
#   Cualquier app de la fabrica lo monta con dos lineas:
#
#       from seo_nucleo import SeoSite
#       seo = SeoSite(nombre='Mi App', facets=[...], provider=mi_provider)
#       seo.mount(app)          # o seo.mount_blueprint(bp)
#
#   El provider es un objeto/callable que devuelve las colecciones:
#       provider.facets          -> [FacetSpec, ...]
#       provider.items(facet_filters) -> [dict, ...]  (dicts con claves
#           definidas en SeoSite: item_url, item_title, item_desc, ...)
#
#   Genera: paginas de aterrizaje por faceta y combinaciones, JSON-LD
#   (BreadcrumbList, ItemList, FAQPage, TouristAttraction), sitemap.xml
#   y robots.txt dinamicos, y regla anti-canibalizacion (min_items ->
#   noindex). No importa modelos ni Flask: el acoplamiento vive en el
#   provider de cada app.
# ==============================================================
import json
import re
import unicodedata
from xml.sax.saxutils import escape as xml_escape

# ------------------------------------------------------------------
# Slugs y texto
# ------------------------------------------------------------------

def slugify(text):
    """'San José' -> 'san-jose', 'Intermedio' -> 'intermedio'."""
    base = unicodedata.normalize('NFD', str(text or ''))
    base = ''.join(ch for ch in base if unicodedata.category(ch) != 'Mn')
    base = base.lower().strip()
    base = re.sub(r'[^a-z0-9]+', '-', base)
    return base.strip('-') or 'x'


def humanize(slug):
    """'san-jose' -> 'San Jose' (para titulos cuando no hay label real)."""
    return str(slug or '').replace('-', ' ').strip().title()


# ------------------------------------------------------------------
# JSON-LD
# ------------------------------------------------------------------

def jsonld(data):
    """Serializa un dict/lista como bloque <script type=application/ld+json>.
    Escapa '</' para que un dato nunca rompa el tag."""
    payload = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
    payload = payload.replace('</', '<\\/')
    return ('<script type="application/ld+json">' + payload + '</script>')


def breadcrumb_jsonld(trail, base_url=''):
    """trail: [(nombre, url_path_o_completo), ...] del inicio a la pagina."""
    items = []
    for i, (name, url) in enumerate(trail):
        items.append({
            '@type': 'ListItem',
            'position': i + 1,
            'name': name,
            'item': url if url.startswith('http') else base_url.rstrip('/') + url,
        })
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList',
            'itemListElement': items}


def itemlist_jsonld(name, items):
    """items: [{'name','url','description'?,'price'?,'currency'?}]"""
    elems = []
    for it in items:
        e = {'@type': 'ListItem',
             'position': len(elems) + 1,
             'name': it.get('name', ''),
             'url': it.get('url', '')}
        if it.get('description'):
            e['description'] = it['description']
        elems.append(e)
    return {'@context': 'https://schema.org', '@type': 'ItemList',
            'name': name, 'itemListElement': elems}


def faq_jsonld(faqs):
    """faqs: [('pregunta', 'respuesta'), ...]"""
    return {'@context': 'https://schema.org', '@type': 'FAQPage',
            'mainEntity': [
                {'@type': 'Question', 'name': q,
                 'acceptedAnswer': {'@type': 'Answer', 'text': a}}
                for q, a in faqs]}


def tourist_attraction_jsonld(name, url, description='', province='',
                              address_locality='', geo=None):
    """Ficha de un evento/lugar para rich results."""
    d = {'@context': 'https://schema.org', '@type': 'TouristAttraction',
         'name': name, 'url': url}
    if description:
        d['description'] = description
    if province or address_locality:
        d['address'] = {'@type': 'PostalAddress', 'addressCountry': 'CR'}
        if province:
            d['address']['addressRegion'] = province
        if address_locality:
            d['address']['addressLocality'] = address_locality
    if geo:
        d['geo'] = {'@type': 'GeoCoordinates', 'latitude': geo[0],
                    'longitude': geo[1]}
    return d


def event_jsonld(name, url, start_date=None, location='', description=''):
    d = {'@context': 'https://schema.org', '@type': 'Event', 'name': name,
         'url': url}
    if start_date:
        d['startDate'] = start_date
    if location:
        d['location'] = {'@type': 'Place', 'name': location}
    if description:
        d['description'] = description
    return d


# ------------------------------------------------------------------
# Sitemap y robots
# ------------------------------------------------------------------

def sitemap_xml(entries):
    """entries: [{'loc': url, 'lastmod': 'YYYY-MM-DD'?, 'changefreq'?, 'priority'?}]"""
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for e in entries:
        out.append('  <url><loc>%s</loc>' % xml_escape(e['loc'], {'"': '&quot;'}))
        if e.get('lastmod'):
            out.append('<lastmod>%s</lastmod>' % xml_escape(e['lastmod']))
        if e.get('changefreq'):
            out.append('<changefreq>%s</changefreq>' % xml_escape(e['changefreq']))
        if e.get('priority') is not None:
            out.append('<priority>%.1f</priority>' % float(e['priority']))
        out.append('</url>')
    out.append('</urlset>')
    return '\n'.join(out)


def robots_txt(sitemap_url, disallow=('/admin', '/api', '/login', '/logout')):
    lines = ['User-agent: *']
    for d in disallow:
        lines.append('Disallow: %s' % d)
    lines.append('Allow: /')
    lines.append('')
    lines.append('Sitemap: %s' % sitemap_url)
    return '\n'.join(lines) + '\n'


# ------------------------------------------------------------------
# SEO Site — fabrica de paginas de aterrizaje por facetas
# ------------------------------------------------------------------

class Facet:
    """Una dimension de segmentacion.

    key        : nombre de la faceta ('provincia')
    label      : etiqueta humana ('Provincia')
    url_base   : segmento de URL ('p' -> /cr/p/cartago)
    slug_map   : {'slug': valor_real_en_datos} — los slugs de URL nunca
                 exponen el valor crudo; el provider traduce.
    combine    : True si se permite combinar con otras facetas.
    """
    def __init__(self, key, label, url_base=None, slug_map=None,
                 combine=True):
        self.key = key
        self.label = label
        self.url_base = url_base or slugify(key)
        self.slug_map = slug_map or {}
        self.combine = combine


class SeoSite:
    """Nucleo pSEO. Monta en un Blueprint de Flask:

        seo = SeoSite(
            base_path='/cr',
            site_name='Caminatas La Tribu',
            home_url='/caminatas',
            min_items=3,
            facets=[Facet('provincia', 'Provincia', 'p'),
                    Facet('dificultad', 'Dificultad', 'd')],
            provider=provider,          # ver contrato abajo
            template='seo_collection.html',
        )
        seo.mount(bp)                   # registra /cr, /cr/<f>/..., sitemap, robots

    Contrato del provider (objeto o modulo):
        provider.collections() -> [Collection]
        provider.collection(path_parts) -> Collection | None

    Collection (dict o SimpleNamespace):
        path        : '/cr/cartago/intermedio'  (ruta completa)
        title       : 'Caminatas intermedias en Cartago'
        h1          : idem
        intro       : parrafo unico de introduccion
        meta_desc   : description <=160 chars
        breadcrumbs : [(nombre, path), ...]
        items       : [{'title','url','desc','meta'}]  items de la lista
        faqs        : [('pregunta','respuesta'), ...]
        jsonld_extra: [dict, ...] JSON-LD adicionales
        indexable   : bool  (False -> noindex)
        lastmod     : 'YYYY-MM-DD'
    """

    def __init__(self, base_path, site_name, provider, facets=(),
                 min_items=3, home_url='/', template=None,
                 page_title_suffix=None, max_items=60):
        self.base_path = base_path.rstrip('/')
        self.site_name = site_name
        self.provider = provider
        self.facets = list(facets)
        self.min_items = min_items
        self.home_url = home_url
        self.template = template
        self.page_title_suffix = page_title_suffix or site_name
        self.max_items = max_items

    # -- montaje ----------------------------------------------------

    def mount(self, target):
        """target: Flask app o Blueprint. Registra las rutas del sitio."""
        from flask import request, render_template, make_response, \
            redirect, url_for

        bp_self = self
        reserved = {'sitemap.xml', 'robots.txt'} | {f.url_base for f in self.facets}

        def _collections_index():
            return bp_self.provider.collections()

        def _collection_for(parts):
            return bp_self.provider.collection(parts)

        @target.route(bp_self.base_path + '/')
        @target.route(bp_self.base_path)
        def seo_hub():
            cols = _collections_index()
            return render_template(
                'seo_hub.html',
                collections=cols,
                seo=self,
                title='Guías de senderismo en Costa Rica',
                meta_desc='Guías de caminatas y senderismo en Costa Rica '
                          'organizadas por provincia y dificultad.',
            )

        # Ruta catch-all de colecciones: /cr/<parte1>/<parte2>/...
        @target.route(bp_self.base_path + '/<path:subpath>')
        def seo_collection(subpath):
            subpath = subpath.strip('/')
            if not subpath or subpath in reserved:
                return redirect(bp_self.base_path + '/')
            parts = [p for p in subpath.split('/') if p]
            col = _collection_for(parts)
            if col is None:
                if self._has_template('404.html'):
                    return render_template('404.html'), 404
                return 'No encontrado', 404
            return self._render(col, base_url=request.host_url.rstrip('/'))

        @target.route('/sitemap.xml')
        def seo_sitemap():
            entries = [{'loc': request.host_url.rstrip('/') + c['path'],
                        'lastmod': c.get('lastmod', ''),
                        'changefreq': 'weekly',
                        'priority': c.get('priority', 0.6)}
                       for c in _collections_index() if c.get('indexable', True)]
            # paginas fijas del sitio que el provider quiera anunciar
            entries += list(getattr(bp_self.provider, 'sitemap_extra', lambda: [])())
            xml = sitemap_xml(entries)
            resp = make_response(xml)
            resp.headers['Content-Type'] = 'application/xml; charset=utf-8'
            return resp

        @target.route('/robots.txt')
        def seo_robots():
            resp = make_response(robots_txt(
                request.host_url.rstrip('/') + '/sitemap.xml'))
            resp.headers['Content-Type'] = 'text/plain; charset=utf-8'
            return resp

    def _has_template(self, name):
        try:
            from flask import current_app
            return current_app.jinja_env.get_template(name) is not None
        except Exception:
            return False

    def _render(self, col, base_url):
        from flask import render_template
        indexable = col.get('indexable', True)
        abs_items = []
        for it in col.get('entries', []):
            it = dict(it)
            u = it.get('url', '')
            if u.startswith('/'):
                it['url'] = base_url.rstrip('/') + u
            abs_items.append(it)
        ld_blocks = [
            breadcrumb_jsonld(col.get('breadcrumbs') or
                              [(col.get('h1', 'Inicio'), col['path'])],
                              base_url=base_url),
            itemlist_jsonld(col.get('h1', col['title']), abs_items),
        ]
        if col.get('faqs'):
            ld_blocks.append(faq_jsonld(col['faqs']))
        ld_blocks += col.get('jsonld_extra', [])
        return render_template(
            self.template,
            collection=col,
            seo=self,
            title=col['title'],
            meta_desc=col.get('meta_desc', ''),
            canonical=col['path'],
            indexable=indexable,
            jsonld_blocks=[jsonld(b) for b in ld_blocks],
        )

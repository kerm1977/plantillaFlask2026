# ==============================================================
#   BLINDADO - NO MODIFICAR SIN PERMISO EXPLICITO DEL DUENO
#   Puerta de produccion hacia La Matriz en la red local.
#   Regla: el panel administrativo exige Superusuario; las apps publicas
#   solo se exponen bajo /matriz/<app> y jamas escriben en la BD de La Tribu.
# ==============================================================
import os
import re
import time
import unicodedata
from urllib.parse import quote
import urllib.error
import urllib.request

from flask import Response, redirect, render_template, request, session
from routes import bp

MATRIZ_ORIGEN = os.environ.get('MATRIZ_ORIGEN', 'http://192.168.100.129:8500').rstrip('/')
MATRIZ_HOST = MATRIZ_ORIGEN.split('://', 1)[-1].split(':', 1)[0]
HOP_HEADERS = {'connection', 'keep-alive', 'proxy-authenticate', 'proxy-authorization', 'te', 'trailers', 'transfer-encoding', 'upgrade'}
ADMIN_PREFIJOS = ('api', 'static', 'estudio', 'app', 'canales', 'estadisticas', 'bitacora', 'datos', 'preview', 'tplprev', 'crear', 'respaldar', 'actualizar', 'modulos', 'inyectar', 'ejecutar', 'conectar', 'arbol', 'zip', 'borrar')
RECURSOS_PREFIJOS = ADMIN_PREFIJOS + ('uploads', 'vendor', 'js', 'css', 'fonts', 'pwa', 'ver')
TIPOS_PUBLICOS = {'html', 'web', 'flask'}
_cache_apps = {'ts': 0.0, 'apps': []}


class RespuestaCruda:
    def __init__(self, cruda):
        self.status_code = getattr(cruda, 'status', getattr(cruda, 'code', 500))
        self.headers = cruda.headers
        self.content = cruda.read()
        self.encoding = cruda.headers.get_content_charset('utf-8')


class SinRedireccion(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


_abridor = urllib.request.build_opener(SinRedireccion)


def _obtener_crudo(destino, metodo='GET', datos=None, headers=None, timeout=30):
    # urllib queda verde con eventlet; curl_cffi podia bloquear al worker real.
    req = urllib.request.Request(destino, data=datos, headers=headers or {}, method=metodo)
    try:
        return RespuestaCruda(_abridor.open(req, timeout=timeout))
    except urllib.error.HTTPError as e:
        return RespuestaCruda(e)


def _slug(valor):
    base = unicodedata.normalize('NFKD', valor or '').encode('ascii', 'ignore').decode('ascii').lower()
    return re.sub(r'[^a-z0-9]+', '-', base).strip('-') or 'app'


def _apps_matriz():
    ahora = time.time()
    if ahora - _cache_apps['ts'] < 15 and _cache_apps['apps']:
        return _cache_apps['apps']
    try:
        resp = _obtener_crudo(MATRIZ_ORIGEN + '/api/apps', timeout=5)
        if resp.status_code == 200:
            import json
            _cache_apps['apps'] = json.loads(resp.content.decode('utf-8'))
            _cache_apps['ts'] = ahora
    except (OSError, ValueError, TimeoutError):
        pass
    return _cache_apps['apps']


def _mapa_apps():
    apps = [a for a in _apps_matriz() if (a.get('kind') or '') in TIPOS_PUBLICOS]
    conteo = {}
    for app in apps:
        base = _slug(app.get('name') or app.get('id'))
        conteo[base] = conteo.get(base, 0) + 1
    mapa = {}
    for app in apps:
        base = _slug(app.get('name') or app.get('id'))
        if conteo.get(base, 0) > 1:
            base = base + '-' + _slug(app.get('codigo') or app.get('id', '')[-4:])
        for clave in {base, (app.get('id') or '').lower(), (app.get('codigo') or '').lower()}:
            if clave:
                mapa[clave] = app
    return mapa


def _es_super():
    if session.get('role') == 'Superusuario':
        return True
    uid = session.get('user_id')
    if not uid:
        return False
    try:
        from models import User
        usuario = User.query.get(uid)
        if usuario and usuario.role == 'Superusuario':
            session['role'] = 'Superusuario'
            return True
    except Exception:
        pass
    return False


def _headers_entrada(prefijo=''):
    headers = {k: v for k, v in request.headers if k.lower() not in HOP_HEADERS and k.lower() not in ('host', 'accept-encoding')}
    if prefijo:
        headers['X-Forwarded-Prefix'] = prefijo
    return headers


def _reescribir(texto, content_type, prefijo):
    if 'text/html' in content_type:
        texto = re.sub(r'\b(href|src|action)=(["\'])/(?!/)', rf'\1=\2{prefijo}/', texto)
        texto = re.sub(r'\b(fetch|open)\((["\'])/(?!/)', rf'\1(\2{prefijo}/', texto)
    if 'javascript' in content_type or 'text/html' in content_type:
        patron = r'(["\'])/(' + '|'.join(RECURSOS_PREFIJOS) + r')/'
        texto = re.sub(patron, rf'\1{prefijo}/\2/', texto)
        texto = re.sub(r'(["\'])/(sw\.js|manifest\.json)', rf'\1{prefijo}/\2', texto)
    if 'text/css' in content_type:
        texto = re.sub(r'url\((["\']?)/(?!/)', rf'url(\1{prefijo}/', texto)
    return texto


def _respuesta(resp, prefijo):
    content_type = resp.headers.get('Content-Type', '').lower()
    contenido = resp.content
    if any(tipo in content_type for tipo in ('text/html', 'javascript', 'text/css')):
        codificacion = resp.encoding or 'utf-8'
        contenido = _reescribir(resp.content.decode(codificacion, 'replace'), content_type, prefijo).encode('utf-8')
    headers = {k: v for k, v in resp.headers.items() if k.lower() not in HOP_HEADERS and k.lower() != 'content-length'}
    salida = Response(contenido, status=resp.status_code, headers=headers)
    ubicacion = resp.headers.get('Location', '')
    if ubicacion.startswith('/'):
        salida.headers['Location'] = prefijo + ubicacion
    return salida


def _llamar(destino, prefijo):
    if request.query_string:
        destino += '?' + request.query_string.decode('utf-8', 'replace')
    datos = request.get_data()
    if not datos and request.method in ('GET', 'HEAD', 'OPTIONS'):
        datos = None
    try:
        resp = _obtener_crudo(
            destino,
            metodo=request.method,
            datos=datos,
            headers=_headers_entrada(prefijo),
            timeout=30,
        )
    except (OSError, TimeoutError, urllib.error.URLError):
        return Response('La aplicación de La Matriz no está disponible.', status=503, content_type='text/plain; charset=utf-8')
    return _respuesta(resp, prefijo)


def _destino_app(app, resto):
    resto = quote(resto, safe='/%')
    if (app.get('kind') or '') == 'flask':
        puerto = int(app.get('ota_port') or 0) + 2000
        return f'http://{MATRIZ_HOST}:{puerto}/' + resto
    return MATRIZ_ORIGEN + '/ver/' + app.get('id', '') + ('/' + resto if resto else '')


@bp.route('/matriz')
def matriz_raiz():
    return redirect('/matriz/')


@bp.route('/matriz/')
@bp.route('/matriz/<path:subpath>', methods=['GET', 'POST', 'PUT', 'PATCH', 'DELETE', 'OPTIONS'])
def matriz_proxy(subpath=''):
    partes = subpath.split('/', 1)
    posible = (partes[0] or '').lower()
    resto = partes[1] if len(partes) > 1 else ''
    app = _mapa_apps().get(posible) if posible else None
    if app:
        if not resto and not subpath.endswith('/'):
            return redirect('/matriz/' + posible + '/')
        return _llamar(_destino_app(app, resto), '/matriz/' + posible)

    # Fuera de las apps publicas, todo el panel/control de La Matriz queda protegido.
    if not _es_super():
        if not session.get('user_id'):
            mensaje = 'Ingrese con su cuenta Superusuario de La Tribu.'
            estado = 401
        else:
            mensaje = 'Su cuenta está activa, pero no tiene rol Superusuario. Puede ingresar aquí con una cuenta autorizada.'
            estado = 403
        return render_template('matriz_login.html', aviso=mensaje), estado
    return _llamar(MATRIZ_ORIGEN + '/' + quote(subpath, safe='/%'), '/matriz')

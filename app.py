# ==============================================================
#   BLINDADO - NO MODIFICAR SIN PERMISO EXPLICITO DEL DUENO
#   Explicar antes de editar. Contenido sagrado protegido.
# ==============================================================
# app.py
import contextlib
import io

# Eventlet emite avisos de deprecación/RLock aunque funcione correctamente;
# se silencian solo durante este parche inicial para mantener la consola operativa limpia.
with contextlib.redirect_stderr(io.StringIO()):
    try:
        import eventlet
        eventlet.monkey_patch()
    except Exception:
        pass

import os
import re
import html
from datetime import timedelta
from markupsafe import Markup
from flask import Flask, request, redirect
from werkzeug.middleware.proxy_fix import ProxyFix
from config import Config
from db import db, configure_db_uri
from routes import bp, inject_site_content
from routes.about import inject_site_context
from routes.cotizador import bp as bp_cotizador
from routes.seo import bp as bp_seo
from users import inject_superusers
from socketio_instance import socketio
from migrations import run_migrations

import models_core, models_forms, models_rifas, models_publicaciones, models_cotizador, models_home_media, models_tracking, models_bitacora  # Cargar todos los modelos


def inject_payment_methods():
    from models_core import PaymentMethod
    from helpers.req_cache import cached
    def _load():
        metodos = PaymentMethod.query.filter_by(is_active=True).order_by(PaymentMethod.orden, PaymentMethod.id).all()
        db.session.expunge_all()
        sinpes = [m for m in metodos if m.tipo == 'sinpe']
        cuentas = [m for m in metodos if m.tipo == 'cuenta']
        return {
            'payment_methods': metodos,
            'sinpe_methods': sinpes,
            'cuenta_methods': cuentas
        }
    return cached('payment_methods', 60, _load)


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    app.config['TEMPLATES_AUTO_RELOAD'] = True
    
    # Logging en INFO: DEBUG inunda la consola/disco en producción
    import logging
    logging.basicConfig(level=logging.INFO)
    
    # Configuración inteligente de Base de Datos
    app.config['SQLALCHEMY_DATABASE_URI'] = configure_db_uri()

    # Inicializar la base de datos con la app
    db.init_app(app)

    # Estáticos cacheables 12h: el navegador y Cloudflare (edge) sirven
    # imágenes/js/css sin consultar el origen en cada petición.
    app.send_file_max_age_default = timedelta(hours=12)

    # SQLite en modo WAL: las lecturas no bloquean al escritor.
    if app.config['SQLALCHEMY_DATABASE_URI'].startswith('sqlite'):
        with app.app_context():
            from sqlalchemy import event as _sa_event
            _sa_event.listen(db.engine, 'connect',
                             lambda conn, _rec: conn.execute('PRAGMA journal_mode=WAL'))

    # Inicializar Socket.IO (edición colaborativa en tiempo real de notas)
    socketio.init_app(app)

    # LEYENDA: La Tribu siempre debe servirse por HTTPS. Nunca se deben generar ni usar enlaces HTTP sin la S.
    # ProxyFix (Cloudflare) lee X-Forwarded-Proto para que Flask sepa que el usuario llega por HTTPS.
    app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)

    # Dominio canonico: une la sesion de latribu.top y www.latribu.top.
    # Sin esto, una persona podia iniciar sesion en www y aparecer fuera de sesion en el dominio sin www.
    @app.before_request
    def dominio_canonico():
        host = (request.host or '').split(':')[0].lower()
        if host == 'www.latribu.top':
            return redirect('https://latribu.top' + request.full_path.rstrip('?'), code=308)
        return None

    # Registrar las rutas
    app.register_blueprint(bp)
    app.register_blueprint(bp_cotizador)
    app.register_blueprint(bp_seo)

    # Inyectar variables de tema/texto en todos los templates
    app.context_processor(inject_site_context)
    app.context_processor(inject_payment_methods)

    @app.after_request
    def no_cache_private_pages(response):
        if request.path.startswith('/static'):
            # Sobreescribe el 'no-cache' que Flask pone en modo debug:
            # permite que Cloudflare sirva los estáticos desde el edge.
            response.headers['Cache-Control'] = 'public, max-age=43200'
            # El service worker NUNCA debe cachearse: si queda viejo,
            # los clientes no reciben las actualizaciones del sitio.
            if request.path == '/static/sw.js':
                response.headers['Cache-Control'] = 'no-cache, must-revalidate'
        elif request.path == '/cr' or request.path.startswith('/cr/')                 or request.path in ('/sitemap.xml', '/robots.txt'):
            # Paginas SEO publicas y semi-estaticas: cache de borde 30 min.
            response.headers['Cache-Control'] = 'public, max-age=1800'
        else:
            response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
            response.headers['Pragma'] = 'no-cache'
            response.headers['Expires'] = '-1'
        return response

    @app.template_filter('colones')
    def colones_filter(value):
        try:
            return f"₡{int(float(value)):,}"
        except (ValueError, TypeError, AttributeError):
            return value

    @app.template_filter('clean_html')
    def clean_html_filter(value):
        if not value:
            return ''
        text = str(value)
        text = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', text, flags=re.IGNORECASE | re.DOTALL)
        text = re.sub(r'<br\s*/?>', '\n', text, flags=re.IGNORECASE)
        text = re.sub(r'</p>', '\n', text, flags=re.IGNORECASE)
        text = re.sub(r'<[^>]+>', ' ', text)
        text = html.unescape(text)
        text = re.sub(r'[ \t]+', ' ', text)
        return Markup(text.strip())

    # Crear tablas e inyectar usuarios dentro del contexto de la aplicación
    with app.app_context():
        # Crea el archivo local_app.db y todas sus tablas si no existen
        db.create_all()
        
        # Aplicar migraciones manuales
        run_migrations()

        # Inyecta automáticamente los superusuarios
        inject_superusers()
        # Inyecta el contenido por defecto del sitio si no existe
        inject_site_content()

    # Respaldo automático de la BD en JSON cada 48 horas
    from modules import auto_backup
    auto_backup.iniciar(app)

    return app

if __name__ == '__main__':
    app = create_app()
    port = int(os.environ.get('PORT', 5050))
    socketio.run(app, debug=Config.DEBUG, host='0.0.0.0', port=port, use_reloader=False, allow_unsafe_werkzeug=True, log_output=False)
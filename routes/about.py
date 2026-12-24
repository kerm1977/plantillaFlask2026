# ==============================================================
#   BLINDADO - NO MODIFICAR SIN PERMISO EXPLICITO DEL DUENO
#   Explicar antes de editar. Contenido sagrado protegido.
# ==============================================================
import os
from flask import request, jsonify, session
from werkzeug.utils import secure_filename
from models import SiteContent
from db import db
from routes import bp, allowed_file, ALLOWED_IMAGE_EXTENSIONS

# ==========================================
# CONTENIDO EDITABLE DEL SITIO
# ==========================================
DEFAULT_SITE_CONTENT = {
    'quienes_somos': (
        "En San Diego de la Unión de Cartago, nace en el mes de Octubre, un grupo de senderismo llamado "
        "la tribu de los libres y hace referencia a las tribus en general que siempre han sido los guardianes "
        "y amantes de la naturaleza.\n\n"
        "Lleva como base la filosofía Ubuntu, proveniente de las tribus sudafricanas y que significa:\n\n"
        "\u201cSoy porque tú eres. Eres porque somos.\u201d\n\n"
        "Pero Ubuntu, ni su significado, se refieren a ningún dogma político, ni religión, sino... "
        "Se trata de una ética mundial que se enfoca en la lealtad propia y con los demás, englobando el "
        "sentido de la vida visto con ojos de lealtad, estabilidad emocional y hermandad que se resume en que:\n\n"
        "\u201cTenemos la responsabilidad sobre los demás, especialmente sobre los vulnerables, y el medio ambiente.\u201d\n\n"
        "La vida de la tribu, es la voluntad de vivir la solidaridad entre iguales. Por eso, la tribu hiking "
        "hace énfasis a uno de sus lemas que lleva desde sus inicios:\n\n"
        "\u201cEsta es una historia escrita, con el cariño y el corazón de sus miembros\u201d"
    ),
    'mision': (
        "Ser el grupo de senderismo de referencia en Costa Rica, promoviendo la naturaleza, la hermandad "
        "y la filosofía Ubuntu entre sus miembros y comunidades."
    ),
    'vision': (
        "Inspirar a cada persona a reconectar con la naturaleza y con los demás, forjando lazos de lealtad, "
        "solidaridad y respeto mutuo en cada caminata, pero promoviendo la participación activa y sincera "
        "de esta bonita actividad."
    ),
    'valores': (
        "Hermandad: Creemos en la fuerza del grupo y en que cada miembro es esencial para el todo.\n"
        "Ubuntu: \u201cSoy porque tú eres. Eres porque somos.\u201d Es nuestra guía de vida.\n"
        "Respeto a la naturaleza: Somos guardianes del entorno que recorremos.\n"
        "Solidaridad: Tenemos la responsabilidad sobre los demás, especialmente sobre los vulnerables y el medio ambiente."
    ),
    'oracion': (
        "GRACIAS SEÑOR POR ESTE HERMOSO DÍA QUE NOS HAS REGALADO.\n\n"
        "POR NUESTROS AMIGOS Y AMIGAS QUE NOS ACOMPAÑAN EN ESTA ACTIVIDAD Y AQUELLOS QUE NO PUDIERON ESTAR HOY CON NOSOTROS.\n\n"
        "NOS AMPARAMOS A TU PROTECCIÓN Y LA DE NUESTROS FAMILIARES QUE NOS ESPERAN EN CASA.\n\n"
        "PROTEGE A LOS INDEFENSOS QUE SUFREN LA AGRESIÓN Y ABANDONO DE CUALQUIER TIPO.\n\n"
        "PONEMOS A TODAS LAS PERSONAS QUE ESTÁN EN LOS HOSPITALES, A LOS PRIVADOS DE LIBERTAD Y DE MOVIMIENTO QUE DESEAN TENER LA OPORTUNIDAD QUE NOSOTROS TENEMOS EN ESTE DÍA... ACOMPÁÑALOS Y DALES FUERZA PARA VENCER SU ANGUSTIA.\n\n"
        "QUE TU PROTECCIÓN LLEGUE A LOS DEMÁS GRUPOS Y SENDERISTAS DEL MUNDO QUE COMPARTEN NUESTRA MISMA PASIÓN PARA QUE LLEVEMOS UN CORAZÓN PASIVO, ALEGRE Y SERENO CON UN ESPÍRITU PROTECTOR DE LA NATURALEZA Y NUESTRO ENTORNO, DISFRUTANDO ASÍ CADA PASO QUE DAMOS EN NUESTRA NACIÓN Y NUESTRA TIERRA.\n\n"
        "QUE HOY LA NATURALEZA Y LA MONTAÑA SE SOMETAN A TU ORDEN Y A TU PROTECCIÓN..... PARA QUE CONVIVAMOS CON ELLA DE MANERA PASIVA Y ARMONIOSA.\n\n"
        "FORTALECE NUESTRA AMISTAD, NUESTRA HERMANDAD Y DIOS CUBRA CON SU SANGRE PRECIOSA A ESTE GRUPO LLAMADO LA TRIBU."
    ),
    'nota': (
        "La Tribu de Los Libres es un grupo Privado del Cantón de La Unión de Cartago Costa Rica. Aunque somos Tour Operadores Oficiales del Camino de Costa Rica, no organizamos eventos fuera de nuestra comunidad de La Tribu. No estamos cerrados a agregar a más aventurer@s que deseen formar parte de esta comunidad, pero intentamos mantener un ambiente libre de indeseables situaciones y personas que con mala intención se acercan a La Tribu. Por respeto y seguridad de tod@s los caminantes decidimos cuántas personas llevaremos a ciertas rutas según su complejidad y dificultad. Preferimos la Personalización que lo masivo. Puedes comunicarte a los teléfonos 86227500 y 86529837.\n\n"
        "No publicamos las caminatas en Facebook ni en otra red social a menos que sea material como videos, música o fotografías. No aportamos horarios, fechas ni lugares de salida a menos que sea en el chat oficial de La Tribu, para mantener un perfil bajo ante personas mal intencionadas."
    ),
    'equipo': '',
    'musica': '',
    'caminatas_2027': 'Información de Prox Caminatas próximamente.',
    # Tema y textos administrables
    'site_title': 'La Tribu de los Libres',
    'home_welcome_title': 'Bienvenidos a la Tribu de los Libres',
    'home_welcome_message': 'Caminatas y familia',
    'home_button_text': 'Nuestras Caminatas',
    'home_hero_bg': '',
    'navbar_bg': '',
    'navbar_text_color': '',
    'caminatas_page_title': 'Caminatas de la Tribu',
    'caminatas_year': '2027',
    'por_definir_label': 'Por definir',
    'caminatas_section_bg': '',
    'footer_year': '2026',
    'footer_copyright_text': '',
    'back_button_bg': '',
    'admin_tools_bg': '',
    'primary_button_color': '',
    'secondary_button_color': '',
    'terminos': '',
    # Reglamento de la Tribu: inicia vacio y se dicta/edita en vivo desde /normas.
    'normas': '',
    # ORDEN BLINDADA: los circulos de puntos de flyers son visibles por defecto;
    # Superusuario puede ocultarlos persistentemente desde Herramientas.
    'puntos_flyers_visible': '1',
    # ORDEN BLINDADA: vacio conserva static/logo.png como logo central original del navbar.
    'navbar_logo_url': '',
    # ORDEN BLINDADA: id de la publicacion (evento social) cuyo icono flota arriba
    # del boton volver atras para todos. Lo controla el trigger de cada tarjeta en
    # Eventos Especiales; vacio = ninguno. Activar uno apaga los demas.
    'icono_evento_id': '1',
    # Icono flotante de Santa Tracker en el home: visible por defecto en
    # navidad; el trigger de Herramientas de administracion lo oculta para
    # todos fuera de temporada.
    'santa_icono_visible': '1'
}

def inject_site_content():
    for key, value in DEFAULT_SITE_CONTENT.items():
        if not SiteContent.query.filter_by(key=key).first():
            db.session.add(SiteContent(key=key, value=value))
    db.session.commit()
    from helpers.req_cache import invalidate
    invalidate('site_content')


@bp.route('/api/about', methods=['GET'])
def get_about():
    rows = SiteContent.query.filter(SiteContent.key.in_(DEFAULT_SITE_CONTENT.keys())).all()
    data = {row.key: row.value for row in rows}
    return jsonify(data)


@bp.route('/api/about', methods=['POST'])
def update_about():
    if session.get('role') != 'Superusuario':
        return jsonify({'error': 'Sin permiso'}), 403
    payload = request.get_json()
    for key in DEFAULT_SITE_CONTENT.keys():
        if key in payload:
            row = SiteContent.query.filter_by(key=key).first()
            if row:
                row.value = payload[key]
            else:
                db.session.add(SiteContent(key=key, value=payload[key]))
    db.session.commit()
    from helpers.req_cache import invalidate
    invalidate('site_content')
    return jsonify({'ok': True})


@bp.route('/api/site-content/<key>', methods=['PUT'])
def update_site_content(key):
    if session.get('role') != 'Superusuario':
        return jsonify({'error': 'Sin permiso'}), 403
    value = request.get_data(as_text=True)
    row = SiteContent.query.filter_by(key=key).first()
    if row:
        row.value = value
    else:
        db.session.add(SiteContent(key=key, value=value))
    db.session.commit()
    from helpers.req_cache import invalidate
    invalidate('site_content')
    return jsonify({'ok': True})


@bp.route('/api/site-content/<key>', methods=['POST'])
def update_site_content_json(key):
    if session.get('role') != 'Superusuario':
        return jsonify({'error': 'Sin permiso'}), 403
    data = request.get_json(silent=True) or {}
    value = data.get('value', '')
    row = SiteContent.query.filter_by(key=key).first()
    if row:
        row.value = value
    else:
        db.session.add(SiteContent(key=key, value=value))
    db.session.commit()
    from helpers.req_cache import invalidate
    invalidate('site_content')
    return jsonify({'ok': True})


ALLOWED_UPLOAD_EXTENSIONS = ALLOWED_IMAGE_EXTENSIONS | {'mp4','m4v','mov','wmv','avi','mkv','webm','mpv','mpg','mpeg','3gp','3g2'}


@bp.route('/api/upload-image', methods=['POST'])
def api_upload_image():
    if session.get('role') != 'Superusuario':
        return jsonify({'error': 'Sin permiso'}), 403
    file = request.files.get('media') or request.files.get('image')
    if not file or file.filename == '':
        return jsonify({'error': 'No se envió archivo'}), 400
    if not allowed_file(file.filename, ALLOWED_UPLOAD_EXTENSIONS):
        return jsonify({'error': 'Formato no permitido'}), 400
    ext = file.filename.rsplit('.', 1)[1].lower() if '.' in file.filename else ''
    kind = 'video' if ext in {'mp4','m4v','mov','wmv','avi','mkv','webm','mpv','mpg','mpeg'} else 'image'
    filename = secure_filename(f"site_{os.urandom(4).hex()}_{file.filename}")
    upload_dir = os.path.join(os.path.abspath(os.path.dirname(os.path.dirname(__file__))), 'static', 'uploads')
    os.makedirs(upload_dir, exist_ok=True)
    file.save(os.path.join(upload_dir, filename))
    return jsonify({'ok': True, 'url': f'/static/uploads/{filename}', 'kind': kind})


def _site_dict():
    site = {row.key: row.value for row in SiteContent.query.all()}
    for key, val in DEFAULT_SITE_CONTENT.items():
        if key not in site:
            site[key] = val
    return site

@bp.context_processor
def inject_site_context():
    from helpers.req_cache import cached
    site = dict(cached('site_content', 60, _site_dict))
    # Enlace público del rastreo en vivo para el footer:
    # solo aparece si hay una sesión EN VIVO en este momento
    try:
        from models_tracking import LiveSession, LivePoint
        from datetime import datetime
        s = LiveSession.query.filter_by(active=True).first()
        en_linea = False
        if s:
            u = (LivePoint.query.filter_by(session_id=s.id)
                 .order_by(LivePoint.ts.desc()).first())
            en_linea = bool(u and u.ts
                            and (datetime.utcnow() - u.ts).total_seconds() <= 90)
        site['rk_activo'] = '/rastreo/' + s.view_token if en_linea else None
    except Exception:
        site['rk_activo'] = None
    # Icono flotante del evento social activo (trigger por tarjeta en Eventos
    # Especiales): usa el logo propio del evento y abre su pagina publica.
    try:
        site['icono_evento'] = None
        iid = (site.get('icono_evento_id') or '').strip()
        if iid.isdigit():
            from models import Publicacion
            pub = Publicacion.query.filter_by(id=int(iid), is_active=True).first()
            if pub:
                site['icono_evento'] = {'id': pub.id, 'nombre': pub.nombre or '', 'logo': pub.logo_filename or ''}
    except Exception:
        site['icono_evento'] = None
    return {'site': site}

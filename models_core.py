# ==============================================================
#   BLINDADO - NO MODIFICAR SIN PERMISO EXPLICITO DEL DUENO
#   Explicar antes de editar. Contenido sagrado protegido.
# ==============================================================
from db import db
from datetime import datetime

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    role = db.Column(db.String(20), default='Usuario') 
    weight = db.Column(db.Integer, default=1) 
    avatar = db.Column(db.String(255), default='default.png')
    name = db.Column(db.String(100), nullable=False)
    last_name_1 = db.Column(db.String(100), nullable=False)
    last_name_2 = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone_code = db.Column(db.String(10))
    phone = db.Column(db.String(20))
    dob = db.Column(db.Date)
    password_hash = db.Column(db.String(255), nullable=False)
    status = db.Column(db.String(20), default='Activo') 
    
    whatsapp = db.Column(db.String(20))
    facebook = db.Column(db.String(255))
    instagram = db.Column(db.String(255))
    address = db.Column(db.String(255))
    institution = db.Column(db.String(200))
    other_info = db.Column(db.Text)
    
    reset_token = db.Column(db.String(64))
    reset_expires = db.Column(db.String(30))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Event(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    poster = db.Column(db.String(255)) 
    flyer_bg = db.Column(db.String(255))
    nombre_lugar = db.Column(db.String(200), nullable=False)
    dificultad = db.Column(db.String(50))
    tipo_terreno = db.Column(db.String(100))
    actividad = db.Column(db.String(100))
    moneda = db.Column(db.String(5))
    precio = db.Column(db.Integer)
    precio_buseta = db.Column(db.Integer)
    kilometros = db.Column(db.Float)
    reserva = db.Column(db.Integer)
    tipo_caminata = db.Column(db.String(20))
    capacidad = db.Column(db.String(50))
    sinpe = db.Column(db.String(100))
    cuenta = db.Column(db.String(200))
    
    solo_chat = db.Column(db.Boolean, default=False)
    logistica_segura = db.Column(db.Boolean, default=False)
    is_sold_out = db.Column(db.Boolean, default=False)
    suspendida = db.Column(db.Boolean, default=False)
    zona_alto_riesgo = db.Column(db.Boolean, default=False)

    dias = db.Column(db.Integer, default=1)
    fecha_unica = db.Column(db.String(50))
    fecha_inicio = db.Column(db.String(50))
    fecha_regreso = db.Column(db.String(50))
    hora_salida = db.Column(db.String(50))
    lugar_salida = db.Column(db.String(200))
    puntos_recogida = db.Column(db.Text)
    itinerario = db.Column(db.Text)
    texto_referencia = db.Column(db.Text)
    incluye = db.Column(db.Text)
    provincia = db.Column(db.String(100)) 
    visitado = db.Column(db.String(10), default='Pendiente')
    gpx_filename = db.Column(db.String(255))
    gpx_password = db.Column(db.String(50))
    organicmaps_url = db.Column(db.String(500))
    enlace_extra = db.Column(db.String(1000))
    puntos = db.Column(db.Integer, default=0)
    # BLINDADO: cantidad de veces realizada; solo se muestra en Caminatas realizadas.
    cantidad_realizada = db.Column(db.Integer, default=1)
    # BLINDADO: visibilidad por campo (JSON) controlada por triggers del Superusuario.
    campos_visibles = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class EventDateChange(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey('event.id'), nullable=False)
    fecha_anterior = db.Column(db.String(50))
    fecha_nueva = db.Column(db.String(50))
    usuario = db.Column(db.String(200))
    cambiado_at = db.Column(db.DateTime, default=datetime.utcnow)

class Notification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    image = db.Column(db.String(255))
    start_date = db.Column(db.DateTime)
    end_date = db.Column(db.DateTime)
    type_notif = db.Column(db.String(50)) 
    message = db.Column(db.Text)

class SiteContent(db.Model):
    __tablename__ = 'site_content'
    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(50), unique=True, nullable=False)
    value = db.Column(db.Text, nullable=False)

class CaminataBlock(db.Model):
    __tablename__ = 'caminata_block'
    id = db.Column(db.Integer, primary_key=True)
    page = db.Column(db.String(50), nullable=False, default='caminatas_2027')
    order = db.Column(db.Float, nullable=False, default=0)
    content = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Hiker(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    cedula = db.Column(db.String(50), unique=True, nullable=False)
    nombre_completo = db.Column(db.String(200), nullable=False)
    telefono = db.Column(db.String(20))
    pasaporte = db.Column(db.String(50))
    tipo_sangre = db.Column(db.String(10))
    fecha_nacimiento = db.Column(db.Date) 
    alergias = db.Column(db.Text)
    enfermedades_cronicas = db.Column(db.Text)
    contacto_emergencia_nombre = db.Column(db.String(200))
    contacto_emergencia_telefono = db.Column(db.String(20))
    pin_secreto = db.Column(db.String(20), unique=True)
    card_email = db.Column(db.String(120))
    status = db.Column(db.String(20), default='Activo')
    consultas_puntos_count = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class EventRegistration(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey('event.id'), nullable=False)
    hiker_id = db.Column(db.Integer, db.ForeignKey('hiker.id'), nullable=False)
    estado_pago = db.Column(db.String(50), default='Pendiente')
    fecha_inscripcion = db.Column(db.DateTime, default=datetime.utcnow)


class Holiday(db.Model):
    __tablename__ = 'holidays'
    id = db.Column(db.String(80), primary_key=True)
    month = db.Column(db.Integer, nullable=False)
    day = db.Column(db.Integer, nullable=True)
    nth_weekday_n = db.Column(db.Integer, nullable=True)
    nth_weekday_weekday = db.Column(db.Integer, nullable=True)
    title = db.Column(db.String(255), nullable=False)
    subtitle = db.Column(db.String(255), nullable=True)
    icon = db.Column(db.String(100), nullable=True)
    confetti_colors = db.Column(db.Text, default='[]')
    song = db.Column(db.String(255), nullable=True)
    enabled = db.Column(db.Boolean, default=True)
    autoplay = db.Column(db.Boolean, default=False)
    is_custom = db.Column(db.Boolean, default=False)
    background = db.Column(db.String(100), nullable=True)
    border = db.Column(db.String(100), nullable=True)
    show_confetti = db.Column(db.Boolean, default=True)
    custom_message = db.Column(db.Text, nullable=True)
    show_player = db.Column(db.Boolean, default=True)
    end_month = db.Column(db.Integer, nullable=True)
    end_day = db.Column(db.Integer, nullable=True)
    superuser_only = db.Column(db.Boolean, default=False)
    link_url = db.Column(db.String(500), nullable=True)
    link_enabled = db.Column(db.Boolean, default=False)


class BackgroundMusic(db.Model):
    __tablename__ = 'background_music'
    id = db.Column(db.Integer, primary_key=True)
    enabled = db.Column(db.Boolean, default=False)
    songs = db.Column(db.Text, default='[]')
    random = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class PaymentMethod(db.Model):
    __tablename__ = 'payment_method'
    id = db.Column(db.Integer, primary_key=True)
    tipo = db.Column(db.String(20), nullable=False)  # 'sinpe' o 'cuenta'
    titular = db.Column(db.String(200), nullable=False)
    numero = db.Column(db.String(100), nullable=False)
    detalle = db.Column(db.String(200))
    is_active = db.Column(db.Boolean, default=True)
    orden = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def display(self):
        if self.tipo == 'sinpe':
            return f"{self.numero} - {self.titular}"
        if self.detalle:
            return f"{self.titular} ({self.detalle}) - {self.numero}"
        return f"{self.titular} - {self.numero}"


class HikerPoints(db.Model):
    __tablename__ = 'hiker_points'
    id = db.Column(db.Integer, primary_key=True)
    cedula = db.Column(db.String(50), nullable=False, index=True)
    hiker_id = db.Column(db.Integer, db.ForeignKey('hiker.id'), nullable=True)
    event_id = db.Column(db.Integer, db.ForeignKey('event.id'), nullable=True)
    puntos_evento_id = db.Column(db.Integer, db.ForeignKey('puntos_evento.id'), nullable=True)
    donacion_finalidad_id = db.Column(db.Integer, db.ForeignKey('donacion_finalidad.id'), nullable=True)
    points = db.Column(db.Integer, default=0)
    tipo = db.Column(db.String(20), default='participacion')
    detalle = db.Column(db.String(255))
    created_by = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    @property
    def display_tipo(self):
        if self.tipo == 'retiro':
            return 'Retiro'
        return 'Participación'

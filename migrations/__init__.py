# ==============================================================
#   BLINDADO - NO MODIFICAR SIN PERMISO EXPLICITO DEL DUENO
#   Explicar antes de editar. Contenido sagrado protegido.
# ==============================================================


from .raffle import _migrate_raffle_selection
from .user import _migrate_user_reset
from .publicacion import _migrate_publicacion
from .forms import _migrate_forms_ficha_medica, _migrate_forms_pasaporte_fecha_nacimiento, _migrate_forms_residencia, _migrate_forms_codigo_area, _migrate_forms_membrete, _migrate_forms_share_token
from .hiker import _migrate_hiker_pasaporte, _migrate_hiker_card_email, _migrate_hiker_status, _migrate_hiker_consultas_puntos
from .form_response import _migrate_form_response_reservation_number
from .cotizador import _migrate_cotizador
from .event import _migrate_event_date_changes, _migrate_event_enlace_extra, _migrate_event_texto_referencia, _migrate_event_visitado, _migrate_visitado_to_estados, _migrate_event_zona_alto_riesgo, _migrate_event_tipo_terreno, _migrate_event_kilometros, _migrate_event_tipo_caminata, _migrate_event_precio_buseta, _migrate_event_suspendida, _migrate_event_flyer_bg, _migrate_event_cantidad_realizada, _migrate_event_campos_visibles
from .payment_methods import _seed_payment_methods
from .notes import _migrate_notes
from .holidays import _migrate_holidays_autoplay
from .background_music import _migrate_background_music
from .points import _migrate_event_puntos, _migrate_hiker_points
from .bitacora import _migrate_bitacora
from .puntos_evento import _migrate_puntos_evento, _migrate_hiker_points_puntos_evento
from .donacion import _migrate_donacion_finalidad, _migrate_hiker_points_donacion
from .compra import _migrate_compra_puntos, _migrate_compra_rechazo
from .fidelidad import _migrate_fidelidad
from .reto import _migrate_reto, _migrate_reto_frecuencia


def run_migrations():
    """Ejecuta todas las migraciones manuales."""
    _migrate_raffle_selection()
    _migrate_user_reset()
    _migrate_publicacion()
    _migrate_forms_ficha_medica()
    _migrate_forms_pasaporte_fecha_nacimiento()
    _migrate_forms_residencia()
    _migrate_forms_codigo_area()
    _migrate_forms_membrete()
    _migrate_forms_share_token()
    _migrate_hiker_pasaporte()
    _migrate_hiker_card_email()
    _migrate_hiker_status()
    _migrate_hiker_consultas_puntos()
    _migrate_form_response_reservation_number()
    _migrate_cotizador()
    _migrate_event_date_changes()
    _migrate_event_enlace_extra()
    _migrate_event_texto_referencia()
    _migrate_event_visitado()
    _migrate_visitado_to_estados()
    _migrate_event_zona_alto_riesgo()
    _migrate_event_tipo_terreno()
    _migrate_event_kilometros()
    _migrate_event_tipo_caminata()
    _migrate_event_precio_buseta()
    _migrate_event_suspendida()
    _migrate_event_flyer_bg()
    _migrate_event_cantidad_realizada()
    _migrate_event_campos_visibles()
    _seed_payment_methods()
    _migrate_notes()
    _migrate_holidays_autoplay()
    _migrate_background_music()
    _migrate_event_puntos()
    _migrate_hiker_points()
    _migrate_bitacora()
    _migrate_puntos_evento()
    _migrate_hiker_points_puntos_evento()
    _migrate_donacion_finalidad()
    _migrate_hiker_points_donacion()
    _migrate_compra_puntos()
    _migrate_compra_rechazo()
    _migrate_fidelidad()
    _migrate_reto()
    _migrate_reto_frecuencia()


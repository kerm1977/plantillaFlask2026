# ==============================================================
#   BLINDADO - NO MODIFICAR SIN PERMISO EXPLICITO DEL DUENO
#   Importación del histórico de Caminatas Realizadas.
# ==============================================================
import json
import re
from html import escape
from flask import request, jsonify, session
from models import Event
from db import db
from routes import bp


def _norm(valor):
    return ' '.join((valor or '').strip().lower().split())


def _dificultad_desde_actividad(actividad):
    actividad = _norm(actividad)
    if 'basica' in actividad or 'básica' in actividad:
        return 'Básico'
    if 'intermedia' in actividad:
        return 'Intermedio'
    if 'dificil' in actividad or 'difícil' in actividad:
        return 'Dificil'
    return 'Paseo'


def _cantidad_desde_historico(valor):
    # Acepta números directos o textos históricos como "2 grupos".
    if valor in (None, ''):
        return 1
    coincidencia = re.search(r'\d+', str(valor))
    if not coincidencia:
        return 1
    return min(max(int(coincidencia.group(0)), 1), 999)


def _numero(valor):
    try:
        return float(str(valor).replace(',', '.').strip())
    except (TypeError, ValueError):
        return None


def _detalle_historico(row):
    partes = []
    campos = [
        ('actividad', 'Tipo histórico'),
        ('estado', 'Estado histórico'),
        ('grupos', 'Grupos'),
        ('pais', 'País'),
        ('fecha', 'Fecha histórica'),
        ('distancia', 'Distancia histórica'),
        ('notas', 'Notas'),
    ]
    for clave, etiqueta in campos:
        valor = str(row.get(clave) or '').strip()
        if valor:
            partes.append(f'{escape(etiqueta)}: {escape(valor)}')
    return '<br>'.join(partes) or None


@bp.route('/api/import_caminatas_realizadas', methods=['POST'])
def import_caminatas_realizadas():
    if 'user_id' not in session or session.get('role') != 'Superusuario':
        return jsonify({'error': 'No autorizado'}), 403

    archivo = request.files.get('archivo') or request.files.get('file')
    if not archivo:
        return jsonify({'error': 'Falta el archivo JSON'}), 400
    try:
        datos = json.load(archivo.stream)
    except Exception:
        return jsonify({'error': 'El archivo no es un JSON válido'}), 400
    if not isinstance(datos, list):
        return jsonify({'error': 'El JSON debe ser una lista de caminatas'}), 400

    # Antiduplicado por nombre+provincia: cubre tanto el histórico importado
    # como caminatas internacionales ya marcadas manualmente como visitadas.
    existentes = {
        (_norm(ev.nombre_lugar), _norm(ev.provincia))
        for ev in Event.query.all()
        if _norm(ev.actividad) == 'caminatas realizadas' or _norm(ev.visitado) in ('visitados', 'visitado', 'sí', 'si')
    }
    creadas = 0
    duplicadas = 0
    omitidas = 0

    try:
        for row in datos:
            if not isinstance(row, dict):
                omitidas += 1
                continue
            nombre = (row.get('nombre') or '').strip()
            provincia = (row.get('provincia') or '').strip()
            if not nombre or not provincia:
                omitidas += 1
                continue
            key = (_norm(nombre), _norm(provincia))
            if key in existentes:
                duplicadas += 1
                continue

            evento = Event(
                poster=None,
                nombre_lugar=nombre.upper(),
                provincia=provincia,
                dificultad=_dificultad_desde_actividad(row.get('actividad')),
                actividad='Caminatas realizadas',
                moneda='¢',
                precio=0,
                reserva=0,
                kilometros=_numero(row.get('distancia')),
                dias=1,
                visitado='Visitados',
                texto_referencia=_detalle_historico(row),
                puntos=0,
                cantidad_realizada=_cantidad_desde_historico(row.get('cantidad') or row.get('grupos')),
            )
            db.session.add(evento)
            existentes.add(key)
            creadas += 1
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({'error': 'No se pudo importar el histórico'}), 500

    return jsonify({'success': True, 'creadas': creadas, 'duplicadas': duplicadas, 'omitidas': omitidas})


@bp.route('/api/update_realizada_inline/<int:event_id>', methods=['POST'])
def update_realizada_inline(event_id):
    if 'user_id' not in session or session.get('role') != 'Superusuario':
        return jsonify({'error': 'No autorizado'}), 403
    evento = Event.query.get_or_404(event_id)
    datos = request.get_json(silent=True) or {}
    campo = datos.get('campo')
    valor = (datos.get('valor') or '').strip()
    permitidos = {
        'nombre_lugar': 200,
        'provincia': 100,
        'dificultad': 50,
        'tipo_terreno': 100,
    }
    if campo == 'cantidad_realizada':
        try:
            cantidad = int(valor)
        except (TypeError, ValueError):
            return jsonify({'error': 'Cantidad inválida'}), 400
        if not 1 <= cantidad <= 999:
            return jsonify({'error': 'Cantidad fuera de rango'}), 400
        evento.cantidad_realizada = cantidad
    else:
        if campo not in permitidos or not valor:
            return jsonify({'error': 'Campo o valor inválido'}), 400
        if campo == 'nombre_lugar':
            valor = valor.upper()  # Regla permanente: realizadas siempre en mayúsculas.
        setattr(evento, campo, valor[:permitidos[campo]])
    # Las internacionales conservan su actividad para no perder su clasificación.
    if _norm(evento.actividad) != 'internacional':
        evento.actividad = 'Caminatas realizadas'
    db.session.commit()
    return jsonify({'success': True})

// ==============================================================
//   BLINDADO - NO MODIFICAR SIN PERMISO EXPLICITO DEL DUENO
//   Explicar antes de editar. Contenido sagrado protegido.
// ==============================================================
document.addEventListener('DOMContentLoaded', () => {
    // BLINDADO: importación JSON solo envía el archivo al endpoint SQLite;
    // nunca persiste histórico en localStorage/IndexedDB del navegador.
    document.querySelectorAll('[data-import-realizadas]').forEach(importInput => {
        importInput.addEventListener('change', async () => {
            const archivo = importInput.files && importInput.files[0];
            if (!archivo) return;
            const datos = new FormData();
            datos.append('archivo', archivo);
            try {
                const respuesta = await fetch('/api/import_caminatas_realizadas', { method: 'POST', body: datos });
                const resultado = await respuesta.json();
                if (respuesta.ok && resultado.success) {
                    const mensaje = `Importación completa: ${resultado.creadas} nuevas, ${resultado.duplicadas} duplicadas, ${resultado.omitidas} omitidas.`;
                    if (typeof mostrarAlerta === 'function') mostrarAlerta(mensaje, 'success');
                    else alert(mensaje);
                    window.location.reload();
                } else {
                    const mensaje = resultado.error || 'No se pudo importar el JSON.';
                    if (typeof mostrarAlerta === 'function') mostrarAlerta(mensaje, 'danger');
                    else alert(mensaje);
                }
            } catch (error) {
                if (typeof mostrarAlerta === 'function') mostrarAlerta('Error de conexión al importar el JSON.', 'danger');
                else alert('Error de conexión al importar el JSON.');
            } finally {
                importInput.value = '';
            }
        });
    });

    const form = document.getElementById('createEventForm');
    if (form) {
        form.addEventListener('submit', async (e) => {
            e.preventDefault();

            // Validación explícita: el navegador no puede mostrar errores
            // de campos required dentro de accordions colapsados.
            if (!validarEventoForm()) return;

            const submitBtn = document.getElementById('submitEventBtn');
            const originalBtnText = submitBtn.innerHTML;
            submitBtn.disabled = true;
            submitBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>Guardando...';

            const formData = new FormData(form);
            // Asegurar que el póster se envíe si el usuario lo seleccionó
            const posterInput = document.getElementById('eventImageUpload');
            if (posterInput && posterInput.files && posterInput.files[0]) {
                formData.set('poster', posterInput.files[0]);
            }

            // Estados de seguridad
            const isSecureDia = document.getElementById('diaSeguroToggle').checked;
            formData.set('solo_chat', isSecureDia);

            const isSecureLog = document.getElementById('logisticaSeguraToggle').checked;
            formData.set('logistica_segura', isSecureLog);
            if (isSecureLog) {
                const lugar = formData.get('lugarSalida');
                formData.set('lugarSalida', 'SEGURO_' + lugar);
            }

            const isAltoRiesgo = document.getElementById('altoRiesgoToggle').checked;
            formData.set('zona_alto_riesgo', isAltoRiesgo);

            // Checkboxes de "Incluye"
            const incluyeArr = [];
            document.querySelectorAll('#incluyeWrapper input[name="incluye_check"]:checked').forEach(cb => {
                if (cb.value === "Otros") {
                    const desc = document.getElementById('otrosDescripcion').value;
                    if (desc) incluyeArr.push(desc);
                } else {
                    incluyeArr.push(cb.value);
                }
            });
            formData.set('incluye', incluyeArr.join(', '));

            // Información Especial (WYSIWYG) -> campo itinerario
            formData.set('itinerario', Wysiwyg.getContent('itinerarioEditor'));

            // Lógica inteligente de fechas: se serializa siempre que la fecha
            // esté completa; si el estado era Pendiente, el evento pasa a
            // Programados (mismo comportamiento que el selector rápido).
            const pad = (n) => { let v = parseInt(n, 10); return (isNaN(v) ? '01' : (v < 10 ? '0' + v : v)); };
            const visitadoSel = document.getElementById('visitado');
            let fechaCompleta = false;

            if (document.getElementById('actividad').value === 'Internacional') {
                const f = document.getElementById('fechaIda').value;
                if (f) {
                    formData.set('fechaUnica', f);
                    fechaCompleta = true;
                }
            } else {
                const dias = parseInt(document.getElementById('dias').value) || 1;
                if (dias === 1) {
                    const y = document.getElementById('yearUnica').value;
                    const m = document.getElementById('monthUnica').value;
                    const dRaw = document.getElementById('dayUnica').value;
                    if (y && m && (dRaw || isSecureDia)) {
                        formData.set('fechaUnica', `${y}-${m}-${isSecureDia ? '01' : pad(dRaw)}`);
                        fechaCompleta = true;
                    }
                } else {
                    const yI = document.getElementById('yearInicio').value;
                    const mI = document.getElementById('monthInicio').value;
                    const dRawI = document.getElementById('dayInicio').value;
                    const yR = document.getElementById('yearRegreso').value;
                    const mR = document.getElementById('monthRegreso').value;
                    const dRawR = document.getElementById('dayRegreso').value;
                    if (yI && mI && (dRawI || isSecureDia) && yR && mR && (dRawR || isSecureDia)) {
                        formData.set('fechaInicio', `${yI}-${mI}-${isSecureDia ? '01' : pad(dRawI)}`);
                        formData.set('fechaRegreso', `${yR}-${mR}-${isSecureDia ? '01' : pad(dRawR)}`);
                        fechaCompleta = true;
                    }
                }
            }

            if (fechaCompleta && ['Pendiente', 'No', ''].includes(visitadoSel.value)) {
                visitadoSel.value = 'Programados';
                formData.set('visitado', 'Programados');
            }

            const endpoint = eventoEditando ? `/api/update_event/${eventoEditando}` : '/api/create_event';

            try {
                const response = await fetch(endpoint, { method: 'POST', body: formData });
                const result = await response.json();
                if (response.ok && result.success) {
                    mostrarAlerta(eventoEditando ? 'Caminata actualizada correctamente.' : 'Caminata creada correctamente.', 'success');
                    if (document.getElementById('visitado').value === 'Cotización' && !eventoEditando) {
                        window.open(COTIZACIONES_BUSETA_URL, '_blank');
                        setTimeout(() => { window.location.reload(); }, 800);
                    } else {
                        setTimeout(() => { window.location.reload(); }, 1200);
                    }
                } else {
                    alert('Error al guardar: ' + (result.error || 'Desconocido'));
                    submitBtn.disabled = false;
                    submitBtn.innerHTML = originalBtnText;
                }
            } catch (err) {
                console.error(err);
                alert('Error de conexión al guardar.');
                submitBtn.disabled = false;
                submitBtn.innerHTML = originalBtnText;
            }
        });

        // Limpiar marca roja al corregir el campo
        form.addEventListener('input', ev => ev.target.classList.remove('is-invalid'));
        form.addEventListener('change', ev => ev.target.classList.remove('is-invalid'));
    }

    const upload = document.getElementById('eventImageUpload');
    if (upload) {
        upload.addEventListener('change', function(e) {
            if (e.target.files && e.target.files[0]) {
                const reader = new FileReader();
                reader.onload = function(evt) {
                    document.getElementById('eventImagePreview').src = evt.target.result;
                }
                reader.readAsDataURL(e.target.files[0]);
            }
        });
    }

    if (document.getElementById('itinerarioEditor')) {
        Wysiwyg.setupUploadListeners('itinerarioEditor', CAMINATA_UPLOAD_URL);
    }

    const elModal = document.getElementById('eventoModal');
    if (elModal) modalEvento = new bootstrap.Modal(elModal);

    const modal1 = document.getElementById('confirmDeleteEventModal1');
    if (modal1) modalEliminarEvento1 = new bootstrap.Modal(modal1);
    const modal2 = document.getElementById('confirmDeleteEventModal2');
    if (modal2) modalEliminarEvento2 = new bootstrap.Modal(modal2);
    const modal3 = document.getElementById('confirmDeleteEventModal3');
    if (modal3) modalEliminarEvento3 = new bootstrap.Modal(modal3);

    // Abrir automáticamente el formulario de creación si se llega con ?crear=1
    // (usado por el enlace "Crear Caminata" del menú de Herramientas de Admin)
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.get('crear') === '1') {
        abrirCrear();
        urlParams.delete('crear');
        const newUrl = window.location.pathname + (urlParams.toString() ? '?' + urlParams.toString() : '');
        window.history.replaceState({}, '', newUrl);
    }

    // BLINDADO: contador vivo de domingos desde la primera caminata de la Tribu.
    // Se calcula en el navegador para que tambien sea correcto si una pagina quedo en cache.
    function actualizarDomingosTribu() {
        const destino = document.getElementById('domingosTribu');
        if (!destino) return;
        const inicio = new Date(2023, 9, 15);
        const hoy = new Date();
        const inicioDia = new Date(inicio.getFullYear(), inicio.getMonth(), inicio.getDate());
        const hoyDia = new Date(hoy.getFullYear(), hoy.getMonth(), hoy.getDate());
        const dias = Math.floor((hoyDia - inicioDia) / 86400000);
        destino.textContent = dias >= 0 ? String(Math.floor(dias / 7) + 1) : '0';
    }
    actualizarDomingosTribu();
    setInterval(actualizarDomingosTribu, 3600000);
});

// BLINDADO: validación visible del formulario de evento.
// Devuelve true si todo está completo; si falta algo, muestra qué,
// abre el accordion que lo contiene y enfoca el campo en rojo.


async function guardarRealizadaInline(el) {
    const datos = { campo: el.dataset.campo, valor: el.tagName === 'SELECT' ? el.value : el.textContent.trim() };
    const respuesta = await fetch(`/api/update_realizada_inline/${el.dataset.eventoId}`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(datos)
    });
    if (!respuesta.ok) {
        const resultado = await respuesta.json().catch(() => ({}));
        if (typeof mostrarAlerta === 'function') mostrarAlerta(resultado.error || 'No se pudo guardar.', 'danger');
        return;
    }
    el.classList.add('border-success');
    setTimeout(() => el.classList.remove('border-success'), 800);
}

document.addEventListener('change', e => {
    if (e.target.matches('select[data-inline-realizada]')) guardarRealizadaInline(e.target);
});
document.addEventListener('focusout', e => {
    if (e.target.matches('[contenteditable][data-inline-realizada]')) guardarRealizadaInline(e.target);
});

// Centrar visualmente la provincia expandida de Caminatas realizadas.
document.addEventListener('shown.bs.collapse', function realizadoProvinciaCentrada(e) {
    if (e.target && e.target.id && e.target.id.startsWith('realizadaProv')) {
        e.target.closest('.card').scrollIntoView({ behavior: 'smooth', block: 'center', inline: 'center' });
    }
});


// Abrir una provincia de Caminatas realizadas desde la leyenda del grafico.
// No usa data-bs-toggle porque la leyenda debe desplegar, no cerrar accidentalmente.
document.addEventListener('click', function realizadaLeyendaAbre(e) {
    const origen = e.target.closest('[data-realizada-leyenda]');
    if (!origen) return;
    const panel = document.querySelector(origen.dataset.realizadaLeyenda);
    if (panel && window.bootstrap && window.bootstrap.Collapse) {
        window.bootstrap.Collapse.getOrCreateInstance(panel, { toggle: false }).show();
    }
});
document.addEventListener('keydown', function realizadaLeyendaTeclado(e) {
    if ((e.key !== 'Enter' && e.key !== ' ') || !e.target.matches('[data-realizada-leyenda]')) return;
    e.preventDefault();
    e.target.click();
});

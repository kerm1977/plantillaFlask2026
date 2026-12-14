// ==============================================================
//   BLINDADO - NO MODIFICAR SIN PERMISO EXPLICITO DEL DUENO
//   Explicar antes de editar. Contenido sagrado protegido.
// ==============================================================
// BLINDADO: gestion de patrocinadores del evento dentro del modal de
// publicaciones. Cada patrocinador: imagen, nombre y enlace opcional;
// se guardan como JSON en la base de datos (publicacion.patrocinadores).

let _patros = [];

function _patroEsc(s) {
    return String(s || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#39;');
}

function cargarPatrocinadores(jsonStr) {
    try { _patros = JSON.parse(jsonStr || '[]'); } catch (e) { _patros = []; }
    renderPatrocinadores();
}

function renderPatrocinadores() {
    const lista = document.getElementById('patroLista');
    if (!lista) return;
    const sinEvento = !_editingPubId;
    const aviso = document.getElementById('patroAviso');
    const row = document.getElementById('patroNuevoRow');
    if (aviso) aviso.classList.toggle('d-none', !sinEvento);
    if (row) row.style.display = sinEvento ? 'none' : '';
    if (!_patros.length) {
        lista.innerHTML = sinEvento ? '' : '<div class="small text-muted">Sin patrocinadores todavía.</div>';
        return;
    }
    lista.innerHTML = _patros.map((x, i) => `
      <div class="d-flex align-items-center gap-2 p-2 rounded-3 flex-wrap" style="background:#f8f9fa;border:1px solid #e9ecef;">
        <img src="/static/uploads/publicaciones/${_patroEsc(x.imagen)}" alt="" style="width:52px;height:52px;object-fit:contain;border-radius:10px;background:#fff;border:1px solid #eee;flex-shrink:0;">
        <input type="text" class="form-control form-control-sm" style="max-width:170px;" value="${_patroEsc(x.nombre)}"
               placeholder="Nombre" onchange="editarPatrocinador(${i}, this.value, null)">
        <input type="url" class="form-control form-control-sm" style="max-width:200px;" value="${_patroEsc(x.enlace)}"
               placeholder="Enlace (opcional)" onchange="editarPatrocinador(${i}, null, this.value)">
        <label class="btn btn-sm btn-outline-secondary rounded-pill mb-0" title="Cambiar imagen" style="cursor:pointer;">
          <i class="bi bi-image"></i>
          <input type="file" accept="image/*" class="d-none" onchange="cambiarImagenPatrocinador(${i}, this)">
        </label>
        <button type="button" class="btn btn-sm btn-outline-danger rounded-pill" title="Quitar" onclick="quitarPatrocinador(${i})">
          <i class="bi bi-trash3"></i>
        </button>
      </div>`).join('');
}

async function agregarPatrocinador() {
    if (!_editingPubId) return;
    const img = document.getElementById('patroImg').files[0];
    if (!img) { alert('Seleccione la imagen del patrocinador.'); return; }
    const fd = new FormData();
    fd.append('imagen', img);
    fd.append('nombre', document.getElementById('patroNombre').value);
    fd.append('enlace', document.getElementById('patroEnlace').value);
    const res = await fetch(`/api/publicaciones/${_editingPubId}/patrocinadores`, { method: 'POST', body: fd });
    const d = await res.json();
    if (d.ok) {
        document.getElementById('patroImg').value = '';
        document.getElementById('patroNombre').value = '';
        document.getElementById('patroEnlace').value = '';
        cargarPatrocinadores(d.patrocinadores);
    } else {
        alert(d.error || 'No se pudo agregar.');
    }
}

async function editarPatrocinador(i, nombre, enlace) {
    const x = _patros[i];
    if (!x) return;
    const fd = new FormData();
    fd.append('nombre', nombre !== null ? nombre : x.nombre);
    fd.append('enlace', enlace !== null ? enlace : x.enlace);
    const res = await fetch(`/api/publicaciones/${_editingPubId}/patrocinadores/${x.id}`, { method: 'POST', body: fd });
    const d = await res.json();
    if (d.ok) cargarPatrocinadores(d.patrocinadores);
}

async function cambiarImagenPatrocinador(i, input) {
    const x = _patros[i];
    if (!x || !input.files[0]) return;
    const fd = new FormData();
    fd.append('imagen', input.files[0]);
    fd.append('nombre', x.nombre);
    fd.append('enlace', x.enlace);
    const res = await fetch(`/api/publicaciones/${_editingPubId}/patrocinadores/${x.id}`, { method: 'POST', body: fd });
    const d = await res.json();
    if (d.ok) cargarPatrocinadores(d.patrocinadores);
}

function quitarPatrocinador(i) {
    const x = _patros[i];
    if (!x) return;
    if (!confirm(`¿Quitar al patrocinador "${x.nombre || 'sin nombre'}"?`)) return;
    fetch(`/api/publicaciones/${_editingPubId}/patrocinadores/${x.id}`, { method: 'DELETE' })
        .then(r => r.json())
        .then(d => { if (d.ok) cargarPatrocinadores(d.patrocinadores); });
}

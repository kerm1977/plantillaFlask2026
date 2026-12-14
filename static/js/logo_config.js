// ==============================================================
//   BLINDADO - NO MODIFICAR SIN PERMISO EXPLICITO DEL DUENO
//   Explicar antes de editar. Contenido sagrado protegido.
// ==============================================================
// ORDEN BLINDADA: la estructura vieja de "compartir eventos especiales"
// (logo flotante configurable con enlace/tamano/posicion) fue eliminada por
// orden del dueno. Este archivo conserva SOLO el logo central del navbar
// y la limpieza de cache. El icono flotante de Suenos de Vida ahora es fijo
// arriba del boton volver y se controla con el trigger de Eventos Especiales.

async function subirLogoNavbar() {
    const input = document.getElementById('navbarLogoFile');
    const msg = document.getElementById('navbarLogoMsg');
    const archivo = input && input.files && input.files[0];
    if (!archivo) {
        alert('Seleccioná primero una imagen para el logo central.');
        return;
    }
    try {
        if (msg) msg.textContent = 'Subiendo logo...';
        const datos = new FormData();
        datos.append('media', archivo);
        const subida = await fetch('/api/upload-image', { method: 'POST', body: datos });
        const resultado = await subida.json();
        if (!subida.ok || !resultado.ok || !resultado.url) throw new Error(resultado.error || 'No se pudo subir');

        const guardado = await fetch('/api/site-content/navbar_logo_url', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ value: resultado.url })
        });
        if (!guardado.ok) throw new Error('No se pudo guardar');

        const preview = document.getElementById('navbarLogoPreview');
        if (preview) preview.src = resultado.url;
        document.querySelectorAll('#navbar-top .brand-logo-halo img, .mobile-bottom-bar .brand-logo-halo img').forEach(function(img) { img.src = resultado.url; });
        input.value = '';
        if (msg) msg.textContent = 'Logo central actualizado correctamente.';
    } catch (error) {
        if (msg) msg.textContent = '';
        alert('No se pudo actualizar el logo central.');
    }
}

async function restaurarLogoNavbar() {
    const msg = document.getElementById('navbarLogoMsg');
    try {
        if (msg) msg.textContent = 'Restaurando logo original...';
        const guardado = await fetch('/api/site-content/navbar_logo_url', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ value: '' })
        });
        if (!guardado.ok) throw new Error('No se pudo guardar');
        const preview = document.getElementById('navbarLogoPreview');
        if (preview) preview.src = '/static/logo.png';
        document.querySelectorAll('#navbar-top .brand-logo-halo img, .mobile-bottom-bar .brand-logo-halo img').forEach(function(img) { img.src = '/static/logo.png'; });
        if (msg) msg.textContent = 'Logo original restaurado correctamente.';
    } catch (error) {
        if (msg) msg.textContent = '';
        alert('No se pudo restaurar el logo original.');
    }
}

async function limpiarCachéChrome() {
    abrirModalBorrarUnificado({
        titulo: 'Limpiar Caché',
        mensaje: '¿Limpiar la caché de Chrome? Esto recargará la aplicación PWA.',
        onConfirmar: async () => {
            try {
                if ('serviceWorker' in navigator && navigator.serviceWorker.controller) {
                    const registrations = await navigator.serviceWorker.getRegistrations();
                    for (const registration of registrations) {
                        await registration.unregister();
                    }
                }
                if ('caches' in window) {
                    const cacheNames = await caches.keys();
                    await Promise.all(cacheNames.map(cacheName => caches.delete(cacheName)));
                }
                alert('Caché limpiada correctamente. La aplicación se recargará.');
                window.location.reload();
            } catch (error) {
                console.error('Error al limpiar caché:', error);
                alert('Error al limpiar la caché: ' + error.message);
            }
        }
    });
}

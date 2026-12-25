// ==============================================================
//   BLINDADO - NO MODIFICAR SIN PERMISO EXPLICITO DEL DUENO
//   Explicar antes de editar. Contenido sagrado protegido.
// ==============================================================
// ✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️
// ✂️ INICIO DE CORTE: setup_global.js ✂️
// ✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️

// =========================================================
// SERVICE WORKER: ya NO se destruye en cada carga.
// Antes este bloque desregistraba el SW y borraba todos los cachés en
// TODA página — el SW nunca se estabilizaba y las versiones quedaban
// congeladas de forma impredecible. Ahora el ciclo es el correcto:
// el SW persiste, las páginas son network-first y pwa_service.js
// recarga la pestaña solo cuando hay versión nueva.
// =========================================================

// Usamos el puente que creamos en HTML para las variables PWA/Jinja
// Asegúrate de tener el bloque <script> window.APP_VARS... en tu base.html
const isGlobalSuperUser = window.APP_VARS ? window.APP_VARS.isGlobalSuperUser : false;
const cleanImage = window.APP_VARS ? window.APP_VARS.emptyImageBase64 : "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=";

// ✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️
// ✂️ FIN DE CORTE: setup_global.js ✂️
// ✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️✂️
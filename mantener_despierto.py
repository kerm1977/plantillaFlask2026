# ==============================================================
#   BLINDADO - NO MODIFICAR SIN PERMISO EXPLICITO DEL DUENO
#   Mantiene la laptop despierta en modo servidor: nunca se
#   suspende, ni siquiera al cerrar la tapa (Away Mode de Windows).
#   Se lanza desde ejecutar.bat y no requiere permisos de admin.
# ==============================================================
import ctypes
import time

ES_CONTINUOUS = 0x80000000
ES_SYSTEM_REQUIRED = 0x00000001
ES_AWAYMODE_REQUIRED = 0x00000040

# Away Mode: la tapa puede cerrarse y la pantalla apagarse,
# pero el sistema operativo jamas entra en suspension.
ctypes.windll.kernel32.SetThreadExecutionState(
    ES_CONTINUOUS | ES_SYSTEM_REQUIRED | ES_AWAYMODE_REQUIRED
)

while True:
    time.sleep(30)

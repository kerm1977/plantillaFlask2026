# ==============================================================
#   BLINDADO - NO MODIFICAR SIN PERMISO EXPLICITO DEL DUENO
#   Puente temporal de compatibilidad Cloudflare 18000 -> Flask 5050.
# ==============================================================
import asyncio

DESTINO_HOST = '127.0.0.1'
DESTINO_PUERTO = 5050
PUERTO_ESCUCHA = 18000


async def copiar(origen, destino):
    try:
        while True:
            datos = await origen.read(65536)
            if not datos:
                break
            destino.write(datos)
            await destino.drain()
    except (ConnectionError, asyncio.IncompleteReadError, BrokenPipeError):
        pass
    finally:
        try:
            destino.write_eof()
        except (ConnectionError, OSError, RuntimeError):
            pass


async def atender(cliente_reader, cliente_writer):
    try:
        servidor_reader, servidor_writer = await asyncio.open_connection(DESTINO_HOST, DESTINO_PUERTO)
    except OSError:
        cliente_writer.close()
        await cliente_writer.wait_closed()
        return

    await asyncio.gather(
        copiar(cliente_reader, servidor_writer),
        copiar(servidor_reader, cliente_writer),
    )
    for writer in (cliente_writer, servidor_writer):
        try:
            writer.close()
            await writer.wait_closed()
        except (ConnectionError, OSError, RuntimeError):
            pass


async def main():
    servidores = []
    for host in ('::1', '127.0.0.1'):
        try:
            servidores.append(await asyncio.start_server(atender, host, PUERTO_ESCUCHA))
        except OSError as exc:
            print(f'No se pudo escuchar en {host}:{PUERTO_ESCUCHA}: {exc}')
    if not servidores:
        raise SystemExit(1)
    print(f'Puente activo: localhost:{PUERTO_ESCUCHA} -> {DESTINO_HOST}:{DESTINO_PUERTO}')
    await asyncio.Event().wait()


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass

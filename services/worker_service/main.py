import redis
import json
import time

# Configuración
REDIS_HOST = 'redis_broker'
CHANNEL = 'nuevos_eventos'


def main():
    print("👷 WORKER SERVICE INICIADO: Esperando trabajos...", flush=True)

    # Intentar conectar a Redis (con reintentos por si Redis tarda en subir)
    r = None
    while True:
        try:
            r = redis.Redis(host=REDIS_HOST, port=6379, db=0)
            r.ping()
            print("✅ Conectado a Redis con éxito.", flush=True)
            break
        except redis.ConnectionError:
            print("⏳ Redis no está listo, reintentando en 5s...", flush=True)
            time.sleep(5)

    # Suscribirse al canal
    pubsub = r.pubsub()
    pubsub.subscribe(CHANNEL)

    print(f"🎧 Escuchando canal: {CHANNEL}", flush=True)

    # Bucle infinito de escucha
    for message in pubsub.listen():
        if message['type'] == 'message':
            try:
                data = json.loads(message['data'])
                procesar_evento(data)
            except Exception as e:
                print(f"❌ Error procesando mensaje: {e}", flush=True)


def procesar_evento(data):
    print("\n" + "="*40, flush=True)
    print("⚡ ¡NUEVO EVENTO DETECTADO! ⚡", flush=True)
    print(f"📝 Título: {data['titulo']}", flush=True)
    print(f"📍 Ubicación: {data['ubicacion']}", flush=True)

    # AQUÍ SIMULAMOS LA LÓGICA PESADA
    print("🔍 Buscando usuarios interesados en la DB (Simulado)...", flush=True)
    time.sleep(2)  # Simulamos que tarda 2 segundos procesando
    print("📧 Enviando emails a 150 usuarios cercanos...", flush=True)
    print("✅ Notificaciones enviadas.", flush=True)
    print("="*40 + "\n", flush=True)


if __name__ == "__main__":
    main()


# Error de estilo a proposito para demostrar el post failure del pipeline
x=1

from flask import Flask
import redis
import time
import os
from splitio import get_factory
from splitio.exceptions import TimeoutException

factory = get_factory('ft52pmg4uu2drci2pbfohe479msbguh085ug')
try:
    factory.block_until_ready(5) ## wait up to 5 seconds
except TimeoutException:
    ## Now the user can choose whether to abort the whole execution, or just keep going
    ## without a ready client, which if configured properly, should become ready at some point.
    pass
split = factory.client()

app = Flask(__name__)


def wait_for_redis():
    """Esperar a que Redis esté disponible"""
    max_retries = 10
    retry_delay = 1

    for i in range(max_retries):
        try:
            redis_client = redis.Redis(host="localhost", port=6379, db=0)
            redis_client.ping()
            print("✅ Redis conectado exitosamente")
            return redis_client
        except redis.ConnectionError:
            print(f"⏳ Esperando por Redis... ({i+1}/{max_retries})")
            time.sleep(retry_delay)

    raise Exception("❌ No se pudo conectar a Redis")


@app.route("/")
def contador_visitas():
    try:
        redis_client = wait_for_redis()
        visitas = redis_client.incr("visitas")
        user_id = "4"  # probar con 4, 8, 10 y otros

        ## The key here represents the ID of the user/account/etc you're trying to evaluate a treatment for
        treatment = split.get_treatment(visitas, 'background_change_color')
        if treatment == "on":
            # Evaluar feature flag (tipo string)
            color_fondo = "green" if visitas % 2 == 0 else "red"
        else:
            color_fondo = "white"

        return f"""
        <html>
            <body style="font-family: Arial; text-align: center; padding: 50px; background-color:{color_fondo};">
                <h1>📊 Contador de Visitas</h1>
                <p style="font-size: 24px;">¡Número de visitas: <strong>{visitas}</strong>! 🎉</p>
                <p>✅ Redis funcionando correctamente</p>
                <p>🎨 Color definido por Feature Flag: <strong>{color_fondo}</strong></p>
                <a href="/reiniciar">🔄 Reiniciar contador</a> | 
                <a href="/health">❤️ Health check</a>
            </body>
        </html>
        """
    except Exception as e:
        return f"❌ Error: {str(e)}"


@app.route("/reiniciar")
def reiniciar_contador():
    try:
        redis_client = wait_for_redis()
        redis_client.set("visitas", 0)
        return '✅ ¡Contador reiniciado! <a href="/">Volver</a>'
    except Exception as e:
        return f"❌ Error: {str(e)}"


@app.route("/health")
def health_check():
    try:
        redis_client = wait_for_redis()
        redis_client.ping()
        return "✅ Health check: Todo funciona correctamente (Flask + Redis + FeatureFlags)"
    except Exception as e:
        return f"❌ Health check failed: {str(e)}"


if __name__ == "__main__":
    print("🚀 Iniciando aplicación Flask + Redis + Feature Flags...")
    app.run(host="0.0.0.0", port=5000)


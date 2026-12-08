import serial
import joblib
import time
import numpy as np
import keyboard
import warnings
warnings.filterwarnings("ignore")
# 1. CONFIGURACIÓN
PUERTO_GUANTE = 'COM8'   # Puerto USB del ESP32
PUERTO_CARRITO = 'COM3'  # Puerto COM de SALIDA del Bluetooth HC-06
BAUD_RATE = 9600
TAMANO_BUFFER = 4        # Votos para estabilizar (bajado de 5 a 4 para mayor rapidez)
UMBRAL_PROBA = 0.60

COMANDOS_ARDUINO = {
    "adelante":  b'c',
    "atras":     b'd',
    "izquierda": b'e',
    "derecha":   b'f',
    "stop":      b'b'
}

# 2. CARGA DE MODELOS
print("Cargando cerebro de CarsBot...")
modelo = joblib.load('modelo_carsbot.pkl')
scaler = joblib.load('escalador_carsbot.pkl')

try:
    ser_guante = serial.Serial(PUERTO_GUANTE, BAUD_RATE, timeout=0.1)
    ser_carrito = serial.Serial(PUERTO_CARRITO, BAUD_RATE, timeout=0.1)
    time.sleep(2)
    print("\n--- ¡CARSBOT ONLINE! ---")
    print("Presiona 'ESPACIO' para freno de emergencia y salir.")
except Exception as e:
    print(f"ERROR DE PUERTOS: {e}")
    exit()

buffer_votos = []
ultimo_comando_enviado = None

# 3. BUCLE EN TIEMPO REAL
try:
    while True:
        if keyboard.is_pressed('space'):
            print("\n!!! FRENO DE EMERGENCIA !!!")
            ser_carrito.write(b'b')
            break

        # Descarta lecturas acumuladas para evitar retraso (lag)
        if ser_guante.in_waiting > 60:
            ser_guante.reset_input_buffer()

        linea = ser_guante.readline().decode('utf-8', errors='ignore').strip()
        valores = linea.split(',')

        if len(valores) == 6:
            try:
                datos_raw = np.array([[float(v) for v in valores]])
                datos_scaled = scaler.transform(datos_raw)

                prediccion = modelo.predict(datos_scaled)[0]
                probabilidad = np.max(modelo.predict_proba(datos_scaled))

                if probabilidad >= UMBRAL_PROBA:
                    buffer_votos.append(prediccion)

                    if len(buffer_votos) >= TAMANO_BUFFER:
                        gesto_estable = max(set(buffer_votos), key=buffer_votos.count)
                        buffer_votos.pop(0)

                        if gesto_estable != ultimo_comando_enviado:
                            ser_carrito.write(COMANDOS_ARDUINO[gesto_estable])
                            ultimo_comando_enviado = gesto_estable
                            print(f"CARSBOT -> {gesto_estable.upper()} ({probabilidad*100:.1f}%)")
            except ValueError:
                continue

except KeyboardInterrupt:
    print("\nDeteniendo...")

finally:
    if 'ser_carrito' in locals() and ser_carrito.is_open:
        ser_carrito.write(b'b')
        ser_carrito.close()
    if 'ser_guante' in locals() and ser_guante.is_open:
        ser_guante.close()
    print("Conexiones cerradas.")
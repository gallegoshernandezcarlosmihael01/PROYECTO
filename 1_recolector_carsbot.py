import serial
import pandas as pd
import time

PORT = 'COM5'  # Verifica en el Administrador de Dispositivos el COM de tu ESP32
BAUD = 9600
MUESTRAS_POR_CLASE = 250

try:
    esp32 = serial.Serial(PORT, BAUD, timeout=1)
    time.sleep(2)
except Exception as e:
    print(f"Error conectando al puerto {PORT}: {e}")
    exit()

def capturar_datos(etiqueta):
    datos = []
    print(f"\n--- PREPARANDO: {etiqueta.upper()} ---")
    input(f"Coloca tu mano/dedo en posición para '{etiqueta}' y presiona ENTER...")
    esp32.reset_input_buffer() # Limpia datos viejos antes de capturar
    print("Capturando...")
    
    contador = 0
    while contador < MUESTRAS_POR_CLASE:
        try:
            linea = esp32.readline().decode('utf-8', errors='ignore').strip()
            valores = linea.split(',')
            if len(valores) == 6:
                datos.append([float(v) for v in valores] + [etiqueta])
                contador += 1
                if contador % 50 == 0:
                    print(f"Progreso: {contador}/{MUESTRAS_POR_CLASE}")
        except ValueError:
            continue
    return datos

movimientos = ["adelante", "atras", "derecha", "izquierda", "stop"]
dataset_completo = []

for m in movimientos:
    dataset_completo.extend(capturar_datos(m))

columnas = ['AccX', 'AccY', 'AccZ', 'GyrX', 'GyrY', 'GyrZ', 'Clase']
df = pd.DataFrame(dataset_completo, columns=columnas)
df.to_csv('dataset_carsbot.csv', index=False)

print("\n¡DATASET GUARDADO COMO 'dataset_carsbot.csv'!")
esp32.close()
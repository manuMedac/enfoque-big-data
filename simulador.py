import csv
import random
import time
import logging
from datetime import datetime
from pathlib import Path
from typing import List

# Configuración de Logging profesional para monitorización
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

# --- Configuración y Constantes de Negocio ---
CSV_FILENAME = Path("datos_iot_poc.csv")
MACHINE_ID = "Ensambladora_01"
POLLING_INTERVAL_SEC = 2.0

# Umbrales críticos extraídos como constantes para fácil mantenimiento
THRESHOLDS = {
    "temp_max": 85.0,
    "vib_max": 8.5,
    "vel_min": 50,
    "consumo_max": 140,
    "mantenimiento_horas": 100.0
}

def init_storage(filepath: Path) -> None:
    """Inicializa la capa de almacenamiento (CSV) con sus cabeceras."""
    cabeceras = ["Timestamp", "Maquina", "Temperatura", "Vibracion", "Velocidad", "Consumo", "Horas_Uso", "Alerta"]
    # Se añade encoding='utf-8' por seguridad en distintos sistemas operativos
    with filepath.open(mode='w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(cabeceras)

def evaluate_telemetry(temp: float, vib: float, vel: int, consumo: int, horas: float) -> List[str]:
    """Motor de reglas para evaluar la telemetría y detectar anomalías."""
    alertas = []
    if temp > THRESHOLDS["temp_max"]:
        alertas.append("SOBRECALENTAMIENTO")
    if vib > THRESHOLDS["vib_max"]:
        alertas.append("VIBRACION_CRITICA")
    if vel < THRESHOLDS["vel_min"]:
        alertas.append("CUELLO_BOTELLA")
    if consumo > THRESHOLDS["consumo_max"]:
        alertas.append("CONSUMO_ANOMALO")
    if horas > THRESHOLDS["mantenimiento_horas"]:
        alertas.append("MANTENIMIENTO_PREVENTIVO")
    return alertas

def run_simulation() -> None:
    """Ejecuta el pipeline de ingesta y validación en tiempo real."""
    init_storage(CSV_FILENAME)
    logging.info(f"Iniciando pipeline de ingesta simulada para {MACHINE_ID}...")

    # Estado inicial forzado para disparar alertas preventivas pronto
    horas_uso = 98.0  

    # Se abre el archivo una sola vez (Patrón de diseño más eficiente para I/O)
    with CSV_FILENAME.open(mode='a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)

        try:
            while True:
                # 1. Generación de telemetría (Mocking de sensores)
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                temp = round(random.uniform(60.0, 90.0), 1)
                vib = round(random.uniform(2.0, 9.0), 1)
                vel = random.randint(40, 120)
                consumo = random.randint(100, 150)
                horas_uso += 0.5

                # 2. Evaluación del motor de reglas
                alertas_activas = evaluate_telemetry(temp, vib, vel, consumo, horas_uso)
                estado_str = " - ".join(alertas_activas) if alertas_activas else "OK"

                # 3. Monitorización (Salida estándar)
                log_msg = f"Temp:{temp}ºC | Vib:{vib} | Vel:{vel} | Consumo:{consumo}kW | Estado: {estado_str}"
                
                if alertas_activas:
                    logging.warning(f"ALERTA CRÍTICA: {log_msg}")
                else:
                    logging.info(f"NORMAL: {log_msg}")

                # 4. Persistencia en la capa de almacenamiento local
                writer.writerow([timestamp, MACHINE_ID, temp, vib, vel, consumo, horas_uso, estado_str])
                f.flush()  # Obliga al SO a escribir en disco al instante sin cerrar el archivo

                # 5. Control de frecuencia de muestreo
                time.sleep(POLLING_INTERVAL_SEC)

        except KeyboardInterrupt:
            logging.info("Señal de interrupción recibida. Pipeline detenido de forma segura.")

if __name__ == "__main__":
    run_simulation()
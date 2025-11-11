# -*- coding: utf-8 -*-
"""
Created on Thu Nov  6 19:06:11 2025

@author: maury
"""
import cv2 # Importa OpenCV (cv2) para mostrar la imagen de la gráfica.
import matplotlib.pyplot as plt # Importa Matplotlib para crear las gráficas.
import numpy as np # Importa NumPy para manejar los datos de la imagen.
import serial # Importa la librería PySerial para la comunicación serial.
import json # Importa el módulo JSON para decodificar los datos recibidos.

# --- Configuración Inicial ---

# 1. Configura el puerto serial.
# 'COM3': Reemplaza esto con el puerto de tu dispositivo (ej. 'COM4', '/dev/ttyACM0').
# 115200: Velocidad de baudios (debe coincidir con la configuración del microcontrolador).
# timeout=1: Tiempo máximo de espera (en segundos) para la lectura.
puerto = serial.Serial('COM3', 115200, timeout=1)

# 2. Habilita el modo interactivo de Matplotlib.
# Esto permite que los gráficos se actualicen sin bloquear la ejecución.
plt.ion()

# --- Bucle Principal de Lectura y Visualización en Tiempo Real ---
while True:
    try:
        # 3. Lectura de datos del puerto serial.
        # .readline(): Lee una línea de datos hasta encontrar un carácter de nueva línea.
        # .decode(): Convierte los bytes leídos a una cadena de texto.
        # .strip(): Elimina espacios en blanco y saltos de línea al inicio y final.
        datos = puerto.readline().decode().strip()
        
        # Si la línea está vacía (tiempo de espera agotado o línea sin datos), salta a la siguiente iteración.
        if not datos:
            continue
            
        # 4. Decodificación JSON.
        # json.loads(): Convierte la cadena JSON (datos) en un objeto/diccionario de Python.
        objeto = json.loads(datos)
        print(objeto) # Imprime el objeto decodificado para depuración.
        
        # 5. Extracción de datos para la gráfica.
        # Asume que el JSON tiene la estructura: {"labels": ["A", "B"], "values": [10, 20]}
        ejerx = objeto["labels"]
        ejery = objeto["values"]
        
        # --- 6. Creación y Configuración del Gráfico de Barras ---
        # Crea una nueva figura y ejes en cada iteración.
        fig, ax = plt.subplots()
        
        # Dibuja el gráfico de barras.
        grafico = ax.bar(ejerx, ejery, color = 'blue')
        
        # Añade etiquetas de valor (texto) sobre cada barra.
        for barra, valor_y in zip(grafico, ejery):
            ax.text(
                barra.get_x() + barra.get_width() / 2, # Posición X (centro de la barra)
                valor_y + 1, # Posición Y (justo encima de la barra)
                str(valor_y),
                ha='center', va='bottom', fontsize = 10, color = 'black'
            )

        # Establece etiquetas y título.
        ax.set(xlabel='eje x ', ylabel='eje y', title='Grafico de barras con OpenCV')
        
        # --- 7. Renderización y Muestra con OpenCV ---
        # Renderiza la figura para actualizar el buffer de la imagen.
        fig.canvas.draw()
        
        # Convierte el buffer de Matplotlib a un array de NumPy (imagen RGBA).
        img = np.array(fig.canvas.renderer.buffer_rgba())
        
        # Convierte la imagen de RGB a BGR (el formato estándar de OpenCV).
        img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)
        
        # Muestra la imagen de la gráfica en una ventana.
        cv2.imshow('Grafico con OpenCV', img)
        
        # Espera 1 milisegundo. Necesario para que OpenCV actualice la ventana.
        cv2.waitKey(1)
        
        # Cierra la figura de Matplotlib para liberar memoria.
        # Si esto no se hace, se acumularían cientos de figuras abiertas.
        plt.close(fig)
        
        # 8. Condición de Salida.
        # Comprueba si se presiona la tecla 'q' (cierre controlado).
        # waitKey(25) es similar a waitKey(1) pero con un ligero retraso.
        if cv2.waitKey(25) & 0xFF == ord('q'):
            puerto.close() # Cierra el puerto serial.
            break # Sale del bucle 'while True'.
            
    # --- Manejo de Errores ---
    except json.JSONDecodeError:
        # Atrapa errores si la cadena leída no es un JSON válido.
        print("Error al decodificar el JSON. Posiblemente datos incompletos o corruptos.")
        
    except Exception as e:
        # Atrapa cualquier otro error crítico (ej. el puerto serial se desconecta).
        print(f"Error: {e}")
        break # Sale del bucle.

# 9. Limpieza Final.
# Cierra todas las ventanas de OpenCV al terminar el bucle.
cv2.destroyAllWindows()
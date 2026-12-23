import cv2
import mediapipe as mp
import numpy as np
from pyfirmata2 import Arduino, OUTPUT  # Arduino COM

# Inicializar la conexión con Arduino
board = Arduino("COM7")  # Ajusta el puerto COM del Arduino

# Configurar pines para LEDs
led_pins = [board.get_pin(f'd:{pin}:o') for pin in range(2, 10)]  # Pines 8 al 12

# Inicializar MediaPipe Face Mesh
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(min_detection_confidence=0.5, min_tracking_confidence=0.5)

# Captura de video
cap = cv2.VideoCapture(0)

# Umbral de apertura de boca
mouth_open_threshold = 20  # Ajusta este valor según la distancia esperada

def is_mouth_open(landmarks, height):
    # Obtener las coordenadas de los puntos superior e inferior de la boca
    top_lip = landmarks[13]  # Punto 13 - labio superior
    bottom_lip = landmarks[14]  # Punto 14 - labio inferior
    
    # Convertir a coordenadas en píxeles
    top_y = int(top_lip.y * height)
    bottom_y = int(bottom_lip.y * height)
    
    # Calcular la distancia vertical entre los labios
    mouth_distance = abs(bottom_y - top_y)
    
    # Comprobar si la boca está abierta según el umbral
    return mouth_distance > mouth_open_threshold

while cap.isOpened():
    success, frame = cap.read()
    if not success:
        break

    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    height, width, _ = frame.shape

    # Procesar la imagen para obtener landmarks de la cara
    results = face_mesh.process(frame_rgb)
    if results.multi_face_landmarks:
        for face_landmarks in results.multi_face_landmarks:
            # Comprobar si la boca está abierta
            if is_mouth_open(face_landmarks.landmark, height):
                # Si la boca está abierta, encender todos los LEDs
                for led in led_pins:
                    led.write(1)  # Enciende el LED
                cv2.putText(frame, "Boca Abierta", (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            else:
                # Si la boca está cerrada, apagar todos los LEDs
                for led in led_pins:
                    led.write(0)  # Apaga el LED
                cv2.putText(frame, "Boca Cerrada", (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

            # Dibujar los puntos de referencia de la cara
            mp.solutions.drawing_utils.draw_landmarks(
                frame, face_landmarks, mp_face_mesh.FACEMESH_CONTOURS)

    # Mostrar la imagen en la ventana
    cv2.imshow("Frame", frame)
    if cv2.waitKey(1) & 0xFF == 27:  # Presionar 'ESC' para salir
        break

# Apagar los LEDs y cerrar la conexión
for led in led_pins:
    led.write(0)
board.exit()
cap.release()
cv2.destroyAllWindows()

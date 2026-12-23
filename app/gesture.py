import cv2
import mediapipe as mp
from pyfirmata2 import Arduino, PWM

# Inicializar la conexión con Arduino
board = Arduino("COM9")  # Cambia "COM7" según el puerto correcto

# Configurar el pin PWM para el LED
led_pin = board.get_pin('d:10:p')  # Configura el pin 10 como PWM

# Inicializar MediaPipe Hands
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.5, min_tracking_confidence=0.5)
mp_drawing = mp.solutions.drawing_utils

# Captura de video
cap = cv2.VideoCapture(0)

# Variable para guardar la intensidad actual
current_intensity = 0.0

def calculate_hand_openness(landmarks):
    """
    Calcula la apertura de la mano basada en las posiciones de los dedos.
    La apertura es un porcentaje (0.0 - cerrado, 1.0 - completamente abierto).
    """
    # Coordenadas de la punta y base del dedo medio
    middle_tip = landmarks[mp_hands.HandLandmark.MIDDLE_FINGER_TIP]
    middle_mcp = landmarks[mp_hands.HandLandmark.MIDDLE_FINGER_MCP]
    
    # Coordenadas de la punta y base del dedo índice
    index_tip = landmarks[mp_hands.HandLandmark.INDEX_FINGER_TIP]
    index_mcp = landmarks[mp_hands.HandLandmark.INDEX_FINGER_MCP]
    
    # Coordenadas de la punta y base del dedo meñique
    pinky_tip = landmarks[mp_hands.HandLandmark.PINKY_TIP]
    pinky_mcp = landmarks[mp_hands.HandLandmark.PINKY_MCP]
    
    # Promedio de las distancias relativas (dedos extendidos versus cerrados)
    openness = (abs(middle_tip.y - middle_mcp.y) +
                abs(index_tip.y - index_mcp.y) +
                abs(pinky_tip.y - pinky_mcp.y)) / 3.0

    # Escalar el valor al rango [0, 1]
    openness = max(0.0, min(1.0, openness * 5))  # Multiplicador ajustado para escalar correctamente
    return openness

def set_led_intensity(intensity):
    """
    Ajusta la intensidad del LED en el pin PWM.
    """
    led_pin.write(intensity)

while cap.isOpened():
    success, frame = cap.read()
    if not success:
        break

    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(frame_rgb)

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            # Dibujar los puntos clave de la mano
            mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            # Calcular la apertura de la mano (solo para la mano derecha)
            hand_openness = calculate_hand_openness(hand_landmarks.landmark)

            # Ajustar la intensidad del LED según la apertura de la mano
            current_intensity = hand_openness
            set_led_intensity(current_intensity)

    # Mostrar el nivel de intensidad en pantalla
    cv2.putText(frame, f"Intensidad LED: {int(current_intensity * 100)}%", (10, 50),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

    # Mostrar la imagen procesada
    cv2.imshow("Frame", frame)
    if cv2.waitKey(1) & 0xFF == 27:  # Presionar 'ESC' para salir
        break

# Apagar el LED al salir
set_led_intensity(0)
board.exit()
cap.release()
cv2.destroyAllWindows()

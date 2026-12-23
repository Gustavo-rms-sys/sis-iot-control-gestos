import cv2
import mediapipe as mp
import time
from pyfirmata2 import Arduino, OUTPUT

# Inicializar la conexión con Arduino
board = Arduino("COM7")  # Ajusta el puerto COM del Arduino

# Configurar pines para los LEDs
led_pins = [board.get_pin(f'd:{pin}:o') for pin in range(8, 13)]  # Pines 8 al 12

# Inicializar MediaPipe Hand Tracking
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.5, min_tracking_confidence=0.5)

# Captura de video
cap = cv2.VideoCapture(0)

def is_victory_gesture(landmarks):
    """Detecta si el gesto es de victoria (dedos índice y medio levantados)."""
    # Obtener la posición de los puntos clave necesarios
    thumb_tip = landmarks[mp_hands.HandLandmark.THUMB_TIP].y
    index_tip = landmarks[mp_hands.HandLandmark.INDEX_FINGER_TIP].y
    middle_tip = landmarks[mp_hands.HandLandmark.MIDDLE_FINGER_TIP].y
    ring_tip = landmarks[mp_hands.HandLandmark.RING_FINGER_TIP].y
    pinky_tip = landmarks[mp_hands.HandLandmark.PINKY_TIP].y
    
    # Verificar condiciones para el gesto de victoria:
    # Índice y medio levantados, pero anular, meñique y pulgar no
    return index_tip < landmarks[mp_hands.HandLandmark.INDEX_FINGER_MCP].y and \
           middle_tip < landmarks[mp_hands.HandLandmark.MIDDLE_FINGER_MCP].y and \
           ring_tip > landmarks[mp_hands.HandLandmark.RING_FINGER_MCP].y and \
           pinky_tip > landmarks[mp_hands.HandLandmark.PINKY_MCP].y and \
           thumb_tip < landmarks[mp_hands.HandLandmark.THUMB_IP].y

def led_sequence():
    """Enciende los LEDs en secuencia y luego los apaga."""
    for led in led_pins:
        led.write(1)  # Enciende el LED
        time.sleep(1)  # Espera un segundo
    for led in led_pins:
        led.write(0)  # Apaga el LED

while cap.isOpened():
    success, frame = cap.read()
    if not success:
        break

    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(frame_rgb)
    gesture_detected = False  # Variable para indicar si el gesto de victoria está activo

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            # Detectar si se hace el gesto de victoria
            if is_victory_gesture(hand_landmarks.landmark):
                gesture_detected = True
                led_sequence()  # Ejecuta la secuencia de LEDs cuando se detecta el gesto
                time.sleep(1)  # Espera un segundo antes de verificar el próximo gesto

            # Dibujar los puntos de referencia de la mano
            mp.solutions.drawing_utils.draw_landmarks(
                frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

    # Mostrar mensaje en pantalla si se detecta el gesto de victoria
    if gesture_detected:
        cv2.putText(frame, "Gesto de Victoria Detectado", (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    else:
        cv2.putText(frame, "No se detecta Gesto de Victoria", (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

    # Mostrar la imagen en la ventana
    cv2.imshow("Frame", frame)
    if cv2.waitKey(1) & 0xFF == 27:  # Presionar 'ESC' para salir
        break

# Apagar los LEDs y cerrar la conexión
for led in led_pins:
    led.write(0)  # Asegúrate de apagar los LEDs al finalizar
board.exit()
cap.release()
cv2.destroyAllWindows()

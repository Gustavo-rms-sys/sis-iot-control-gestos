import cv2
import mediapipe as mp
from pyfirmata2 import Arduino, OUTPUT

# Inicializar la conexión con Arduino
board = Arduino("COM7")  # Cambia "COM7" según el puerto correcto

# Configurar los pines para LEDs
led_pins = {2: board.get_pin('d:2:o'), 3: board.get_pin('d:3:o'),
            4: board.get_pin('d:4:o'), 5: board.get_pin('d:5:o'),
            6: board.get_pin('d:6:o'), 7: board.get_pin('d:7:o'),
            8: board.get_pin('d:8:o'), 9: board.get_pin('d:9:o')}

# Inicializar MediaPipe Holistic
mp_holistic = mp.solutions.holistic
holistic = mp_holistic.Holistic(min_detection_confidence=0.5, min_tracking_confidence=0.5)
mp_drawing = mp.solutions.drawing_utils

# Captura de video
cap = cv2.VideoCapture(0)
def detect_gesture(landmarks, is_left_hand):
    """
    Detecta gestos específicos para encender LEDs.

    Parámetros:
    - landmarks: Lista de puntos clave (landmarks) de la mano detectada por MediaPipe.
                 Contiene las coordenadas (x, y, z) de cada punto clave.
    - is_left_hand: Booleano que indica si la mano detectada es la mano izquierda.

    Retorna:
    - gestures: Un diccionario donde las claves son los números de los pines de los LEDs
                y los valores son booleanos que indican si el gesto correspondiente está activo.
    """

    gestures = {
        2: landmarks[mp_holistic.HandLandmark.INDEX_FINGER_TIP].y < landmarks[mp_holistic.HandLandmark.INDEX_FINGER_MCP].y and \
           # Detecta si el dedo índice está levantado (la punta está por encima de la articulación MCP)
           all(landmarks[finger].y > landmarks[finger_mcp].y for finger, finger_mcp in [
               # Verifica que los demás dedos (medio, anular y meñique) estén abajo
               (mp_holistic.HandLandmark.MIDDLE_FINGER_TIP, mp_holistic.HandLandmark.MIDDLE_FINGER_MCP),
               #(mp_holistic.HandLandmark.THUMB_TIP, mp_holistic.HandLandmark.THUMB_IP),
               (mp_holistic.HandLandmark.RING_FINGER_TIP, mp_holistic.HandLandmark.RING_FINGER_MCP),
               (mp_holistic.HandLandmark.PINKY_TIP, mp_holistic.HandLandmark.PINKY_MCP)]),
        
        3: all(landmarks[finger].y < landmarks[finger_mcp].y for finger, finger_mcp in [
               # Detecta si los dedos índice y medio están levantados
               (mp_holistic.HandLandmark.INDEX_FINGER_TIP, mp_holistic.HandLandmark.INDEX_FINGER_MCP),
               (mp_holistic.HandLandmark.MIDDLE_FINGER_TIP, mp_holistic.HandLandmark.MIDDLE_FINGER_MCP)]) and \
           all(landmarks[finger].y > landmarks[finger_mcp].y for finger, finger_mcp in [
               # Verifica que los dedos anular y meñique estén abajo
               (mp_holistic.HandLandmark.RING_FINGER_TIP, mp_holistic.HandLandmark.RING_FINGER_MCP),
               (mp_holistic.HandLandmark.PINKY_TIP, mp_holistic.HandLandmark.PINKY_MCP)]),
        
        4: all(landmarks[finger].y < landmarks[finger_mcp].y for finger, finger_mcp in [
               # Detecta si los dedos índice, medio y anular están levantados
               (mp_holistic.HandLandmark.INDEX_FINGER_TIP, mp_holistic.HandLandmark.INDEX_FINGER_MCP),
               (mp_holistic.HandLandmark.MIDDLE_FINGER_TIP, mp_holistic.HandLandmark.MIDDLE_FINGER_MCP),
               (mp_holistic.HandLandmark.RING_FINGER_TIP, mp_holistic.HandLandmark.RING_FINGER_MCP)]) and \
           all(landmarks[finger].y > landmarks[finger_mcp].y for finger, finger_mcp in [
               # Verifica que el dedo meñique estén abajo
               (mp_holistic.HandLandmark.PINKY_TIP, mp_holistic.HandLandmark.PINKY_MCP)]),
        
        5: all(landmarks[finger].y < landmarks[finger_mcp].y for finger, finger_mcp in [
               # Detecta si todos los dedos están levantados (puño abierto)
               (mp_holistic.HandLandmark.THUMB_TIP, mp_holistic.HandLandmark.THUMB_IP),
               (mp_holistic.HandLandmark.INDEX_FINGER_TIP, mp_holistic.HandLandmark.INDEX_FINGER_MCP),
               (mp_holistic.HandLandmark.MIDDLE_FINGER_TIP, mp_holistic.HandLandmark.MIDDLE_FINGER_MCP),
               (mp_holistic.HandLandmark.RING_FINGER_TIP, mp_holistic.HandLandmark.RING_FINGER_MCP),
               (mp_holistic.HandLandmark.PINKY_TIP, mp_holistic.HandLandmark.PINKY_MCP)])
    }

    # Si la mano es izquierda, ajusta los pines sumándoles 4.
    # Esto asegura que los gestos de la mano izquierda enciendan LEDs diferentes a los de la mano derecha.
    if is_left_hand:
        gestures = {k + 4: v for k, v in gestures.items()}

    return gestures

'''def detect_gesture(landmarks, is_left_hand):
    """
    Detecta gestos específicos para encender LEDs.
    """
    gestures = {
        2: landmarks[mp_holistic.HandLandmark.INDEX_FINGER_TIP].y < landmarks[mp_holistic.HandLandmark.INDEX_FINGER_MCP].y and \
           all(landmarks[finger].y > landmarks[finger_mcp].y for finger, finger_mcp in [
               (mp_holistic.HandLandmark.MIDDLE_FINGER_TIP, mp_holistic.HandLandmark.MIDDLE_FINGER_MCP),
               (mp_holistic.HandLandmark.RING_FINGER_TIP, mp_holistic.HandLandmark.RING_FINGER_MCP),
               (mp_holistic.HandLandmark.PINKY_TIP, mp_holistic.HandLandmark.PINKY_MCP)]),
        3: all(landmarks[finger].y < landmarks[finger_mcp].y for finger, finger_mcp in [
               (mp_holistic.HandLandmark.INDEX_FINGER_TIP, mp_holistic.HandLandmark.INDEX_FINGER_MCP),
               (mp_holistic.HandLandmark.MIDDLE_FINGER_TIP, mp_holistic.HandLandmark.MIDDLE_FINGER_MCP)]) and \
           all(landmarks[finger].y > landmarks[finger_mcp].y for finger, finger_mcp in [
               (mp_holistic.HandLandmark.RING_FINGER_TIP, mp_holistic.HandLandmark.RING_FINGER_MCP),
               (mp_holistic.HandLandmark.PINKY_TIP, mp_holistic.HandLandmark.PINKY_MCP)]),
        4: all(landmarks[finger].y < landmarks[finger_mcp].y for finger, finger_mcp in [
               (mp_holistic.HandLandmark.INDEX_FINGER_TIP, mp_holistic.HandLandmark.INDEX_FINGER_MCP),
               (mp_holistic.HandLandmark.MIDDLE_FINGER_TIP, mp_holistic.HandLandmark.MIDDLE_FINGER_MCP),
               (mp_holistic.HandLandmark.RING_FINGER_TIP, mp_holistic.HandLandmark.RING_FINGER_MCP)]),
        5: all(landmarks[finger].y < landmarks[finger_mcp].y for finger, finger_mcp in [
               (mp_holistic.HandLandmark.THUMB_TIP, mp_holistic.HandLandmark.THUMB_IP),
               (mp_holistic.HandLandmark.INDEX_FINGER_TIP, mp_holistic.HandLandmark.INDEX_FINGER_MCP),
               (mp_holistic.HandLandmark.MIDDLE_FINGER_TIP, mp_holistic.HandLandmark.MIDDLE_FINGER_MCP),
               (mp_holistic.HandLandmark.RING_FINGER_TIP, mp_holistic.HandLandmark.RING_FINGER_MCP),
               (mp_holistic.HandLandmark.PINKY_TIP, mp_holistic.HandLandmark.PINKY_MCP)])
    }
    # Determinar LEDs para la mano izquierda
    if is_left_hand:
        gestures = {k + 4: v for k, v in gestures.items()}
    return gestures
'''
def reset_leds():
    """Apaga todos los LEDs."""
    for pin in led_pins.values():
        pin.write(0)

while cap.isOpened():
    success, frame = cap.read()
    if not success:
        break

    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = holistic.process(frame_rgb)

    # Apagar LEDs por defecto
    reset_leds()

    # Procesar la mano derecha
    if results.right_hand_landmarks:
        mp_drawing.draw_landmarks(frame, results.right_hand_landmarks, mp_holistic.HAND_CONNECTIONS)
        gestures = detect_gesture(results.right_hand_landmarks.landmark, is_left_hand=False)
        for pin, active in gestures.items():
            led_pins[pin].write(1 if active else 0)

    # Procesar la mano izquierda
    if results.left_hand_landmarks:
        mp_drawing.draw_landmarks(frame, results.left_hand_landmarks, mp_holistic.HAND_CONNECTIONS)
        gestures = detect_gesture(results.left_hand_landmarks.landmark, is_left_hand=True)
        for pin, active in gestures.items():
            led_pins[pin].write(1 if active else 0)

    # Mostrar texto de identificación de la mano
    if results.right_hand_landmarks:
        cv2.putText(frame, "Mano Derecha", (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    if results.left_hand_landmarks:
        cv2.putText(frame, "Mano Izquierda", (10, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

    # Mostrar la imagen procesada
    cv2.imshow("Frame", frame)
    if cv2.waitKey(1) & 0xFF == 27:  # Presionar 'ESC' para salir
        break

# Apagar todos los LEDs al salir
reset_leds()
board.exit()
cap.release()
cv2.destroyAllWindows()

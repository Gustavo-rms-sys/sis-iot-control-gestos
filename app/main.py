import cv2
import mediapipe as mp
from pyfirmata2 import Arduino, SERVO

# Inicializar la conexión con Arduino
board = Arduino("COM9")  # Cambia "COM7" según el puerto correcto

# Configurar el pin 11 como SERVO
servo_pin = board.get_pin('d:11:s')  # Configura el pin 11 como SERVO

# Inicializar MediaPipe Hands
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=2, min_detection_confidence=0.5, min_tracking_confidence=0.5)
mp_drawing = mp.solutions.drawing_utils

# Captura de video
cap = cv2.VideoCapture(0)

# Variables para el estado del servo
servo_state = "closed"  # Estado inicial
servo_open_angle = 90   # Ángulo para abrir
servo_close_angle = 0   # Ángulo para cerrar

def set_servo_angle(angle):
    """
    Configura el ángulo del servo motor.
    """
    servo_pin.write(angle)

def is_hand_raised(hand_landmarks, hand_label):
    """
    Determina si la mano está levantada basada en la posición de los dedos.
    """
    wrist = hand_landmarks[mp_hands.HandLandmark.WRIST]
    index_tip = hand_landmarks[mp_hands.HandLandmark.INDEX_FINGER_TIP]

    # Si la punta del índice está por encima de la muñeca, la mano se considera levantada
    return index_tip.y < wrist.y

while cap.isOpened():
    success, frame = cap.read()
    if not success:
        break

    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(frame_rgb)

    if results.multi_hand_landmarks:
        for idx, hand_landmarks in enumerate(results.multi_hand_landmarks):
            # Dibujar los puntos clave de las manos
            mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            # Determinar si la mano está levantada
            hand_label = results.multi_handedness[idx].classification[0].label  # 'Left' o 'Right'
            if is_hand_raised(hand_landmarks.landmark, hand_label):
                if hand_label == "Right" and servo_state != "open":
                    # Abrir puertas
                    set_servo_angle(servo_open_angle)
                    servo_state = "open"
                    print("Puertas abiertas")
                elif hand_label == "Left" and servo_state != "closed":
                    # Cerrar puertas
                    set_servo_angle(servo_close_angle)
                    servo_state = "closed"
                    print("Puertas cerradas")

    # Mostrar el estado del servo en pantalla
    cv2.putText(frame, f"Estado Servo: {servo_state}", (10, 50),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

    # Mostrar la imagen procesada
    cv2.imshow("Frame", frame)
    if cv2.waitKey(1) & 0xFF == 27:  # Presionar 'ESC' para salir
        break

# Apagar el servo al salir
set_servo_angle(servo_close_angle)
board.exit()
cap.release()
cv2.destroyAllWindows()

import cv2
import mediapipe as mp
from pyfirmata2 import Arduino, PWM

# Inicializar la conexión con Arduino
board = Arduino("COM7")  # Ajusta el puerto COM del Arduino

# Configurar pines PWM para los LEDs
led_pins = [board.get_pin(f'd:{pin}:p') for pin in range(10, 11)]  # Pines 8 al 12

# Inicializar MediaPipe Pose
mp_pose = mp.solutions.pose
pose = mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5)

# Captura de video
cap = cv2.VideoCapture(0)

def set_led_intensity(percentage):
    """Ajusta la intensidad progresiva de cada LED en función del porcentaje dado."""
    num_leds = len(led_pins)
    led_step = 1.0 / num_leds  # Incremento de porcentaje para cada LED

    for i, led in enumerate(led_pins):
        # Calcular el nivel de intensidad para cada LED en función de la posición del brazo
        led_intensity = max(0, min(1, (percentage - i * led_step) / led_step))
        led.write(led_intensity)  # Ajusta la intensidad de cada LED progresivamente

while cap.isOpened():
    success, frame = cap.read()
    if not success:
        break

    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    height, width, _ = frame.shape

    # Procesar la imagen para obtener los puntos clave del cuerpo
    results = pose.process(frame_rgb)
    if results.pose_landmarks:
        # Obtener los puntos clave necesarios
        landmarks = results.pose_landmarks.landmark

        # Coordenadas de hombros y muñecas
        left_shoulder_y = landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER].y * height
        right_shoulder_y = landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER].y * height
        left_wrist_y = landmarks[mp_pose.PoseLandmark.LEFT_WRIST].y * height
        right_wrist_y = landmarks[mp_pose.PoseLandmark.RIGHT_WRIST].y * height

        # Determinar la altura relativa de los brazos
        left_arm_ratio = max(0, min(1, (left_shoulder_y - left_wrist_y) / left_shoulder_y))
        right_arm_ratio = max(0, min(1, (right_shoulder_y - right_wrist_y) / right_shoulder_y))

        # Calcular el promedio de ambos brazos para obtener un valor de intensidad general
        arm_lift_percentage = (left_arm_ratio + right_arm_ratio) / 2

        # Ajustar la intensidad de los LEDs en función del porcentaje de levantamiento
        set_led_intensity(arm_lift_percentage)

        # Visualización del estado en el cuadro de video
        cv2.putText(frame, f"Intensidad LEDs: {int(arm_lift_percentage * 100)}%", (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

        # Dibujar los puntos clave y conexiones del cuerpo
        mp.solutions.drawing_utils.draw_landmarks(
            frame, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)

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


'''import cv2
import mediapipe as mp
from pyfirmata2 import Arduino, PWM

# Inicializar la conexión con Arduino
board = Arduino("COM7")  # Ajusta el puerto COM del Arduino

# Configurar pines PWM para los LEDs
led_pins = [board.get_pin(f'd:{pin}:p') for pin in range(9, 12)]  # Pines 8 al 12

# Inicializar MediaPipe Pose
mp_pose = mp.solutions.pose
pose = mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5)

# Captura de video
cap = cv2.VideoCapture(0)

def set_led_intensity(percentage):
    """Ajusta la intensidad de cada LED en función del porcentaje dado."""
    num_leds = len(led_pins)
    leds_to_turn_on = int(percentage * num_leds)
    for i, led in enumerate(led_pins):
        # Encender los LEDs progresivamente según el porcentaje
        if i < leds_to_turn_on:
            led.write(1.0)  # LED a máxima intensidad
        else:
            led.write(0.0)  # LED apagado

while cap.isOpened():
    success, frame = cap.read()
    if not success:
        break

    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    height, width, _ = frame.shape

    # Procesar la imagen para obtener los puntos clave del cuerpo
    results = pose.process(frame_rgb)
    if results.pose_landmarks:
        # Obtener los puntos clave necesarios
        landmarks = results.pose_landmarks.landmark

        # Coordenadas de hombros y muñecas
        left_shoulder_y = landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER].y * height
        right_shoulder_y = landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER].y * height
        left_wrist_y = landmarks[mp_pose.PoseLandmark.LEFT_WRIST].y * height
        right_wrist_y = landmarks[mp_pose.PoseLandmark.RIGHT_WRIST].y * height

        # Determinar la altura relativa de los brazos
        left_arm_ratio = max(0, min(1, (left_shoulder_y - left_wrist_y) / left_shoulder_y))
        right_arm_ratio = max(0, min(1, (right_shoulder_y - right_wrist_y) / right_shoulder_y))

        # Calcular el promedio de ambos brazos para obtener un valor de intensidad general
        arm_lift_percentage = (left_arm_ratio + right_arm_ratio) / 2

        # Ajustar la intensidad de los LEDs en función del porcentaje de levantamiento
        set_led_intensity(arm_lift_percentage)

        # Visualización del estado en el cuadro de video
        cv2.putText(frame, f"Intensidad LEDs: {int(arm_lift_percentage * 100)}%", (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

        # Dibujar los puntos clave y conexiones del cuerpo
        mp.solutions.drawing_utils.draw_landmarks(
            frame, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)

    # Mostrar la imagen en la ventana
    cv2.imshow("Frame", frame)
    if cv2.waitKey(1) & 0xFF == 27:  # Presionar 'ESC' para salir
        break

# Apagar los LEDs y cerrar la conexión
for led in led_pins:
    led.write(0)  # Asegúrate de apagar los LEDs al finalizar
board.exit()
cap.release()
cv2.destroyAllWindows()'''
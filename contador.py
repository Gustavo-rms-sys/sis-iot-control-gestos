import cv2
import mediapipe as mp
import numpy as np
from math import acos, degrees
############################ Arduino
from pyfirmata2 import Arduino, OUTPUT  # Arduino COM

# Inicializar la conexión con Arduino
board = Arduino("COM7")  # Ajusta el puerto COM del Arduino

# Configurar pines para LEDs
pulgar_led = board.get_pin('d:12:o')
indice_led = board.get_pin('d:11:o')
medio_led = board.get_pin('d:10:o')
anular_led = board.get_pin('d:9:o')
menique_led = board.get_pin('d:8:o')


############################

def palm_centroid(coordinates_list):
    coordinates = np.array(coordinates_list)
    centroid = np.mean(coordinates, axis=0)
    centroid = int(centroid[0]), int(centroid[1])
    return centroid


mp_drawing = mp.solutions.drawing_utils
mp_drawing_styles = mp.solutions.drawing_styles
mp_hands = mp.solutions.hands

cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

# Pulgar
thumb_points = [1, 2, 4]

# Índice, medio, anular y meñique
palm_points = [0, 1, 2, 5, 9, 13, 17]
fingertips_points = [8, 12, 16, 20]
finger_base_points = [6, 10, 14, 18]

# Colores
VERDE = (48, 255, 48)
AZUL = (192, 101, 21)
AMARILLO = (0, 204, 255)
PURPURA = (128, 64, 128)
ROSADO = (180, 229, 255)

with mp_hands.Hands(
        model_complexity=1,
        max_num_hands=1,
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5) as hands:
    while True:
        ret, frame = cap.read()
        if ret == False:
            break
        frame = cv2.flip(frame, 1)
        height, width, _ = frame.shape
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(frame_rgb)
        fingers_counter = "_"
        thickness = [2, 2, 2, 2, 2]
        fingers_raised = [False] * 5  # Lista de desos Levantados

        if results.multi_hand_landmarks:
            coordinates_thumb = []
            coordinates_palm = []
            coordinates_ft = []
            coordinates_fb = []
            for hand_landmarks in results.multi_hand_landmarks:
                for index in thumb_points:
                    x = int(hand_landmarks.landmark[index].x * width)
                    y = int(hand_landmarks.landmark[index].y * height)
                    coordinates_thumb.append([x, y])

                for index in palm_points:
                    x = int(hand_landmarks.landmark[index].x * width)
                    y = int(hand_landmarks.landmark[index].y * height)
                    coordinates_palm.append([x, y])

                for index in fingertips_points:
                    x = int(hand_landmarks.landmark[index].x * width)
                    y = int(hand_landmarks.landmark[index].y * height)
                    coordinates_ft.append([x, y])

                for index in finger_base_points:
                    x = int(hand_landmarks.landmark[index].x * width)
                    y = int(hand_landmarks.landmark[index].y * height)
                    coordinates_fb.append([x, y])
                ##########################
                # Pulgar
                p1 = np.array(coordinates_thumb[0])
                p2 = np.array(coordinates_thumb[1])
                p3 = np.array(coordinates_thumb[2])

                l1 = np.linalg.norm(p2 - p3)
                l2 = np.linalg.norm(p1 - p3)
                l3 = np.linalg.norm(p1 - p2)

                # Calcular el ángulo
                angle = degrees(acos((l1 ** 2 + l3 ** 2 - l2 ** 2) / (2 * l1 * l3)))
                thumb_finger = np.array(False)
                if angle > 150:
                    thumb_finger = np.array(True)

                ################################
                # Índice, medio, anular y meñique
                nx, ny = palm_centroid(coordinates_palm)
                cv2.circle(frame, (nx, ny), 3, (0, 255, 0), 2)
                coordinates_centroid = np.array([nx, ny])
                coordinates_ft = np.array(coordinates_ft)
                coordinates_fb = np.array(coordinates_fb)

                # Distancias
                d_centrid_ft = np.linalg.norm(coordinates_centroid - coordinates_ft, axis=1)
                d_centrid_fb = np.linalg.norm(coordinates_centroid - coordinates_fb, axis=1)
                dif = d_centrid_ft - d_centrid_fb
                fingers = dif > 0
                fingers = np.append(thumb_finger, fingers)
                fingers_counter = str(np.count_nonzero(fingers == True))

                for (i, finger) in enumerate(fingers):
                    if finger == True:
                        thickness[i] = -1
                        fingers_raised[i] = True  # Marcar el dedo como levantado

                mp_drawing.draw_landmarks(
                    frame,
                    hand_landmarks,
                    mp_hands.HAND_CONNECTIONS,
                    mp_drawing_styles.get_default_hand_landmarks_style(),
                    mp_drawing_styles.get_default_hand_connections_style())

        ################################
        # Visualización
        cv2.rectangle(frame, (0, 0), (80, 80), (125, 220, 0), -1)
        cv2.putText(frame, fingers_counter, (15, 65), 1, 5, (255, 255, 255), 2)
        # Pulgar
        cv2.rectangle(frame, (100, 10), (150, 60), ROSADO, thickness[0])
        cv2.putText(frame, "Pulgar", (100, 80), 1, 1, (255, 255, 255), 2)
        # Índice
        cv2.rectangle(frame, (160, 10), (210, 60), PURPURA, thickness[1])
        cv2.putText(frame, "Indice", (160, 80), 1, 1, (255, 255, 255), 2)
        # Medio
        cv2.rectangle(frame, (220, 10), (270, 60), AMARILLO, thickness[2])
        cv2.putText(frame, "Medio", (220, 80), 1, 1, (255, 255, 255), 2)
        # Anular
        cv2.rectangle(frame, (280, 10), (330, 60), VERDE, thickness[3])
        cv2.putText(frame, "Anular", (280, 80), 1, 1, (255, 255, 255), 2)
        # Menique
        cv2.rectangle(frame, (340, 10), (390, 60), AZUL, thickness[4])
        cv2.putText(frame, "Menique", (340, 80), 1, 1, (255, 255, 255), 2)

        # Agregar lógica para acciones cuando se levanta cada dedo
        for i, raised in enumerate(fingers_raised):
            if raised:
                # Acciones para el pulgar
                if i == 0:
                    color = ROSADO  # Color del Pulgar
                    label = "Pulgar"
                    YposLabel = 100
                    ############### Arduino
                    pulgar_led.write(1)  # Enciende el LED del pulgar
                    ###############

                # Acciones para el índice
                elif i == 1:
                    color = PURPURA  # Color del índice
                    label = "Indice"
                    YposLabel = 115
                    ############### Arduino
                    indice_led.write(1)  # Enciende el LED del índice
                    ###############

                # Acciones para el medio
                elif i == 2:
                    color = AMARILLO  # Color del medio
                    label = "Medio"
                    YposLabel = 130
                    ############### Arduino
                    medio_led.write(1)  # Enciende el LED del medio
                    ###############

                # Acciones para el anular
                elif i == 3:
                    color = VERDE  # Color del anular
                    label = "Anular"
                    YposLabel = 145
                    ############### Arduino
                    anular_led.write(1)  # Enciende el LED del anular
                    ###############

                # Acciones para el meñique
                elif i == 4:
                    color = AZUL  # Color del meñique
                    label = "Menique"
                    YposLabel = 160
                    ############### Arduino
                    menique_led.write(1)  # Enciende el LED del meñique
                    ###############

                # Dibuja un círculo de color en la esquina derecha
                cv2.circle(frame, (width - 30, 30), 10, color, -1)
                cv2.putText(frame, f"{label} Levantado", (10, YposLabel), 1, 1, (color), 2)
            ############# Arduino
            else:
                # Acciones para apagar los LEDs cuando el dedo se baja
                if i == 0:
                    pulgar_led.write(0)

                elif i == 1:
                    indice_led.write(0)

                elif i == 2:
                    medio_led.write(0)

                elif i == 3:
                    anular_led.write(0)

                elif i == 4:
                    menique_led.write(0)
            ###############
        # ...

        cv2.imshow("Frame", frame)
        if cv2.waitKey(1) & 0xFF == 27:
            break
#################### Arduino-Apagar los LEDs y cerrar la conexión al finalizar
pulgar_led.write(0)
indice_led.write(0)
medio_led.write(0)
anular_led.write(0)
menique_led.write(0)
# Apaga otros LEDs según sea necesario
board.exit()
####################
cap.release()
cv2.destroyAllWindows()
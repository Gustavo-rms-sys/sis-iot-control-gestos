# Control de Arduino por gestos · IoT

Controlar hardware real con la mano. La webcam detecta los puntos de la mano con
**MediaPipe** y traduce el gesto en órdenes que viajan a un **Arduino** por pyFirmata:
encender LEDs, regular su intensidad por PWM o mover un servo.

Incluye además un nodo **ESP32** que publica temperatura y humedad por **MQTT**.

*Controlling real hardware with your hand. MediaPipe tracks hand landmarks from the
webcam and translates gestures into Arduino commands over pyFirmata. Plus an ESP32
node publishing sensor telemetry over MQTT.*

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-5C3EE8?style=flat-square&logo=opencv&logoColor=white)
![MediaPipe](https://img.shields.io/badge/MediaPipe-0097A7?style=flat-square)
![Arduino](https://img.shields.io/badge/Arduino-00878F?style=flat-square&logo=arduino&logoColor=white)
![ESP32](https://img.shields.io/badge/ESP32-E7352C?style=flat-square&logo=espressif&logoColor=white)
![MQTT](https://img.shields.io/badge/MQTT-660066?style=flat-square&logo=mqtt&logoColor=white)

---

## Qué hace cada programa

| Archivo | Gesto de entrada | Qué controla |
| :--- | :--- | :--- |
| `app/gesture.py` | distancia entre dedos | intensidad de un LED por **PWM** |
| `app/main.py` | posición de la mano | ángulo de un **servomotor** |
| `app/controller.py` | pose completa (MediaPipe Holistic) | banco de **8 LEDs** |
| `contador.py` | dedos levantados | un LED por dedo |
| `arduino/sketch_oct6a.ino` | — | **ESP32 + DHT**: publica temperatura y humedad por MQTT |

`contador.py` es el más interesante de leer: calcula el ángulo de cada articulación
con `acos` y grados para decidir si el dedo está extendido o recogido, en lugar de
comparar coordenadas a ojo.

## Cómo está montado

```
 Webcam ──► MediaPipe Hands ──► 21 puntos de la mano
                                      │
                                      ▼
                            lógica de gesto (ángulos / distancias)
                                      │
                                      ▼
                        pyFirmata2 ──► Arduino ──► LED · PWM · Servo


 ESP32 + DHT ──► WiFi ──► MQTT (EMQX) ──► JSON con temperatura y humedad
```

El Arduino no lleva programa propio: corre el firmware **StandardFirmata** y toda la
lógica vive en Python. Eso permite cambiar el comportamiento sin volver a flashear.

## Puesta en marcha

### Lado Python

```bash
pip install opencv-python mediapipe pyfirmata2 numpy
```

1. Carga **StandardFirmata** en el Arduino desde el IDE
   (*Archivo → Ejemplos → Firmata → StandardFirmata*)
2. Ajusta el puerto en el script: `Arduino("COM9")` → el tuyo
   (`COM*` en Windows, `/dev/ttyUSB0` o `/dev/ttyACM0` en Linux)
3. Ejecuta el que quieras, por ejemplo:

```bash
python contador.py
```

### Lado ESP32

Abre `arduino/sketch_oct6a.ino` y rellena antes de compilar:

```cpp
const char* ssid     = "TU_RED_WIFI";
const char* password = "TU_CONTRASENA_WIFI";
const char* mqttServer = "192.168.x.x";   // IP de tu broker EMQX
```

Librerías necesarias: `WiFi`, `PubSubClient`, `DHTesp`, `ArduinoJson`.

## Montaje

| Componente | Conexión |
| :--- | :--- |
| LEDs | pines digitales 2–9 (`controller.py`), 10–12 (`contador.py`) |
| LED con PWM | pin 10 (`gesture.py`) |
| Servomotor | pin 11 (`main.py`) |
| Sensor DHT | pin 15 del ESP32 |

Cada LED con su resistencia en serie. El servo conviene alimentarlo aparte si consume
más de lo que da la placa.

## Nota sobre credenciales

Las credenciales Wi-Fi del sketch son marcadores de posición, no las reales.
Pon las tuyas en local y no las subas: un `.ino` con la contraseña de tu red dentro
es exactamente el tipo de archivo que los buscadores de código indexan.

---

<sub>Proyecto académico · Internet de las Cosas · Escuela Militar de Ingeniería (EMI)</sub>

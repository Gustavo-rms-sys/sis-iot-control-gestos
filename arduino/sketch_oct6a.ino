#include <WiFi.h>
#include <PubSubClient.h>
#include <DHTesp.h>
#include <ArduinoJson.h>

// Reemplaza con tus credenciales Wi-Fi
const char* ssid = "TU_RED_WIFI";
const char* password = "TU_CONTRASENA_WIFI";

// Dirección IP del servidor EMQX
const char* mqttServer = "192.168.254.22";  // Cambia por la IP de tu servidor EMQX
const int mqttPort = 1883;  // Puerto por defecto de MQTT

WiFiClient espClient;
PubSubClient client(espClient);

int pinDHT = 15;
DHTesp dht;

void setup() {
    Serial.begin(115200);
    WiFi.begin(ssid, password);

    while (WiFi.status() != WL_CONNECTED) {
        delay(1000);
        Serial.println("Conectando a WiFi...");
    }
    Serial.println("Conectado a WiFi");

    // Configuración del servidor MQTT
    client.setServer(mqttServer, mqttPort);

    // Iniciar el sensor DHT
    dht.setup(pinDHT, DHTesp::DHT11);
}

void reconnect() {
    while (!client.connected()) {
        Serial.print("Intentando conexión MQTT...");
        if (client.connect("ESP32Client")) {
            Serial.println("Conectado al broker MQTT");
        } else {
            Serial.print("Fallo con código ");
            Serial.println(client.state());
            delay(2000);
        }
    }
}

void loop() {
    if (!client.connected()) {
        reconnect();
    }
    client.loop();
    
    // Obtener los datos de temperatura y humedad
    TempAndHumidity data = dht.getTempAndHumidity();

    // Verificar si las lecturas son válidas
    if (isnan(data.temperature) || isnan(data.humidity)) {
        Serial.println("Error al leer el sensor DHT11");
        return;
    }
    
    // Crear un objeto JSON
    StaticJsonDocument<200> jsonDoc; // Ajusta el tamaño según sea necesario
    jsonDoc["temperatura"] = data.temperature;
    jsonDoc["humedad"] = data.humidity;

    // Convertir el objeto JSON a cadena
    char jsonBuffer[256];  // Buffer para almacenar el JSON
    serializeJson(jsonDoc, jsonBuffer);

    // Publicar los datos en el topic de MQTT
    client.publish("sensor/datos", jsonBuffer);

    Serial.print("Publicando datos: ");
    Serial.println(jsonBuffer);
    
    delay(3000);  // Espera 3 segundos entre lecturas
}

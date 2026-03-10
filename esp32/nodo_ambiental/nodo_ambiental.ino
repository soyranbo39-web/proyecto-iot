#include <WiFi.h>
#include <PubSubClient.h>
#include <DHT.h>
#include <ArduinoJson.h>
#include "config_nodo.h"

WiFiClient espClient;
PubSubClient mqtt(espClient);
DHT dht(PIN_DHT, TIPO_DHT);

unsigned long ultimoEnvio = 0;
const unsigned long INTERVALO_MS = 5000;

enum ModoRelay {
  RELAY_AUTO,
  RELAY_MANUAL,
};

ModoRelay modoRelay = RELAY_AUTO;

// Umbrales con histeresis para evitar conmutaciones rapidas del relay.
const float TEMP_ON = 27.0;
const float TEMP_OFF = 26.0;
const float LUZ_ON = 35.0;
const float LUZ_OFF = 45.0;

String topicDatos() {
  return "iot/ambiente/" + String(NODO_ID);
}

String topicControl() {
  return "iot/control/" + String(NODO_ID);
}

void conectarWifi() {
  if (WiFi.status() == WL_CONNECTED) {
    return;
  }

  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);

  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
  }
}

void callbackControl(char* topic, byte* payload, unsigned int length) {
  if (String(topic) != topicControl()) {
    return;
  }

  String comando;
  for (unsigned int i = 0; i < length; i++) {
    comando += (char)payload[i];
  }
  comando.trim();
  comando.toUpperCase();

  if (comando == "1") {
    modoRelay = RELAY_MANUAL;
    digitalWrite(PIN_RELAY, HIGH);
  } else if (comando == "0") {
    modoRelay = RELAY_MANUAL;
    digitalWrite(PIN_RELAY, LOW);
  } else if (comando == "AUTO" || comando == "A") {
    modoRelay = RELAY_AUTO;
  } else if (comando == "MANUAL" || comando == "M") {
    modoRelay = RELAY_MANUAL;
  }
}

void conectarMqtt() {
  while (!mqtt.connected()) {
    if (mqtt.connect(NODO_ID)) {
      mqtt.subscribe(topicControl().c_str());
    } else {
      delay(2000);
    }
  }
}

float leerLuzPorcentaje() {
  int lecturaCruda = analogRead(PIN_LDR);
  float porcentaje = (lecturaCruda / 4095.0) * 100.0;
  if (porcentaje < 0) porcentaje = 0;
  if (porcentaje > 100) porcentaje = 100;
  return porcentaje;
}

void actualizarRelayAutomatico(float temperatura, float luz) {
  int estadoActual = digitalRead(PIN_RELAY);
  bool encender = (temperatura >= TEMP_ON) || (luz <= LUZ_ON);
  bool apagar = (temperatura <= TEMP_OFF) && (luz >= LUZ_OFF);

  if (estadoActual == LOW && encender) {
    digitalWrite(PIN_RELAY, HIGH);
  } else if (estadoActual == HIGH && apagar) {
    digitalWrite(PIN_RELAY, LOW);
  }
}

void publicarLectura() {
  float temperatura = dht.readTemperature();
  float humedad = dht.readHumidity();
  float luz = leerLuzPorcentaje();

  if (isnan(temperatura) || isnan(humedad) || isnan(luz)) {
    return;
  }

  if (modoRelay == RELAY_AUTO) {
    actualizarRelayAutomatico(temperatura, luz);
  }

  StaticJsonDocument<256> doc;
  doc["nodo"] = NODO_ID;
  doc["temperatura"] = temperatura;
  doc["humedad"] = humedad;
  doc["luz"] = luz;
  doc["relay"] = digitalRead(PIN_RELAY) == HIGH ? "1" : "0";
  doc["modo_relay"] = modoRelay == RELAY_AUTO ? "auto" : "manual";

  char buffer[256];
  serializeJson(doc, buffer);
  mqtt.publish(topicDatos().c_str(), buffer);
}

void setup() {
  pinMode(PIN_RELAY, OUTPUT);
  digitalWrite(PIN_RELAY, LOW);

  Serial.begin(115200);
  dht.begin();

  conectarWifi();
  mqtt.setServer(MQTT_SERVER, MQTT_PORT);
  mqtt.setCallback(callbackControl);
}

void loop() {
  conectarWifi();

  if (!mqtt.connected()) {
    conectarMqtt();
  }

  mqtt.loop();

  unsigned long ahora = millis();
  if (ahora - ultimoEnvio >= INTERVALO_MS) {
    ultimoEnvio = ahora;
    publicarLectura();
  }
}

#include <DHT.h>

// Prueba rapida para N1: sensor DHT + relay canal 1.
// Configuracion actual de prueba: DHT11.
const int PIN_DHT = 27;
const int DHTTYPE = DHT11;  // Cambia a DHT22 si tu modulo lo requiere
const int PIN_RELAY_N1 = 26;

// Si notas comportamiento invertido del relay, cambia a false.
const bool RELAY_ACTIVO_ALTO = true;

DHT dht(PIN_DHT, DHTTYPE);

bool leerDhtSeguro(float& t, float& h) {
  // Primer intento con cache interna de la libreria.
  h = dht.readHumidity(false);
  t = dht.readTemperature(false, false);
  if (!isnan(t) && !isnan(h)) {
    return true;
  }

  // Reintento forzado para evitar valores obsoletos.
  delay(30);
  yield();
  h = dht.readHumidity(true);
  t = dht.readTemperature(false, true);
  return !isnan(t) && !isnan(h);
}

void setRelay(bool encendido) {
  int nivel;
  if (RELAY_ACTIVO_ALTO) {
    nivel = encendido ? HIGH : LOW;
  } else {
    nivel = encendido ? LOW : HIGH;
  }
  digitalWrite(PIN_RELAY_N1, nivel);
}

void imprimirAyuda() {
  Serial.println("Comandos:");
  Serial.println("  1 -> Enciende relay N1");
  Serial.println("  0 -> Apaga relay N1");
  Serial.println("  t -> Muestra lectura inmediata");
  Serial.println("  a -> Modo auto (ON si temp > 30 C)");
  Serial.println("  m -> Modo manual");
}

bool modoAuto = false;
unsigned long ultimoEnvio = 0;
unsigned long ultimoErrorDht = 0;

void setup() {
  Serial.begin(115200);
  pinMode(PIN_RELAY_N1, OUTPUT);
  setRelay(false);

  dht.begin();
  delay(1500); // Tiempo de estabilizacion del sensor al encender

  Serial.println("\n=== PRUEBA N1 INICIADA ===");
  Serial.println("Sensor configurado: DHT11 | PIN_DHT=27");
  imprimirAyuda();
}

void loop() {
  if (Serial.available()) {
    char c = (char)Serial.read();

    if (c == '1') {
      modoAuto = false;
      setRelay(true);
      Serial.println("Relay N1: ON (manual)");
    } else if (c == '0') {
      modoAuto = false;
      setRelay(false);
      Serial.println("Relay N1: OFF (manual)");
    } else if (c == 't') {
      float t = NAN;
      float h = NAN;
      if (!leerDhtSeguro(t, h)) {
        Serial.println("Error leyendo DHT");
      } else {
        Serial.print("Temp: ");
        Serial.print(t, 1);
        Serial.print(" C | Hum: ");
        Serial.print(h, 1);
        Serial.println(" %");
      }
    } else if (c == 'a') {
      modoAuto = true;
      Serial.println("Modo AUTO activado (threshold 30 C)");
    } else if (c == 'm') {
      modoAuto = false;
      Serial.println("Modo MANUAL activado");
    }
  }

  unsigned long ahora = millis();
  if (ahora - ultimoEnvio >= 3000) {
    ultimoEnvio = ahora;

    float t = NAN;
    float h = NAN;

    if (!leerDhtSeguro(t, h)) {
      if (ahora - ultimoErrorDht >= 2000) {
        ultimoErrorDht = ahora;
        Serial.println("Error leyendo DHT");
      }
      delay(20);
      yield();
    } else {
      if (modoAuto) {
        setRelay(t > 30.0);
      }

      Serial.print("Temp: ");
      Serial.print(t, 1);
      Serial.print(" C | Hum: ");
      Serial.print(h, 1);
      Serial.print(" % | Relay: ");
      Serial.println(digitalRead(PIN_RELAY_N1) == HIGH ? "HIGH" : "LOW");
    }
  }

  // Cede CPU al scheduler para evitar watchdogs.
  delay(10);
}

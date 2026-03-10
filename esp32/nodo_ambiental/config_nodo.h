#pragma once

#include <DHT.h>

const char* WIFI_SSID = "INFINITUMADF7_2.4";
const char* WIFI_PASSWORD = "Yo2Rrty23V";
const char* MQTT_SERVER = "192.168.1.69";
const int MQTT_PORT = 1883;

// Cambiar este valor segun el nodo: nodo1, nodo2, nodo3.
const char* NODO_ID = "nodo1";

const int PIN_DHT = 27;
const int PIN_LDR = 34;
const int PIN_RELAY = 26;
const int TIPO_DHT = DHT11;

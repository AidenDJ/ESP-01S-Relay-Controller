#include <ESP8266WiFi.h>

const char* ssid     = "SoyorinDJ233";
const char* password = "22BILIbili33.";

WiFiServer server(25555);   // 局域网 HTTP 服务器端口 25555

void setup() {
  pinMode(0, OUTPUT);    // GPIO0 → 继电器
  digitalWrite(0, HIGH); // 默认断开
  Serial.begin(115200);

  WiFi.mode(WIFI_STA);
  WiFi.begin(ssid, password);

  while (WiFi.status() != WL_CONNECTED) {
    delay(500); Serial.print(".");
  }
  Serial.println("\nWiFi 已连接");
  Serial.print("IP: "); Serial.println(WiFi.localIP());

  server.begin();
}

void loop() {
  WiFiClient client = server.available();
  if (!client) return;

  String req = client.readStringUntil('\r');
  client.flush();

  String body = "未知指令";
  if (req.indexOf("GET /on") != -1) {
    digitalWrite(0, LOW);  // 闭合继电器
    body = "继电器 ON";
  } else if (req.indexOf("GET /off") != -1) {
    digitalWrite(0, HIGH); // 断开继电器
    body = "继电器 OFF";
  }

  client.println("HTTP/1.1 200 OK");
  client.println("Content-Type: text/plain");
  client.println("Connection: close");
  client.println();
  client.println(body);
  client.stop();
}
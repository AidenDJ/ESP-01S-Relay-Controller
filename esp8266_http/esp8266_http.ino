#include <ESP8266WiFi.h>

const char* ssid = "SoyorinDJ233";
const char* password = "22BILIbili33.";

WiFiServer server(25555); // HTTP 服务器端口

void setup() {
  pinMode(0, OUTPUT);     // GPIO0 → 继电器
  digitalWrite(0, HIGH);  // 默认断开继电器
  Serial.begin(115200);
  
  WiFi.mode(WIFI_STA);
  WiFi.begin(ssid, password);
  
  // 等待 WiFi 连接
  Serial.print("连接 WiFi");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  
  Serial.println("\nWiFi 已连接");
  Serial.print("IP: "); 
  Serial.println(WiFi.localIP());
  
  server.begin();
  Serial.println("HTTP 服务器已启动");
}

void loop() {
  WiFiClient client = server.available();
  
  if (!client) {
    return; // 没有客户端连接
  }
  
  Serial.println("\n新客户端连接");
  
  // 设置超时时间（1秒）
  unsigned long timeout = millis() + 1000;
  
  // 读取请求行
  String requestLine = "";
  while (client.connected() && millis() < timeout) {
    if (client.available()) {
      char c = client.read();
      if (c == '\n') break; // 请求行结束
      if (c != '\r') requestLine += c;
    }
  }
  
  Serial.print("请求: ");
  Serial.println(requestLine);
  
  // 跳过剩余的请求头
  while (client.connected() && millis() < timeout) {
    if (client.available()) {
      String line = client.readStringUntil('\n');
      if (line == "\r" || line.length() <= 1) break; // 空行表示头结束
    }
  }
  
  // 处理请求
  String responseBody = "未知指令";
  
  if (requestLine.indexOf("GET /on") >= 0) {
    digitalWrite(0, LOW);  // 闭合继电器
    responseBody = "继电器 ON";
    Serial.println("执行: 继电器开启");
    
  } else if (requestLine.indexOf("GET /off") >= 0) {
    digitalWrite(0, HIGH); // 断开继电器
    responseBody = "继电器 OFF";
    Serial.println("执行: 继电器关闭");
    
  } else if (requestLine.indexOf("GET /status") >= 0) {
    // 读取当前继电器状态
    String state = (digitalRead(0) == LOW) ? "ON" : "OFF";
    responseBody = "继电器状态: " + state;
    Serial.println("状态查询: " + state);
    
  } else if (requestLine.indexOf("GET /") >= 0) {
    // 根路径请求
    responseBody = "ESP8266 继电器控制器\n";
    responseBody += "可用端点:\n";
    responseBody += "  /on     - 开启继电器\n";
    responseBody += "  /off    - 关闭继电器\n";
    responseBody += "  /status - 查询状态\n";
    Serial.println("处理根路径请求");
  }
  
  // 发送 HTTP 响应
  client.println("HTTP/1.1 200 OK");
  client.println("Content-Type: text/plain");
  client.println("Connection: close");
  client.println("Cache-Control: no-cache");
  client.println("Access-Control-Allow-Origin: *"); // 允许跨域
  client.print("Content-Length: ");
  client.println(responseBody.length());
  client.println(); // 空行分隔头部和主体
  client.println(responseBody);
  
  // 调试输出
  Serial.println("发送响应:");
  Serial.println(responseBody);
  
  // 延迟确保数据发送完成
  delay(10);
  client.stop();
  Serial.println("客户端断开连接");
}
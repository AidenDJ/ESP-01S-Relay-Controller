# ESP8266 继电器控制器

这是一个基于ESP8266的HTTP继电器控制器，可以通过Web请求远程控制继电器开关。

## 硬件要求

### 必需组件
- **ESP8266开发板** (NodeMCU, Wemos D1 Mini等)
- **继电器模块** (5V继电器模块，支持3.3V控制信号)
- **面包板和连接线**

### 推荐组件
- **电源适配器** (5V/1A以上)
- **LED指示灯** (可选，用于状态显示)
- **电阻** (220Ω，用于LED限流)

## 硬件连接

### 继电器连接
```
ESP8266    →    继电器模块
GPIO0      →    IN (控制信号)
3.3V       →    VCC
GND        →    GND
```

### 继电器输出
```
继电器模块    →    负载设备
COM (公共端)  →    电源正极
NO (常开端)   →    设备正极
NC (常闭端)   →    不使用
```

### 电源连接
```
5V电源    →    继电器模块
正极      →    VCC
负极      →    GND
```

## 软件配置

### 1. 安装Arduino IDE
1. 下载并安装 [Arduino IDE](https://www.arduino.cc/en/software)
2. 添加ESP8266开发板支持

### 2. 配置开发板
1. 打开Arduino IDE
2. 进入 `文件` → `首选项`
3. 在 `附加开发板管理器网址` 中添加：
   ```
   http://arduino.esp8266.com/stable/package_esp8266com_index.json
   ```
4. 进入 `工具` → `开发板` → `开发板管理器`
5. 搜索 `ESP8266` 并安装

### 3. 选择开发板
- 进入 `工具` → `开发板` → `ESP8266 Arduino`
- 选择你的ESP8266型号 (如 `NodeMCU 1.0`)

### 4. 配置WiFi设置
在 `esp8266_http.ino` 中修改WiFi配置：

```cpp
const char* ssid = "你的WiFi名称";
const char* password = "你的WiFi密码";
```

### 5. 上传代码
1. 连接ESP8266到电脑
2. 选择正确的COM端口
3. 点击上传按钮

## 功能说明

### HTTP API接口

#### 1. 开启继电器
```
GET http://[ESP8266_IP]:25555/on
```
**响应**: `继电器 ON`

#### 2. 关闭继电器
```
GET http://[ESP8266_IP]:25555/off
```
**响应**: `继电器 OFF`

#### 3. 查询状态
```
GET http://[ESP8266_IP]:25555/status
```
**响应**: `继电器状态: ON` 或 `继电器状态: OFF`

#### 4. 获取帮助信息
```
GET http://[ESP8266_IP]:25555/
```
**响应**: 显示所有可用端点的说明

### 继电器逻辑
- **GPIO0 = LOW**: 继电器闭合 (ON)
- **GPIO0 = HIGH**: 继电器断开 (OFF)
- **默认状态**: 继电器断开 (安全考虑)

## 使用示例

### 使用curl命令测试
```bash
# 开启继电器
curl http://192.168.10.21:25555/on

# 关闭继电器
curl http://192.168.10.21:25555/off

# 查询状态
curl http://192.168.10.21:25555/status
```

### 使用Python测试
```python
import requests

esp_ip = "192.168.10.21"
port = 25555

# 开启继电器
response = requests.get(f"http://{esp_ip}:{port}/on")
print(response.text)

# 查询状态
response = requests.get(f"http://{esp_ip}:{port}/status")
print(response.text)
```

## 故障排除

### 常见问题

#### 1. WiFi连接失败
- 检查WiFi名称和密码是否正确
- 确保ESP8266在WiFi信号范围内
- 检查WiFi是否为2.4GHz (ESP8266不支持5GHz)

#### 2. 继电器不响应
- 检查GPIO0连接是否正确
- 确认继电器模块电源是否正常
- 检查继电器模块是否支持3.3V控制信号

#### 3. 无法访问HTTP服务
- 确认ESP8266已连接到WiFi
- 检查防火墙设置
- 确认端口25555未被占用

#### 4. 继电器状态异常
- 检查继电器模块的COM、NO、NC连接
- 确认负载设备电源是否正常
- 检查继电器模块是否损坏

### 调试方法

#### 1. 查看串口输出
1. 连接ESP8266到电脑
2. 打开Arduino IDE的串口监视器
3. 设置波特率为115200
4. 观察连接和请求日志

#### 2. 测试继电器
```cpp
// 在setup()中添加测试代码
void setup() {
  pinMode(0, OUTPUT);
  
  // 测试继电器
  digitalWrite(0, LOW);   // 开启
  delay(1000);
  digitalWrite(0, HIGH);  // 关闭
  delay(1000);
  
  // 继续原有代码...
}
```

## 安全注意事项

### 电气安全
- ⚠️ **高压警告**: 继电器可能控制高压设备，请确保安全
- 🔌 使用合适的电源适配器
- 🛡️ 考虑添加保险丝保护
- 🔒 确保所有连接牢固

### 网络安全
- 🔐 在生产环境中添加身份验证
- 🌐 考虑使用HTTPS
- 🚫 限制网络访问范围
- 📝 记录操作日志

## 扩展功能

### 可能的改进
1. **添加身份验证**: 使用API密钥或用户名密码
2. **状态持久化**: 保存继电器状态到EEPROM
3. **定时控制**: 添加定时开关功能
4. **多继电器支持**: 扩展支持多个继电器
5. **Web界面**: 添加简单的Web控制界面
6. **MQTT支持**: 集成MQTT协议
7. **传感器集成**: 添加温湿度等传感器

### 代码示例

#### 添加EEPROM状态保存
```cpp
#include <EEPROM.h>

void saveState(bool state) {
  EEPROM.write(0, state ? 1 : 0);
  EEPROM.commit();
}

bool loadState() {
  return EEPROM.read(0) == 1;
}
```

#### 添加LED状态指示
```cpp
const int LED_PIN = 2;  // 板载LED

void setup() {
  pinMode(LED_PIN, OUTPUT);
  // ... 其他代码
}

void updateLED(bool relayState) {
  digitalWrite(LED_PIN, relayState ? LOW : HIGH);
}
```

## 许可证

本项目采用MIT许可证，详见LICENSE文件。

## 贡献

欢迎提交Issue和Pull Request来改进这个项目！

## 联系方式

如有问题或建议，请通过以下方式联系：
- 提交GitHub Issue
- 发送邮件至项目维护者 
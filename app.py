from flask import Flask, jsonify
import requests

app = Flask(__name__)
ESP_URL = "http://192.168.10.21:25555"  # ESP8266 的局域网地址

# 完整的 HTML GUI 页面
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>ESP8266 继电器控制</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            max-width: 600px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .container {
            background: white;
            border-radius: 10px;
            padding: 20px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        h1 {
            color: #333;
            text-align: center;
        }
        .status {
            text-align: center;
            font-size: 18px;
            margin: 20px 0;
            padding: 10px;
            border-radius: 5px;
        }
        .on { background: #d4edda; color: #155724; }
        .off { background: #f8d7da; color: #721c24; }
        .buttons {
            display: flex;
            justify-content: center;
            gap: 15px;
            margin: 30px 0;
        }
        button {
            padding: 12px 25px;
            font-size: 16px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            transition: all 0.3s;
        }
        #btn-on {
            background: #28a745;
            color: white;
        }
        #btn-off {
            background: #dc3545;
            color: white;
        }
        button:hover {
            opacity: 0.9;
            transform: translateY(-2px);
        }
        button:disabled {
            opacity: 0.6;
            cursor: not-allowed;
        }
        .connection-status {
            margin-top: 20px;
            padding: 10px;
            border-radius: 5px;
            text-align: center;
        }
        .connected { background: #d1ecf1; color: #0c5460; }
        .disconnected { background: #fff3cd; color: #856404; }
    </style>
</head>
<body>
    <div class="container">
        <h1>继电器远程控制</h1>
        
        <div id="status" class="status off">状态: 断开</div>
        
        <div class="buttons">
            <button id="btn-on" onclick="control('on')">开启继电器</button>
            <button id="btn-off" onclick="control('off')">关闭继电器</button>
        </div>
        
        <div id="connection" class="connection-status disconnected">
            ESP状态: 未连接
        </div>
    </div>

    <script>
        // 获取当前状态
        function updateStatus() {
            fetch('/status')
                .then(response => response.json())
                .then(data => {
                    const statusEl = document.getElementById('status');
                    const connEl = document.getElementById('connection');
                    
                    if (data.status === 'on') {
                        statusEl.textContent = '状态: 已开启';
                        statusEl.className = 'status on';
                    } else if (data.status === 'off') {
                        statusEl.textContent = '状态: 已关闭';
                        statusEl.className = 'status off';
                    }
                    
                    if (data.connected) {
                        connEl.textContent = 'ESP状态: 已连接';
                        connEl.className = 'connection-status connected';
                    } else {
                        connEl.textContent = 'ESP状态: 未连接 - ' + (data.error || '检查网络连接');
                        connEl.className = 'connection-status disconnected';
                    }
                })
                .catch(error => {
                    console.error('状态更新失败:', error);
                    document.getElementById('connection').textContent = 
                        'ESP状态: 连接错误 - ' + error.message;
                });
        }
        
        // 控制继电器
        function control(command) {
            const buttons = document.querySelectorAll('button');
            buttons.forEach(btn => btn.disabled = true);
            
            fetch(`/control/${command}`)
                .then(response => {
                    if (!response.ok) throw new Error(`HTTP错误 ${response.status}`);
                    return response.text();
                })
                .then(data => {
                    console.log(`控制成功: ${data}`);
                    updateStatus();
                })
                .catch(error => {
                    console.error('控制失败:', error);
                    alert(`控制失败: ${error.message}`);
                })
                .finally(() => {
                    buttons.forEach(btn => btn.disabled = false);
                });
        }
        
        // 页面加载时获取初始状态
        document.addEventListener('DOMContentLoaded', () => {
            updateStatus();
            // 每10秒自动更新状态
            setInterval(updateStatus, 10000);
        });
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    """显示控制页面"""
    return HTML_TEMPLATE  # 直接返回 HTML 字符串

@app.route('/control/<cmd>')
def control(cmd):
    """控制继电器"""
    try:
        response = requests.get(f"{ESP_URL}/{cmd}", timeout=2.0)
        return response.text, 200
    except requests.exceptions.RequestException as e:
        return f"控制失败: {str(e)}", 500

@app.route('/status')
def status():
    """获取继电器状态"""
    try:
        # 尝试获取状态
        response = requests.get(f"{ESP_URL}/status", timeout=2.0)
        
        # 解析状态
        if "ON" in response.text:
            return jsonify({"status": "on", "connected": True})
        elif "OFF" in response.text:
            return jsonify({"status": "off", "connected": True})
        else:
            return jsonify({"status": "unknown", "connected": True})
            
    except requests.exceptions.RequestException as e:
        return jsonify({
            "status": "unknown", 
            "connected": False,
            "error": str(e)
        })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=25556, debug=True)
from flask import Flask, jsonify, render_template_string, request, redirect, url_for, flash, session
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
import requests
import hashlib
import os
import json

app = Flask(__name__)
app.secret_key = os.urandom(24)  # 用于会话加密

# 初始化Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# 从配置文件加载设置
def load_config():
    try:
        with open('config.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        # 如果配置文件不存在，创建默认配置
        default_config = {
            "users": {
                "admin": {
                    "password": hashlib.sha256('admin123'.encode()).hexdigest(),
                    "name": "管理员"
                }
            },
            "esp_url": "http://192.168.10.21:25555"
        }
        with open('config.json', 'w', encoding='utf-8') as f:
            json.dump(default_config, f, indent=4, ensure_ascii=False)
        return default_config

config = load_config()
users = config['users']
ESP_URL = config['esp_url']

class User(UserMixin):
    def __init__(self, username):
        self.id = username
        self.username = username
        self.name = users.get(username, {}).get('name', username)

@login_manager.user_loader
def load_user(user_id):
    if user_id in users:
        return User(user_id)
    return None

# 登录页面HTML模板
LOGIN_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>登录 - ESP8266 继电器控制</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            max-width: 400px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .login-container {
            background: white;
            border-radius: 10px;
            padding: 30px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        h1 {
            color: #333;
            text-align: center;
            margin-bottom: 30px;
        }
        .form-group {
            margin-bottom: 20px;
        }
        label {
            display: block;
            margin-bottom: 5px;
            color: #555;
            font-weight: 500;
        }
        input[type="text"], input[type="password"] {
            width: 100%;
            padding: 12px;
            border: 1px solid #ddd;
            border-radius: 5px;
            font-size: 16px;
            box-sizing: border-box;
        }
        input[type="text"]:focus, input[type="password"]:focus {
            outline: none;
            border-color: #007bff;
            box-shadow: 0 0 0 2px rgba(0,123,255,0.25);
        }
        .btn-login {
            width: 100%;
            padding: 12px;
            background: #007bff;
            color: white;
            border: none;
            border-radius: 5px;
            font-size: 16px;
            cursor: pointer;
            transition: background 0.3s;
        }
        .btn-login:hover {
            background: #0056b3;
        }
        .error-message {
            color: #dc3545;
            text-align: center;
            margin-bottom: 20px;
            padding: 10px;
            background: #f8d7da;
            border-radius: 5px;
        }
        .success-message {
            color: #155724;
            text-align: center;
            margin-bottom: 20px;
            padding: 10px;
            background: #d4edda;
            border-radius: 5px;
        }
    </style>
</head>
<body>
    <div class="login-container">
        <h1>用户登录</h1>
        
        {% if error %}
        <div class="error-message">{{ error }}</div>
        {% endif %}
        
        {% if success %}
        <div class="success-message">{{ success }}</div>
        {% endif %}
        
        <form method="POST" action="{{ url_for('login') }}">
            <div class="form-group">
                <label for="username">用户名:</label>
                <input type="text" id="username" name="username" required>
            </div>
            
            <div class="form-group">
                <label for="password">密码:</label>
                <input type="password" id="password" name="password" required>
            </div>
            
            <button type="submit" class="btn-login">登录</button>
        </form>
    </div>
</body>
</html>
"""

# 完整的 HTML GUI 页面（添加了用户信息和登出按钮）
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
        .header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 20px;
            padding-bottom: 15px;
            border-bottom: 1px solid #eee;
        }
        .user-info {
            font-size: 14px;
            color: #666;
        }
        .logout-btn {
            padding: 8px 15px;
            background: #6c757d;
            color: white;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            text-decoration: none;
            font-size: 14px;
        }
        .logout-btn:hover {
            background: #5a6268;
        }
        h1 {
            color: #333;
            text-align: center;
            margin: 0;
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
        <div class="header">
            <h1>继电器远程控制</h1>
            <div class="user-info">
                欢迎, {{ current_user.name }}! 
                <a href="{{ url_for('logout') }}" class="logout-btn">登出</a>
            </div>
        </div>
        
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

@app.route('/login', methods=['GET', 'POST'])
def login():
    """登录页面"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if username in users:
            hashed_password = hashlib.sha256(password.encode()).hexdigest()
            if users[username]['password'] == hashed_password:
                user = User(username)
                login_user(user)
                return redirect(url_for('index'))
            else:
                return render_template_string(LOGIN_TEMPLATE, error='密码错误')
        else:
            return render_template_string(LOGIN_TEMPLATE, error='用户名不存在')
    
    return render_template_string(LOGIN_TEMPLATE)

@app.route('/logout')
@login_required
def logout():
    """登出"""
    logout_user()
    return redirect(url_for('login'))

@app.route('/')
@login_required
def index():
    """显示控制页面"""
    return render_template_string(HTML_TEMPLATE)

@app.route('/control/<cmd>')
@login_required
def control(cmd):
    """控制继电器"""
    try:
        response = requests.get(f"{ESP_URL}/{cmd}", timeout=2.0)
        return response.text, 200
    except requests.exceptions.RequestException as e:
        return f"控制失败: {str(e)}", 500

@app.route('/status')
@login_required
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
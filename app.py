from flask import Flask, request
import requests

ESP_IP = "192.168.10.21:25555"  # ESP-01S 的局域网 IP

app = Flask(__name__)

@app.route("/")
def index():
    return '''
    <h2>远程继电器控制</h2>
    <form action="/control" method="post">
        <button name="action" value="on">开</button>
        <button name="action" value="off">关</button>
    </form>
    '''

@app.route("/control", methods=["POST"])
def control():
    action = request.form["action"]
    try:
        requests.get(f"http://192.168.10.21:25555/{action}", timeout=2)
        return f"<h3>已执行 {action}</h3><a href='/'>返回</a>"
    except:
        return "<h3>ESP 无响应，检查局域网连接</h3><a href='/'>重试</a>"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=25556)
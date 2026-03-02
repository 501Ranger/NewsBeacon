import flask
from flask import Flask, request, jsonify, render_template
import config_manager
import config
from notifier import push_news
import collections
import sys
import threading
import sqlite3

app = Flask(__name__)

# Log buffer for the UI
LOG_BUFFER = collections.deque(maxlen=100)

class LogCapture:
    def __init__(self, original):
        self.original = original
    def write(self, s):
        if s.strip():
            LOG_BUFFER.append(s.strip())
        self.original.write(s)
    def flush(self):
        self.original.flush()

sys.stdout = LogCapture(sys.stdout)

# Pointer to the main task triggering function (set by main.py)
trigger_job_func = None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/config', methods=['GET'])
def get_config():
    data = config_manager.load_config()
    return jsonify(data)

@app.route('/api/config', methods=['POST'])
def save_config():
    new = request.json
    config_manager.save_config(new)
    config.reload() # Tell others to reload
    return jsonify({"status": "ok"})

@app.route('/api/status', methods=['GET'])
def get_status():
    # Count rows in sqlite
    total_rows = 0
    try:
        conn = sqlite3.connect(config.DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT count(*) FROM sent_news")
        total_rows = cursor.fetchone()[0]
        conn.close()
    except:
        pass
        
    return jsonify({
        "total_rows": total_rows,
        "last_logs": list(LOG_BUFFER)
    })

@app.route('/api/trigger', methods=['POST'])
def trigger_now():
    if trigger_job_func:
        # Run in separate thread so we don't block the UI
        threading.Thread(target=trigger_job_func).start()
        return jsonify({"status": "triggered"})
    return jsonify({"status": "error"}), 500

@app.route('/api/test', methods=['POST'])
def test_api():
    data = request.json
    gemini_key = data.get('GEMINI_API_KEY')
    xxtui_token = data.get('XXTUI_TOKEN')
    
    # If the UI sent "*******", use the current config instead
    if gemini_key == "********":
        gemini_key = config.GEMINI_API_KEY
    if xxtui_token == "********":
        xxtui_token = config.XXTUI_TOKEN
        
    messages = []
    success = True
    
    # Test XXTUI
    if xxtui_token:
        import requests
        url = f"https://www.xxtui.com/xxtui/{xxtui_token}"
        try:
            res = requests.post(url, json={"title": "测试推送", "content": "这是一条来自 API 测试的推送"}, timeout=5)
            if res.status_code == 200 and res.json().get("code") == 0:
                messages.append("xxtui 推送成功")
            else:
                success = False
                messages.append(f"xxtui 测试失败: {res.text}")
        except Exception as e:
            success = False
            messages.append(f"xxtui 请求异常: {str(e)}")
    else:
        success = False
        messages.append("xxtui Token 为空")
        
    # Test Gemini
    if gemini_key:
        try:
            import google.generativeai as genai
            genai.configure(api_key=gemini_key)
            model = genai.GenerativeModel("gemini-2.5-flash")
            response = model.generate_content("Reply with exactly 'OK'")
            if "OK" in response.text.upper():
                messages.append("Gemini API 测试成功")
            else:
                success = False
                messages.append("Gemini API 返回异常")
        except Exception as e:
            success = False
            messages.append(f"Gemini API 异常: {str(e)}")
    else:
        success = False
        messages.append("Gemini API Key 为空")
        
    return jsonify({
        "status": "success" if success else "error",
        "message": " | ".join(messages)
    })

def run_gui(port=8080):
    print(f"Web GUI server starting at: http://localhost:{port}")
    app.run(host='0.0.0.0', port=port, debug=False, use_reloader=False)

if __name__ == "__main__":
    run_gui()

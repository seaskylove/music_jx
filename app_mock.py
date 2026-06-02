#!/usr/bin/env python3
"""
Mock 模式的 Flask 应用
用于本地测试，不访问真实 API
"""

from flask import Flask, request, jsonify, render_template
import json

app = Flask(__name__)

# 从我们生成的 mock 响应文件中加载数据
with open("mock_responses.json", "r", encoding="utf-8") as f:
    MOCK_RESPONSES = json.load(f)


def detect_platform(url):
    """根据 URL 检测平台"""
    if "kuwo.cn" in url:
        return "kuwo"
    elif "163.com" in url or "music.163.com" in url:
        return "netease"
    elif "douyin.com" in url or "qishui.douyin.com" in url:
        return "qishui"
    return None


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/parse', methods=['GET', 'POST'])
def parse_music():
    """统一解析接口（Mock 模式）"""
    if request.method == 'GET':
        url = request.args.get('url', '')
    else:
        url = request.form.get('url', '')
    
    if not url:
        return jsonify({
            "code": 400,
            "msg": "缺少 url 参数",
            "data": None
        })
    
    platform = detect_platform(url)
    
    if not platform:
        return jsonify({
            "code": 400,
            "msg": "不支持的链接",
            "data": None
        })
    
    # 返回对应的 mock 数据
    response = MOCK_RESPONSES.get(platform, {
        "code": 404,
        "msg": "未找到该平台的 mock 数据",
        "data": None
    })
    
    return jsonify(response)


@app.route('/api/netease', methods=['GET', 'POST'])
def netease_endpoint():
    """网易云音乐接口（Mock 模式）"""
    return jsonify(MOCK_RESPONSES['netease'])


@app.route('/api/kuwo', methods=['GET', 'POST'])
def kuwo_endpoint():
    """酷我音乐接口（Mock 模式）"""
    return jsonify(MOCK_RESPONSES['kuwo'])


@app.route('/api/qishui', methods=['GET', 'POST'])
def qishui_endpoint():
    """汽水音乐接口（Mock 模式）"""
    return jsonify(MOCK_RESPONSES['qishui'])


@app.route('/test')
def test_page():
    """简单的测试页面"""
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Mock 测试页面</title>
        <style>
            body { font-family: Arial, sans-serif; max-width: 800px; margin: 50px auto; padding: 20px; }
            h1 { color: #333; }
            .test-section { margin: 20px 0; padding: 20px; border: 1px solid #eee; border-radius: 8px; }
            button { padding: 10px 20px; background: #667eea; color: white; border: none; border-radius: 4px; cursor: pointer; margin: 5px; }
            button:hover { background: #5a6fd6; }
            pre { background: #f5f5f5; padding: 15px; border-radius: 4px; overflow-x: auto; }
        </style>
    </head>
    <body>
        <h1>🎵 音乐解析 Mock 测试</h1>
        
        <div class="test-section">
            <h2>测试接口</h2>
            <button onclick="testApi('kuwo')">测试酷我音乐</button>
            <button onclick="testApi('netease')">测试网易云音乐</button>
            <button onclick="testApi('qishui')">测试汽水音乐</button>
        </div>
        
        <div class="test-section">
            <h2>测试统一解析</h2>
            <input type="text" id="testUrl" placeholder="输入音乐链接" style="width: 70%; padding: 10px; margin-right: 10px;">
            <button onclick="testParse()">解析</button>
        </div>
        
        <div class="test-section">
            <h2>响应结果</h2>
            <pre id="result">点击上方按钮测试...</pre>
        </div>
        
        <script>
            function testApi(platform) {
                fetch('/api/' + platform)
                    .then(response => response.json())
                    .then(data => {
                        document.getElementById('result').textContent = JSON.stringify(data, null, 2);
                    });
            }
            
            function testParse() {
                const url = document.getElementById('testUrl').value;
                fetch('/api/parse?url=' + encodeURIComponent(url))
                    .then(response => response.json())
                    .then(data => {
                        document.getElementById('result').textContent = JSON.stringify(data, null, 2);
                    });
            }
        </script>
    </body>
    </html>
    """


if __name__ == '__main__':
    print("🎵 音乐解析 Mock 服务已启动！")
    print("="*50)
    print("访问地址: http://localhost:5001")
    print("测试页面: http://localhost:5001/test")
    print("="*50)
    app.run(host='0.0.0.0', port=5001, debug=True)

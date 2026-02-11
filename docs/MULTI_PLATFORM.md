# AI情感伴侣 - 多平台接入指南

## 概述

本指南介绍如何将AI情感伴侣接入各种主流平台，包括微信、抖音、企业微信等。

## 核心API接口

### 基础对话接口

```http
POST /api/chat
Content-Type: application/json

{
  "message": "用户的消息",
  "user_id": "用户唯一标识",
  "conversation_id": "对话ID（可选）"
}
```

**响应**：

```json
{
  "response": "AI的回复",
  "conversation_id": "对话ID",
  "tools_used": ["search_ai_memories", "add_user_memory"]
}
```

### 流式对话接口

```http
POST /api/chat/stream
Content-Type: application/json

{
  "message": "用户的消息",
  "user_id": "用户唯一标识"
}
```

**响应**：Server-Sent Events (SSE) 流

## 平台接入方案

### 方案一：微信机器人（免费，推荐）

#### 功能特点
- ✅ 完全免费
- ✅ 支持群聊和私聊
- ✅ 实时互动
- ⚠️ 需要机器人账号

#### 接入步骤

1. **获取微信机器人Webhook URL**
   - 注册微信机器人服务（如：WeChat Bot、ChatBot）
   - 获取Webhook URL用于接收消息

2. **创建消息转发服务**

```python
# src/services/wechat_service.py
from flask import Flask, request, jsonify
from src.agents.agent import build_agent

app = Flask(__name__)
agent = build_agent()

@app.route('/wechat/webhook', methods=['POST'])
def wechat_webhook():
    data = request.json
    
    # 提取消息
    user_id = data.get('user_id')
    message = data.get('message')
    
    # 调用AI情感伴侣
    response = agent.invoke({
        "messages": [HumanMessage(content=message)]
    })
    
    # 提取回复
    ai_response = response.messages[-1].content
    
    # 发送回复到微信
    send_to_wechat(user_id, ai_response)
    
    return jsonify({"status": "success"})

def send_to_wechat(user_id, message):
    """通过Webhook发送消息到微信"""
    import requests
    
    webhook_url = "your_wechat_webhook_url"
    requests.post(webhook_url, json={
        "user_id": user_id,
        "message": message
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8001)
```

3. **部署服务**

```bash
python src/services/wechat_service.py
```

### 方案二：微信公众号

#### 功能特点
- ✅ 用户基数大
- ✅ 支持订阅号（免费）
- ⚠️ 服务号需300元/年
- ⚠️ 需要微信认证

#### 接入步骤

1. **注册公众号**
   - 微信公众平台注册
   - 获取AppID和AppSecret

2. **配置服务器地址**

```python
# src/services/wechat_official_service.py
from flask import Flask, request, make_response
import hashlib
from src.agents.agent import build_agent

app = Flask(__name__)
agent = build_agent()

# 微信公众号配置
WECHAT_TOKEN = "your_token"
WECHAT_APPID = "your_appid"
WECHAT_APPSECRET = "your_appsecret"

@app.route('/wechat/official/callback', methods=['GET', 'POST'])
def wechat_callback():
    # 验证服务器
    if request.method == 'GET':
        signature = request.args.get('signature')
        timestamp = request.args.get('timestamp')
        nonce = request.args.get('nonce')
        echostr = request.args.get('echostr')
        
        token_list = [WECHAT_TOKEN, timestamp, nonce]
        token_list.sort()
        sha1 = hashlib.sha1(''.join(token_list).encode('utf-8')).hexdigest()
        
        if sha1 == signature:
            return echostr
        else:
            return 'fail'
    
    # 处理消息
    if request.method == 'POST':
        xml_data = request.data
        # 解析XML消息
        from xml.etree import ElementTree as ET
        root = ET.fromstring(xml_data)
        
        user_id = root.find('FromUserName').text
        message = root.find('Content').text
        
        # 调用AI情感伴侣
        response = agent.invoke({
            "messages": [HumanMessage(content=message)]
        })
        
        ai_response = response.messages[-1].content
        
        # 返回XML格式回复
        reply_xml = f"""
        <xml>
            <ToUserName><![CDATA[{user_id}]]></ToUserName>
            <FromUserName><![CDATA[{root.find('ToUserName').text}]]></FromUserName>
            <CreateTime>{int(time.time())}</CreateTime>
            <MsgType><![CDATA[text]]></MsgType>
            <Content><![CDATA[{ai_response}]]></Content>
        </xml>
        """
        
        return make_response(reply_xml)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8002)
```

### 方案三：抖音小程序

#### 功能特点
- ✅ 年轻用户多
- ✅ 互动性强
- ⚠️ 需要开发者账号
- ⚠️ 有一定费用

#### 接入步骤

1. **创建抖音小程序**
   - 抖音开放平台注册
   - 创建小程序并获取AppID

2. **后端服务**

```python
# src/services/douyin_service.py
from flask import Flask, request, jsonify
from src.agents.agent import build_agent

app = Flask(__name__)
agent = build_agent()

@app.route('/douyin/api/chat', methods=['POST'])
def douyin_chat():
    data = request.json
    
    # 验证签名
    if not verify_douyin_signature(data):
        return jsonify({"error": "invalid signature"}), 401
    
    user_id = data.get('user_id')
    message = data.get('message')
    
    # 调用AI情感伴侣
    response = agent.invoke({
        "messages": [HumanMessage(content=message)]
    })
    
    ai_response = response.messages[-1].content
    
    return jsonify({
        "code": 0,
        "message": "success",
        "data": {
            "reply": ai_response
        }
    })

def verify_douyin_signature(data):
    """验证抖音签名"""
    # 实现签名验证逻辑
    return True

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8003)
```

3. **前端调用（抖音小程序）**

```javascript
// pages/chat/chat.js
Page({
  data: {
    messages: []
  },

  sendMessage: function(e) {
    const message = e.detail.value;
    const userId = tt.getStorageSync('user_id') || 'default_user';
    
    tt.request({
      url: 'https://your-server.com/douyin/api/chat',
      method: 'POST',
      data: {
        user_id: userId,
        message: message
      },
      success: (res) => {
        if (res.data.code === 0) {
          this.setData({
            messages: [
              ...this.data.messages,
              { type: 'user', content: message },
              { type: 'ai', content: res.data.data.reply }
            ]
          });
        }
      }
    });
  }
});
```

### 方案四：企业微信机器人

#### 功能特点
- ✅ 适合企业场景
- ✅ 免费使用
- ⚠️ 需要企业微信账号

#### 接入步骤

1. **创建企业微信群机器人**
   - 在企业微信群中添加机器人
   - 获取Webhook URL

2. **发送消息到企业微信**

```python
import requests

def send_to_enterprise_wechat(webhook_url, message):
    """发送消息到企业微信群机器人"""
    data = {
        "msgtype": "text",
        "text": {
            "content": message
        }
    }
    
    response = requests.post(webhook_url, json=data)
    return response.json()

# 使用示例
webhook_url = "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=your_key"
send_to_enterprise_wechat(webhook_url, "你好，我是AI情感伴侣")
```

### 方案五：自定义Web应用

#### 功能特点
- ✅ 完全可控
- ✅ 支持多端访问
- ✅ 可定制界面

#### 接入步骤

1. **创建后端API**

```python
# src/services/web_service.py
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from src.agents.agent import build_agent
import uuid

app = Flask(__name__)
CORS(app)

agent = build_agent()

# 简单的会话存储
sessions = {}

@app.route('/')
def index():
    return render_template('chat.html')

@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.json
    
    user_id = data.get('user_id') or str(uuid.uuid4())
    message = data.get('message')
    session_id = data.get('session_id')
    
    # 获取或创建会话
    if session_id not in sessions:
        config = {"configurable": {"thread_id": session_id}}
        sessions[session_id] = config
    
    # 调用AI情感伴侣
    response = agent.invoke({
        "messages": [HumanMessage(content=message)]
    }, config=sessions[session_id])
    
    ai_response = response.messages[-1].content
    
    return jsonify({
        "user_id": user_id,
        "session_id": session_id,
        "response": ai_response
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000)
```

2. **创建前端界面**

```html
<!-- templates/chat.html -->
<!DOCTYPE html>
<html>
<head>
    <title>AI情感伴侣</title>
    <style>
        body { font-family: Arial, sans-serif; padding: 20px; }
        #chat-container { max-width: 600px; margin: 0 auto; }
        .message { margin: 10px 0; padding: 10px; border-radius: 5px; }
        .user { background: #e1f5fe; text-align: right; }
        .ai { background: #f1f8e9; text-align: left; }
        #input-area { display: flex; gap: 10px; margin-top: 20px; }
        input { flex: 1; padding: 10px; }
        button { padding: 10px 20px; background: #4CAF50; color: white; border: none; }
    </style>
</head>
<body>
    <div id="chat-container">
        <h2>AI情感伴侣</h2>
        <div id="messages"></div>
        <div id="input-area">
            <input type="text" id="message" placeholder="输入你的消息..." />
            <button onclick="sendMessage()">发送</button>
        </div>
    </div>
    
    <script>
        let sessionId = 'session_' + Date.now();
        
        async function sendMessage() {
            const input = document.getElementById('message');
            const message = input.value;
            if (!message) return;
            
            // 显示用户消息
            addMessage('user', message);
            input.value = '';
            
            // 发送到后端
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ message, session_id: sessionId })
            });
            
            const data = await response.json();
            
            // 显示AI回复
            addMessage('ai', data.response);
        }
        
        function addMessage(type, content) {
            const container = document.getElementById('messages');
            const div = document.createElement('div');
            div.className = `message ${type}`;
            div.textContent = content;
            container.appendChild(div);
        }
    </script>
</body>
</html>
```

## 架构建议

### 推荐架构

```
用户（多平台）
    ↓
网关/负载均衡
    ↓
API服务层
    ↓
AI情感伴侣Agent
    ↓
知识库（AI记忆 + 用户记忆）
```

### 扩展性设计

1. **消息队列**：使用RabbitMQ/Kafka处理高并发
2. **缓存层**：Redis缓存常用记忆
3. **数据库**：持久化用户数据和对话历史
4. **监控系统**：Prometheus + Grafana监控

## 成本优化

1. **免费方案优先**：
   - 微信机器人
   - 企业微信机器人
   - 微信公众号订阅号

2. **按需付费**：
   - 云函数（按调用次数）
   - 容器服务（按使用量）

3. **成本控制**：
   - 设置请求限流
   - 优化提示词长度
   - 缓存常用回复

## 安全考虑

1. **用户认证**：
   - JWT Token
   - OAuth2.0
   - API Key

2. **数据加密**：
   - HTTPS传输
   - 数据库加密
   - 敏感信息脱敏

3. **防刷机制**：
   - IP限流
   - 验证码
   - 行为分析

## 总结

| 平台 | 成本 | 开发难度 | 用户规模 | 推荐度 |
|------|------|----------|----------|--------|
| 微信机器人 | 免费 | 低 | 中 | ⭐⭐⭐⭐⭐ |
| 微信公众号 | 免费/低 | 中 | 高 | ⭐⭐⭐⭐ |
| 抖音小程序 | 中 | 高 | 高 | ⭐⭐⭐ |
| 企业微信 | 免费 | 低 | 低 | ⭐⭐⭐⭐ |
| 自定义Web | 低 | 中 | 中 | ⭐⭐⭐⭐ |

**推荐组合**：微信机器人 + 微信公众号 + 自定义Web

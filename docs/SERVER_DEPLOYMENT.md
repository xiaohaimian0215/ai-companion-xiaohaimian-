# 云服务器部署详细指南

本指南提供两种部署方式，任选一种即可。

## 方式一：自动部署（推荐，最简单）

### 前置要求
- 一台云服务器（阿里云、腾讯云、华为云等）
- 服务器已安装Linux系统（Ubuntu/Debian推荐）
- 服务器的IP地址和登录权限

### 部署步骤

#### 1. 连接服务器

使用SSH连接到您的服务器：

```bash
ssh root@your_server_ip
```

#### 2. 创建项目目录

```bash
# 创建项目目录
mkdir -p ~/ai-companion
cd ~/ai-companion

# 上传项目文件
# 方式A：使用git（如果项目在GitHub）
git clone https://github.com/your-username/ai-companion.git .

# 方式B：使用scp从本地上传
# 在您的本地电脑执行：
scp -r /path/to/your/project/* root@your_server_ip:~/ai-companion/
```

#### 3. 运行自动部署脚本

```bash
# 给脚本添加执行权限
chmod +x scripts/deploy_to_server.sh

# 运行部署脚本
bash scripts/deploy_to_server.sh
```

部署脚本会自动完成：
- ✅ 检查Python环境
- ✅ 安装项目依赖
- ✅ 配置环境变量
- ✅ 初始化AI记忆
- ✅ 安装PM2
- ✅ 启动应用
- ✅ 配置开机自启

#### 4. 配置环境变量

部署脚本运行时会提示您输入：
- **API Key**：您的COZE API密钥
- **Base URL**：模型服务的基础URL

或者您可以直接编辑 `.env` 文件：

```bash
nano .env
```

填写以下内容：
```env
COZE_WORKLOAD_IDENTITY_API_KEY=your_api_key_here
COZE_INTEGRATION_MODEL_BASE_URL=https://your-base-url.com
COZE_WORKSPACE_PATH=/root/ai-companion
```

按 `Ctrl+X`，然后 `Y`，再按 `Enter` 保存退出。

#### 5. 完成PM2开机自启

部署脚本最后会提示执行以下命令：

```bash
pm2 save
```

#### 6. 验证部署

```bash
# 查看应用状态
pm2 status

# 查看日志
pm2 logs ai-companion

# 测试运行
python3 tests/test_ai_companion.py
```

#### 7. 配置防火墙（可选）

如果您的服务器开启了防火墙，需要开放端口：

```bash
# 如果使用ufw防火墙
sudo ufw allow 8000
sudo ufw reload

# 如果使用firewalld
sudo firewall-cmd --permanent --add-port=8000/tcp
sudo firewall-cmd --reload
```

---

## 方式二：手动部署

如果您想了解每个步骤，可以使用手动部署：

### 步骤1：安装Python和pip

```bash
# Ubuntu/Debian系统
sudo apt update
sudo apt install -y python3 python3-pip

# CentOS/RHEL系统
sudo yum install -y python3 python3-pip
```

### 步骤2：上传项目文件

```bash
# 在您的本地电脑，使用scp上传
scp -r /path/to/project/* root@your_server_ip:/root/ai-companion/

# 或者使用rsync
rsync -avz /path/to/project/ root@your_server_ip:/root/ai-companion/
```

### 步骤3：安装项目依赖

```bash
cd /root/ai-companion
pip3 install -r requirements.txt
```

### 步骤4：配置环境变量

```bash
nano .env
```

添加以下内容：
```env
COZE_WORKLOAD_IDENTITY_API_KEY=your_api_key_here
COZE_INTEGRATION_MODEL_BASE_URL=https://your-base-url.com
COZE_WORKSPACE_PATH=/root/ai-companion
```

保存后，加载环境变量：
```bash
source .env
```

### 步骤5：初始化AI记忆

```bash
python3 scripts/init_ai_memories.py
```

### 步骤6：测试运行

```bash
# 测试AI伴侣功能
python3 tests/test_ai_companion.py

# 如果测试通过，启动应用
python3 src/main.py
```

### 步骤7：使用PM2管理进程（推荐）

安装PM2：
```bash
# 安装Node.js（如果未安装）
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt install -y nodejs

# 安装PM2
sudo npm install -g pm2
```

创建启动脚本：
```bash
cat > start.sh << 'EOF'
#!/bin/bash
export $(grep -v '^#' .env | xargs)
python3 src/main.py
EOF

chmod +x start.sh
```

启动应用：
```bash
pm2 start start.sh --name ai-companion
pm2 save
pm2 startup
```

---

## 常用管理命令

部署完成后，使用以下命令管理应用：

```bash
# 查看应用状态
pm2 status

# 查看实时日志
pm2 logs ai-companion

# 查看最近的日志
pm2 logs ai-companion --lines 50

# 重启应用
pm2 restart ai-companion

# 停止应用
pm2 stop ai-companion

# 删除应用
pm2 delete ai-companion

# 监控资源使用
pm2 monit
```

---

## 验证部署是否成功

### 1. 检查进程状态

```bash
pm2 status
```

应该看到类似这样的输出：
```
┌────┬───────────────┬──────┬──────────┬─────┬─────────┬────────┐
│ id │ name          │ mode │ status   │ cpu  │ memory  │ uptime │
├────┼───────────────┼──────┼──────────┼─────┼─────────┼────────┤
│ 0  │ ai-companion  │ fork │ online   │ 0%   │ 150MB   │ 10s    │
└────┴───────────────┴──────┴──────────┴─────┴─────────┴────────┘
```

### 2. 查看日志

```bash
pm2 logs ai-companion
```

如果没有错误信息，说明部署成功。

### 3. 运行测试

```bash
python3 tests/test_ai_companion.py
```

测试通过，说明一切正常！

---

## 访问AI情感伴侣

### 创建HTTP接口（可选）

如果您希望通过HTTP API访问AI伴侣，可以创建一个简单的Web服务：

```bash
# 创建HTTP服务文件
cat > src/http_server.py << 'EOF'
from flask import Flask, request, jsonify
from flask_cors import CORS
from src.agents.agent import build_agent
import json

app = Flask(__name__)
CORS(app)

# 全局Agent实例
agent = None

def get_agent():
    global agent
    if agent is None:
        agent = build_agent()
    return agent

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "ok", "service": "AI情感伴侣"})

@app.route('/api/chat', methods=['POST'])
def chat():
    try:
        data = request.json
        message = data.get('message', '')
        user_id = data.get('user_id', 'default_user')
        
        # 调用Agent
        agent_instance = get_agent()
        response = agent_instance.invoke({
            "messages": [{"role": "user", "content": message}]
        })
        
        # 提取回复
        ai_response = response['messages'][-1]['content']
        
        return jsonify({
            "code": 0,
            "message": "success",
            "data": {
                "user_id": user_id,
                "response": ai_response
            }
        })
        
    except Exception as e:
        return jsonify({
            "code": -1,
            "message": str(e),
            "data": None
        }), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000, debug=False)
EOF

# 安装Flask
pip3 install flask flask-cors

# 重启PM2应用
pm2 restart ai-companion
```

### 测试HTTP接口

```bash
# 测试健康检查
curl http://localhost:8000/health

# 测试对话
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "你好", "user_id": "test"}'
```

---

## 域名配置（可选）

如果您有域名，可以配置域名访问：

### 1. 使用Nginx反向代理

```bash
# 安装Nginx
sudo apt install -y nginx

# 创建配置文件
sudo nano /etc/nginx/sites-available/ai-companion
```

添加以下配置：
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

```bash
# 启用配置
sudo ln -s /etc/nginx/sites-available/ai-companion /etc/nginx/sites-enabled/

# 测试配置
sudo nginx -t

# 重启Nginx
sudo systemctl restart nginx
```

### 2. 配置SSL证书（HTTPS）

```bash
# 安装Certbot
sudo apt install -y certbot python3-certbot-nginx

# 获取SSL证书
sudo certbot --nginx -d your-domain.com
```

---

## 故障排查

### 问题1：应用启动失败

```bash
# 查看详细错误日志
pm2 logs ai-companion --err

# 检查Python版本
python3 --version

# 检查依赖是否安装
pip3 list
```

### 问题2：环境变量未生效

```bash
# 检查.env文件
cat .env

# 手动加载环境变量
source .env

# 重启应用
pm2 restart ai-companion
```

### 问题3：端口被占用

```bash
# 查看端口占用
netstat -tuln | grep 8000

# 更改端口（在src/main.py中修改）
```

### 问题4：内存不足

```bash
# 查看内存使用
free -h

# 查看PM2内存占用
pm2 monit

# 如果内存不足，可以考虑：
# 1. 升级服务器配置
# 2. 减少MAX_MESSAGES数量
# 3. 使用更轻量的模型
```

---

## 性能优化建议

1. **使用更快的存储**：SSD比HDD快10倍以上
2. **增加内存**：至少2GB，推荐4GB以上
3. **使用CDN**：如果提供静态资源
4. **启用缓存**：使用Redis缓存常用回复
5. **负载均衡**：多台服务器+Nginx负载均衡

---

## 监控与告警

### 使用PM2 Plus（免费）

```bash
# 注册PM2 Plus账号
pm2 link <your-secret-key> <your-public-key>

# 查看监控
pm2 web
```

### 简单监控脚本

```bash
cat > monitor.sh << 'EOF'
#!/bin/bash
while true; do
    pm2 status ai-companion
    sleep 60
done
EOF
```

---

## 备份策略

定期备份重要数据：

```bash
# 备份脚本
cat > backup.sh << 'EOF'
#!/bin/bash
BACKUP_DIR="/root/backups"
DATE=$(date +%Y%m%d_%H%M%S)

mkdir -p $BACKUP_DIR

# 备份代码
tar -czf $BACKUP_DIR/ai-companion_$DATE.tar.gz /root/ai-companion

# 备份环境变量
cp /root/ai-companion/.env $BACKUP_DIR/env_$DATE

# 删除30天前的备份
find $BACKUP_DIR -name "*.tar.gz" -mtime +30 -delete
find $BACKUP_DIR -name "env_*" -mtime +30 -delete

echo "备份完成: $BACKUP_DIR/ai-companion_$DATE.tar.gz"
EOF

chmod +x backup.sh

# 添加到定时任务（每天凌晨2点备份）
crontab -e
# 添加：0 2 * * * /root/ai-companion/backup.sh
```

---

## 完成！

现在您的AI情感伴侣已经成功部署到云服务器了！

🎉 **恭喜！您可以在任何地方通过HTTP API访问您的AI情感伴侣！**

---

## 需要帮助？

如果遇到问题，请检查：
1. PM2日志：`pm2 logs ai-companion`
2. 系统日志：`journalctl -xe`
3. Python版本：`python3 --version`
4. 依赖安装：`pip3 list`

祝您使用愉快！❤️

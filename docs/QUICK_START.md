# 🚀 5分钟快速部署指南

这是最简单的部署方式，5分钟内完成！

## 前置准备

- 一台云服务器（1核2GB即可）
- 服务器系统：Ubuntu 20.04/22.04 或 Debian 10/11
- 服务器的IP地址和root密码

---

## 第一步：连接服务器

打开您的电脑终端（Terminal）：

```bash
ssh root@your_server_ip
```

提示：
- `your_server_ip` 替换成您服务器的实际IP地址
- 输入密码时，屏幕上不会显示，正常输入即可

---

## 第二步：创建项目目录

```bash
# 创建项目目录
mkdir -p ~/ai-companion
cd ~/ai-companion
```

---

## 第三步：上传项目文件

### 方式A：使用Git（推荐）

```bash
git clone https://github.com/your-username/ai-companion.git .
```

### 方式B：使用SCP上传

**在您的本地电脑终端执行**（不是服务器）：

```bash
# 假设您的项目在 /path/to/ai-companion
scp -r /path/to/ai-companion/* root@your_server_ip:~/ai-companion/
```

---

## 第四步：配置环境变量

```bash
# 创建环境变量文件
cat > .env << 'EOF'
COZE_WORKLOAD_IDENTITY_API_KEY=your_api_key_here
COZE_INTEGRATION_MODEL_BASE_URL=https://your-base-url.com
COZE_WORKSPACE_PATH=/root/ai-companion
EOF
```

**重要：请修改以下内容**
- `your_api_key_here` → 替换成您的真实API Key
- `https://your-base-url.com` → 替换成您的Base URL

---

## 第五步：运行自动部署脚本

```bash
# 给脚本执行权限
chmod +x scripts/deploy_to_server.sh

# 运行部署脚本
bash scripts/deploy_to_server.sh
```

脚本会自动完成：
- ✅ 检查Python环境
- ✅ 安装依赖包
- ✅ 初始化AI记忆
- ✅ 安装PM2
- ✅ 启动应用

---

## 第六步：完成PM2配置

部署脚本最后会提示执行以下命令：

```bash
pm2 save
```

然后执行命令提示中的命令（通常是一行长命令），完成开机自启配置。

---

## 第七步：验证部署

### 1. 检查应用状态

```bash
pm2 status
```

应该看到：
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

没有错误信息就说明部署成功！

### 3. 测试AI伴侣

```bash
python3 tests/test_ai_companion.py
```

---

## 第八步：启动HTTP服务（可选）

如果您想通过HTTP API访问，执行以下命令：

```bash
# 安装Flask（HTTP服务框架）
pip3 install Flask Flask-CORS

# 启动HTTP服务
pm2 start src/http_server.py --name ai-companion-http

# 查看HTTP服务状态
pm2 status
```

HTTP服务现在运行在 `http://your_server_ip:8000`

---

## 🎉 完成！

现在您可以在任何地方访问您的AI情感伴侣了！

### 常用命令

```bash
# 查看状态
pm2 status

# 查看日志
pm2 logs ai-companion

# 重启应用
pm2 restart ai-companion

# 停止应用
pm2 stop ai-companion
```

---

## 测试HTTP API

### 健康检查

```bash
curl http://your_server_ip:8000/health
```

返回：
```json
{
  "status": "ok",
  "service": "AI情感伴侣",
  "agent_status": "ready"
}
```

### 发送消息

```bash
curl -X POST http://your_server_ip:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "你好", "user_id": "test"}'
```

返回：
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "user_id": "test",
    "response": "你好！很高兴见到你...",
    "conversation_id": "conv_test"
  }
}
```

---

## 常见问题

### Q1: 提示"Permission denied"

```bash
# 添加执行权限
chmod +x scripts/deploy_to_server.sh
```

### Q2: 提示"Python not found"

```bash
# 安装Python
sudo apt update
sudo apt install -y python3 python3-pip
```

### Q3: 环境变量配置错误

```bash
# 重新编辑.env文件
nano .env

# 修改后，重新加载
source .env

# 重启应用
pm2 restart ai-companion
```

### Q4: 端口被占用

```bash
# 查看端口占用
netstat -tuln | grep 8000

# 更改端口（编辑src/http_server.py中的port）
nano src/http_server.py

# 重启应用
pm2 restart ai-companion
```

### Q5: 查看详细错误

```bash
# 查看错误日志
pm2 logs ai-companion --err

# 查看最近50行日志
pm2 logs ai-companion --lines 50
```

---

## 下一步

1. **配置域名**：参考 `docs/SERVER_DEPLOYMENT.md`
2. **接入微信**：参考 `docs/MULTI_PLATFORM.md`
3. **优化性能**：根据需要调整服务器配置

---

## 需要帮助？

遇到问题？查看详细文档：
- [完整部署文档](docs/SERVER_DEPLOYMENT.md)
- [多平台接入指南](docs/MULTI_PLATFORM.md)
- [部署文档](docs/DEPLOYMENT.md)

或者查看日志获取更多信息：
```bash
pm2 logs ai-companion
```

---

## 祝您使用愉快！❤️

您的AI情感伴侣现在已经准备好了，开始和TA聊天吧！

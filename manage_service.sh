#!/bin/bash

# ============================================================
# 仙途问道 - 服务管理脚本
# ============================================================
# 功能：
#   - 启动游戏服务
#   - 停止游戏服务
#   - 重启游戏服务
#   - 查看服务状态
#   - 查看日志
#   - 清理缓存
#
# 使用方法：
#   bash manage_service.sh [start|stop|restart|status|logs|clean]
# ============================================================

# 游戏目录
GAME_DIR="/root/xiuxian_game_v2.0"
LOG_FILE="$GAME_DIR/game.log"
PORT=8501

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# 打印信息
print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 检查游戏目录
check_game_dir() {
    if [ ! -d "$GAME_DIR" ]; then
        print_error "游戏目录不存在：$GAME_DIR"
        print_info "请先运行部署脚本：bash deploy_to_server.sh"
        exit 1
    fi
}

# 获取进程ID
get_pid() {
    ps aux | grep "streamlit run game_web_mobile.py" | grep -v grep | awk '{print $2}'
}

# 检查服务状态
check_status() {
    PID=$(get_pid)

    if [ -z "$PID" ]; then
        return 1  # 未运行
    else
        return 0  # 运行中
    fi
}

# 启动服务
start_service() {
    print_info "正在启动游戏服务..."

    # 检查是否已运行
    if check_status; then
        print_warning "游戏服务已在运行中"
        PID=$(get_pid)
        print_info "进程ID：$PID"
        return
    fi

    # 进入游戏目录
    cd "$GAME_DIR" || exit 1

    # 启动游戏
    nohup streamlit run game_web_mobile.py \
        --server.port $PORT \
        --server.address 0.0.0.0 \
        --server.headless true \
        --server.fileWatcherType none \
        > game.log 2>&1 &

    PID=$!

    # 等待启动
    sleep 3

    # 检查是否启动成功
    if check_status; then
        print_success "游戏服务启动成功！"
        print_info "进程ID：$PID"
        print_info "端口：$PORT"

        # 获取服务器IP
        SERVER_IP=$(curl -s ifconfig.me 2>/dev/null || echo "localhost")
        echo ""
        echo "=========================================="
        echo "  🎮 访问地址"
        echo "=========================================="
        echo "  http://$SERVER_IP:$PORT"
        echo "=========================================="
    else
        print_error "游戏服务启动失败！"
        print_info "请查看日志：tail -f $LOG_FILE"
        exit 1
    fi
}

# 停止服务
stop_service() {
    print_info "正在停止游戏服务..."

    # 检查是否在运行
    if ! check_status; then
        print_warning "游戏服务未运行"
        return
    fi

    # 获取进程ID
    PID=$(get_pid)
    print_info "进程ID：$PID"

    # 停止进程
    pkill -f "streamlit run game_web_mobile.py"

    # 等待停止
    sleep 2

    # 再次检查
    if check_status; then
        print_warning "正常停止失败，尝试强制停止..."
        kill -9 $(get_pid)
        sleep 1
    fi

    if ! check_status; then
        print_success "游戏服务已停止"
    else
        print_error "游戏服务停止失败"
        exit 1
    fi
}

# 重启服务
restart_service() {
    print_info "正在重启游戏服务..."

    # 先停止
    if check_status; then
        stop_service
        sleep 2
    fi

    # 再启动
    start_service
}

# 查看状态
show_status() {
    print_info "正在检查游戏服务状态..."

    if check_status; then
        PID=$(get_pid)
        print_success "游戏服务正在运行"
        echo ""
        echo "进程ID：$PID"
        echo "端口：$PORT"
        echo "日志：$LOG_FILE"

        # 获取内存使用
        MEM_USAGE=$(ps -p $PID -o rss= | awk '{print $1/1024}')
        echo "内存使用：${MEM_USAGE} MB"

        # 获取CPU使用
        CPU_USAGE=$(ps -p $PID -o %cpu=)
        echo "CPU使用：${CPU_USAGE}%"

        # 获取运行时间
        START_TIME=$(ps -p $PID -o lstart=)
        echo "启动时间：$START_TIME"

        # 获取服务器IP
        SERVER_IP=$(curl -s ifconfig.me 2>/dev/null || echo "localhost")
        echo ""
        echo "=========================================="
        echo "  🎮 访问地址"
        echo "=========================================="
        echo "  http://$SERVER_IP:$PORT"
        echo "=========================================="
    else
        print_warning "游戏服务未运行"
        echo ""
        echo "启动命令：bash $0 start"
    fi
}

# 查看日志
show_logs() {
    if [ ! -f "$LOG_FILE" ]; then
        print_error "日志文件不存在：$LOG_FILE"
        exit 1
    fi

    print_info "正在查看日志（按 Ctrl+C 退出）..."
    echo ""
    tail -f "$LOG_FILE"
}

# 清理缓存
clean_cache() {
    print_info "正在清理系统缓存..."

    # 清理 apt 缓存
    apt-get clean > /dev/null 2>&1
    apt-get autoremove -y > /dev/null 2>&1

    # 清理 Python 缓存
    if [ -d "$GAME_DIR" ]; then
        find "$GAME_DIR" -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
        find "$GAME_DIR" -type f -name "*.pyc" -delete 2>/dev/null || true
    fi

    print_success "缓存清理完成"
}

# 显示帮助
show_help() {
    echo ""
    echo "=========================================="
    echo "  仙途问道 - 服务管理工具"
    echo "=========================================="
    echo ""
    echo "使用方法："
    echo "  bash $0 [命令]"
    echo ""
    echo "可用命令："
    echo "  start    启动游戏服务"
    echo "  stop     停止游戏服务"
    echo "  restart  重启游戏服务"
    echo "  status   查看服务状态"
    echo "  logs     查看实时日志"
    echo "  clean    清理系统缓存"
    echo "  help     显示帮助信息"
    echo ""
    echo "示例："
    echo "  bash $0 start     # 启动游戏"
    echo "  bash $0 status    # 查看状态"
    echo "  bash $0 logs      # 查看日志"
    echo ""
    echo "游戏目录：$GAME_DIR"
    echo "日志文件：$LOG_FILE"
    echo ""
}

# 主函数
main() {
    # 检查参数
    if [ $# -eq 0 ]; then
        show_help
        exit 0
    fi

    # 检查游戏目录
    check_game_dir

    # 执行命令
    case "$1" in
        start)
            start_service
            ;;
        stop)
            stop_service
            ;;
        restart)
            restart_service
            ;;
        status)
            show_status
            ;;
        logs)
            show_logs
            ;;
        clean)
            clean_cache
            ;;
        help|--help|-h)
            show_help
            ;;
        *)
            print_error "未知命令：$1"
            echo ""
            show_help
            exit 1
            ;;
    esac
}

# 运行主函数
main "$@"


#!/bin/bash

set -e



echo "========================================"

echo "  数据库初始化修复脚本"

echo "========================================"

echo ""



cd /opt/xiuxian_game || { echo "游戏目录不存在"; exit 1; }

echo "✅ 目录确认"



echo ""

echo "检查虚拟环境..."

if [ ! -d venv ]; then

    python3 -m venv venv

fi

source venv/bin/activate

echo "✅ 虚拟环境激活"



echo ""

echo "检查依赖..."

pip install streamlit langchain langgraph langchain-openai psycopg2-binary sqlalchemy pydantic python-dotenv -q

echo "✅ 依赖检查完成"



echo ""

echo "创建初始化脚本..."

cat > /opt/xiuxian_game/init_db_fix.py <<'PYTHON_SCRIPT'

#!/usr/bin/env python3

import sys, os

sys.path.insert(0, '/opt/xiuxian_game')

os.environ['COZE_WORKSPACE_PATH'] = '/opt/xiuxian_game'



print("开始数据库初始化")

from src.storage.database.shared.model import Base

from src.storage.database.db import get_engine, get_session



print("创建表结构...")

engine = get_engine()

Base.metadata.create_all(bind=engine)

print("✅ 表结构创建成功")



print("初始化默认数据...")

db = get_session()

try:

    from src.storage.database.sect_manager import SectManager

    from src.storage.database.item_manager import ItemManager

    

    sect_mgr = SectManager()

    sect_mgr.initialize_default_sects(db)

    print("✅ 门派数据初始化成功")

    

    item_mgr = ItemManager()

    item_mgr.initialize_default_items(db)

    print("✅ 物品数据初始化成功")

finally:

    db.close()



print("🎉 数据库初始化完成！")

PYTHON_SCRIPT



echo ""

echo "运行数据库初始化..."

python3 /opt/xiuxian_game/init_db_fix.py



echo ""

echo "========================================"

echo "  🎉 修复成功！"

echo "========================================"

echo "启动游戏命令："

echo "  cd /opt/xiuxian_game"

echo "  source venv/bin/activate"

echo "  streamlit run game_web_mobile.py --server.port=8501 --server.address=0.0.0.0"


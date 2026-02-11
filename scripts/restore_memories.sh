
#!/bin/bash

if [ "$1" == "-h" ]; then

    echo "用法: $0 [备份文件]"

    echo "示例: $0 user_memories_20260207_020000.sql.gz"

    ls -lh /root/backups/memories/*.sql.gz 2>/dev/null || echo "暂无备份"

    exit 0

fi

if [ -z "$1" ]; then

    echo "可用备份:"

    ls -lh /root/backups/memories/*.sql.gz

    exit 0

fi

BACKUP_FILE="/root/backups/memories/$1"

read -p "确认恢复 $BACKUP_FILE？(yes/no): " confirm

if [ "$confirm" == "yes" ]; then

    gunzip -c "$BACKUP_FILE" | PGPASSWORD=baixue123 psql -U baixue -d baixue_memory

    echo "恢复完成"

fi


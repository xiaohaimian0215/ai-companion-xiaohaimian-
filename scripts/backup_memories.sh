
#!/bin/bash



# 白雪 AI 记忆自动备份脚本

DB_NAME="baixue_memory"

DB_USER="baixue"

DB_PASSWORD="baixue123"

DB_HOST="localhost"

DB_PORT="5432"

BACKUP_DIR="/root/backups/memories"

DATE=$(date +%Y%m%d_%H%M%S)

RETENTION_DAYS=30



mkdir -p "$BACKUP_DIR"

LOG_FILE="/root/logs/backup.log"



echo "========================================" | tee -a "$LOG_FILE"

echo "备份开始时间: $(date '+%Y-%m-%d %H:%M:%S')" | tee -a "$LOG_FILE"



backup_table() {

    local table_name=$1

    local backup_file="$BACKUP_DIR/${table_name}_${DATE}.sql"

    echo "开始备份表: $table_name" | tee -a "$LOG_FILE"

    PGPASSWORD="$DB_PASSWORD" pg_dump -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" -t "$table_name" --no-owner --no-acl > "$backup_file" 2>> "$LOG_FILE"

    if [ $? -eq 0 ]; then

        gzip "$backup_file"

        echo "✓ 备份成功" | tee -a "$LOG_FILE"

    fi

}



backup_table "user_memories"

backup_table "ai_memories"



find "$BACKUP_DIR" -name "*.sql.gz" -mtime +$RETENTION_DAYS -type f -delete

echo "备份完成: $(date)" | tee -a "$LOG_FILE"


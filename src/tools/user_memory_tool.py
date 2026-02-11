
"""

用户记忆工具 - 用于存储和检索用户专属记忆

"""

from sqlalchemy import create_engine, text

from sqlalchemy.orm import sessionmaker

from typing import Optional

import os



from langchain.tools import tool

from langchain.tools import ToolRuntime

from coze_coding_utils.runtime_ctx.context import new_context



# 从环境变量获取数据库连接

DATABASE_URL = os.getenv('PGDATABASE_URL', 'postgresql://baixue:baixue123@localhost:5432/baixue_memory')



engine = create_engine(DATABASE_URL)

Session = sessionmaker(bind=engine)





@tool

def save_user_memory(user_id: str, content: str, memory_type: str = "general", runtime: ToolRuntime = None) -> str:

    """保存用户记忆到数据库

    

    Args:

        user_id: 用户唯一标识ID

        content: 记忆内容

        memory_type: 记忆类型 (general/preference/relationship)，默认为 general

    

    Returns:

        保存结果

    """

    ctx = runtime.context if runtime else new_context(method="save_user_memory")

    

    try:

        session = Session()

        result = session.execute(

            text("INSERT INTO user_memories (user_id, memory_content, memory_type) VALUES (:user_id, :content, :type)"),

            {"user_id": user_id, "content": content, "type": memory_type}

        )

        session.commit()

        session.close()

        return f"✓ 用户记忆保存成功: {content[:50]}..."

    except Exception as e:

        session.rollback()

        session.close()

        return f"✗ 保存失败: {str(e)}"





@tool

def get_user_memories(user_id: str, memory_type: Optional[str] = None, runtime: ToolRuntime = None) -> str:

    """获取用户的历史记忆

    

    Args:

        user_id: 用户唯一标识ID

        memory_type: 可选，筛选特定类型的记忆

    

    Returns:

        用户记忆列表

    """

    ctx = runtime.context if runtime else new_context(method="get_user_memories")

    

    try:

        session = Session()

        

        if memory_type:

            result = session.execute(

                text("SELECT memory_content, memory_type, created_at FROM user_memories WHERE user_id = :user_id AND memory_type = :type ORDER BY created_at DESC LIMIT 20"),

                {"user_id": user_id, "type": memory_type}

            )

        else:

            result = session.execute(

                text("SELECT memory_content, memory_type, created_at FROM user_memories WHERE user_id = :user_id ORDER BY created_at DESC LIMIT 20"),

                {"user_id": user_id}

            )

        

        memories = result.fetchall()

        session.close()

        

        if not memories:

            return "该用户暂无记忆记录"

        

        memory_list = []

        for mem in memories:

            memory_list.append(f"[{mem[2].strftime('%Y-%m-%d %H:%M')}] {mem[0]} (类型: {mem[1]})")

        

        return "用户记忆:\n" + "\n".join(memory_list)

        

    except Exception as e:

        session.close()

        return f"✗ 查询失败: {str(e)}"


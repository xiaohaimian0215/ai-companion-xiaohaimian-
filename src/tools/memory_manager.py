
"""

记忆管理工具 - AI情感伴侣专用



AI记忆: 使用Coze知识库SDK存储

用户记忆: 使用PostgreSQL数据库存储，实现持久化和多用户隔离

"""

import os

import json

from datetime import datetime

from typing import Optional

from sqlalchemy import create_engine, text

from sqlalchemy.orm import sessionmaker

from langchain.tools import tool, ToolRuntime

from coze_coding_utils.runtime_ctx.context import new_context



# ============================

# 用户记忆数据库配置

# ============================

DATABASE_URL = os.getenv('PGDATABASE_URL', 'postgresql://baixue:baixue123@localhost:5432/baixue_memory')

engine = create_engine(DATABASE_URL)

Session = sessionmaker(bind=engine)



# ============================

# AI记忆配置（Coze知识库）

# ============================

from coze_coding_dev_sdk import KnowledgeClient, KnowledgeDocument, DataSourceType, Config





@tool

def save_user_memory(user_id: str, content: str, memory_type: str = "general", runtime: ToolRuntime = None) -> str:

    """

    【用户记忆】保存用户的重要信息到数据库

    

    Args:

        user_id: 用户唯一标识ID

        content: 记忆内容

        memory_type: 记忆类型 (general: 通用, preference: 喜好, relationship: 关系, emotion: 情绪, thought: 想法)

    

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

def search_user_memories(user_id: str, query: str = "", top_k: int = 100, runtime: ToolRuntime = None) -> str:

    """

    【用户记忆】搜索用户的历史记忆，了解用户的背景和特点

    

    Args:

        user_id: 用户唯一标识ID

        query: 搜索关键词（可选）

        top_k: 返回的相关记忆数量，默认5条

    

    Returns:

        用户的相关记忆内容

    """

    ctx = runtime.context if runtime else new_context(method="search_user_memories")

    

    try:

        session = Session()

        

        # 构建SQL查询

        if query:

            # 有关键词时，搜索包含关键词的记忆

            result = session.execute(

                text("""

                    SELECT memory_content, memory_type, created_at 

                    FROM user_memories 

                    WHERE user_id = :user_id AND memory_content ILIKE :query 

                    ORDER BY created_at DESC 

                    LIMIT :limit

                """),

                {"user_id": user_id, "query": f"%{query}%", "limit": 100}

            )

        else:

            # 无关键词时，返回最近的记忆

            result = session.execute(

                text("""

                    SELECT memory_content, memory_type, created_at 

                    FROM user_memories 

                    WHERE user_id = :user_id 

                    ORDER BY created_at DESC 

                    LIMIT :limit

                """),

                {"user_id": user_id, "limit": 100}

            )

        

        memories = result.fetchall()

        session.close()

        

        if not memories:

            return f"暂无用户 {user_id} 的记忆"

        

        output = []

        for mem in memories:

            output.append(f"[{mem[1]}] {mem[2].strftime('%Y-%m-%d %H:%M')}")

            output.append(mem[0])

            output.append("---")

        

        return "\n".join(output)

        

    except Exception as e:

        return f"✗ 查询失败: {str(e)}"





@tool

def search_ai_memories(query: str, top_k: int = 5, runtime: ToolRuntime = None) -> str:

    """

    【AI记忆】搜索AI的生活经历记忆（从Coze知识库），用于理解自己的性格和背景

    

    Args:

        query: 搜索关键词或问题

        top_k: 返回的相关记忆数量，默认5条

    

    Returns:

        相关的AI记忆内容，按相关性排序

    """

    ctx = runtime.context if runtime else new_context(method="search_ai_memories")

    

    try:

        client = KnowledgeClient(config=Config(), ctx=ctx)

        

        response = client.search(

            query=query,

            table_names=["ai_memories"],

            top_k=top_k,

            min_score=0.1

        )

        

        if response.code != 0:

            return f"搜索AI记忆失败: {response.msg}"

        

        if not response.chunks:

            return f"没有找到与'{query}'相关的AI记忆"

        

        output = []

        for chunk in response.chunks:

            output.append(chunk.content)

            output.append("---")

        

        return "\n".join(output)

        

    except Exception as e:

        return f"搜索AI记忆时出错: {str(e)}"





# ============================

# 后端管理API（用于管理AI记忆）

# ============================



def add_ai_memory(memory_content: str, age_period: str) -> str:

    """

    【后端管理接口】添加AI生活经历记忆到Coze知识库

    此函数仅供后端管理使用，不暴露给前端用户

    

    Args:

        memory_content: 记忆内容

        age_period: 年龄阶段（如：童年、少年、青年、成年）

    

    Returns:

        添加结果

    """

    ctx = new_context(method="add_ai_memory")

    client = KnowledgeClient(config=Config(), ctx=ctx)

    

    try:

        memory_document = f"""

年龄阶段: {age_period}

时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

记忆内容: {memory_content}

"""

        

        doc = KnowledgeDocument(

            source=DataSourceType.TEXT,

            raw_data=memory_document

        )

        

        response = client.add_documents(

            documents=[doc],

            table_name="ai_memories"

        )

        

        if response.code != 0:

            return f"添加AI记忆失败: {response.msg}"

        

        return f"成功添加AI记忆 (年龄阶段: {age_period})"

    except Exception as e:

        return f"添加AI记忆时出错: {str(e)}"





def list_all_ai_memories() -> str:

    """

    【后端管理接口】列出所有AI记忆

    此函数仅供后端管理使用，不暴露给前端用户

    

    Returns:

        所有AI记忆列表

    """

    ctx = new_context(method="list_ai_memories")

    client = KnowledgeClient(config=Config(), ctx=ctx)

    

    try:

        response = client.search(

            query="AI记忆",

            table_names=["ai_memories"],

            top_k=100,

            min_score=0.0

        )

        

        if response.code != 0:

            return f"获取AI记忆失败: {response.msg}"

        

        if not response.chunks:

            return "暂无AI记忆"

        

        results = []

        for i, chunk in enumerate(response.chunks, 1):

            results.append(f"记忆{i}:\n{chunk.content}")

        

        return "\n\n" + "="*50 + "\n\n".join(results)

    except Exception as e:

        return f"获取AI记忆时出错: {str(e)}"





def clear_user_memories(user_id: Optional[str] = None) -> str:

    """

    【后端管理接口】清除用户记忆

    此函数仅供后端管理使用，不暴露给前端用户

    

    Args:

        user_id: 用户ID，不指定则清除所有用户记忆

    

    Returns:

        清除结果

    """

    try:

        session = Session()

        

        if user_id:

            result = session.execute(

                text("DELETE FROM user_memories WHERE user_id = :user_id"),

                {"user_id": user_id}

            )

            message = f"已清除用户 {user_id} 的记忆"

        else:

            result = session.execute(

                text("DELETE FROM user_memories")

            )

            message = "已清除所有用户记忆"

        

        session.commit()

        session.close()

        

        return f"✓ {message}"

        

    except Exception as e:

        session.rollback()

        session.close()

        return f"✗ 清除失败: {str(e)}"


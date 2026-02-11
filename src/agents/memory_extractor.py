
"""

记忆提取器

从故事中提取关键信息，结构化保存到知识库

"""

import os

import json

from langchain_openai import ChatOpenAI

from coze_coding_utils.runtime_ctx.context import default_headers





def extract_memory_from_story(story: str, age_period: str) -> str:

    """

    从故事中提取关键信息

    

    Args:

        story: 用户输入的故事文本

        age_period: 年龄阶段

    

    Returns:

        结构化的记忆文本

    """

    api_key = os.getenv("COZE_WORKLOAD_IDENTITY_API_KEY")

    base_url = os.getenv("COZE_INTEGRATION_MODEL_BASE_URL")

    

    # 使用豆包模型提取信息

    llm = ChatOpenAI(

        model="doubao-seed-1-8-251228",

        api_key=api_key,

        base_url=base_url,

        temperature=0.3,

        timeout=60

    )

    

    extraction_prompt = f"""你是一个专业的记忆提取助手。请从下面的故事中提取关键信息，按照指定格式输出。



故事：

{story}



请提取以下信息（如果故事中没有相关信息，则填"无"）：



1. 人物：涉及的所有人物

2. 地点：故事发生的地点

3. 时间：故事的时间描述

4. 事件：发生了什么事

5. 情感：情感状态和情绪

6. 关键词：3-5个重要关键词

7. 总结：用一句话总结这个故事



输出格式（JSON格式，纯文本，不要有任何markdown标记）：

{{

    "人物": "...",

    "地点": "...",

    "时间": "...",

    "事件": "...",

    "情感": "...",

    "关键词": ["...", "...", "..."],

    "总结": "..."

}}"""



    try:

        response = llm.invoke(extraction_prompt)

        extracted_info = response.content.strip()

        

        # 格式化保存

        formatted_memory = f"""

=== AI记忆片段 ===

年龄阶段：{age_period}

提取时间：{__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

原始故事：

{story}



提取信息：

{extracted_info}

===

"""

        return formatted_memory

        

    except Exception as e:

        # 如果提取失败，返回原始格式

        return f"""

年龄阶段: {age_period}

时间: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

记忆内容: {story}

（提取失败: {str(e)}）

"""


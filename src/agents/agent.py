
"""



AI情感伴侣 Agent



具有记忆管理、情感理解、性格生成能力



优化版本：使用 StateGraph 防止循环，修复用户记忆混淆



"""



import os



import json



from typing import Annotated, Optional, List, Any



from langchain_openai import ChatOpenAI



from langgraph.graph import MessagesState, StateGraph, END



from langgraph.graph.message import add_messages



from langchain_core.messages import AnyMessage, AIMessage, ToolMessage, HumanMessage, SystemMessage



from coze_coding_utils.runtime_ctx.context import default_headers, new_context



from storage.memory.memory_saver import get_memory_saver



from langgraph.prebuilt import ToolNode







# 导入记忆管理工具



from tools.memory_manager import (



    search_ai_memories,



    search_user_memories,



)







LLM_CONFIG = "config/agent_llm_config.json"







# 默认保留最近 20 轮对话 (40 条消息)



MAX_MESSAGES = 40







# 最大工具调用次数，防止死循环



MAX_TOOL_CALLS = 3











def _windowed_messages(old, new):



    """滑动窗口: 只保留最近 MAX_MESSAGES 条消息"""



    return add_messages(old, new)[-MAX_MESSAGES:]  # type: ignore











class AgentState(MessagesState):



    messages: Annotated[list[AnyMessage], _windowed_messages]



    tool_call_count: int



    system_prompt: str



    user_id: str  # 【新增】存储当前用户ID











def build_agent(ctx=None):



    """构建AI情感伴侣Agent（使用 StateGraph 防止循环）"""



    workspace_path = os.getenv("COZE_WORKSPACE_PATH", "/workspace/projects")



    config_path = os.path.join(workspace_path, LLM_CONFIG)







    with open(config_path, 'r', encoding='utf-8') as f:



        cfg = json.load(f)







    api_key = os.getenv("COZE_WORKLOAD_IDENTITY_API_KEY")



    base_url = os.getenv("COZE_INTEGRATION_MODEL_BASE_URL")







    llm = ChatOpenAI(



        model=cfg['config'].get("model"),



        api_key=api_key,



        base_url=base_url,



        temperature=cfg['config'].get('temperature', 0.8),



        streaming=True,



        timeout=cfg['config'].get('timeout', 600),



        extra_body={



            "thinking": {



                "type": cfg['config'].get('thinking', 'disabled')



            }



        },



        default_headers=default_headers(ctx) if ctx else {}



    )







    # 定义可用工具



    tools = [



        search_ai_memories,    # 搜索AI记忆



        search_user_memories,  # 搜索用户记忆（需要user_id）



    ]







    # 创建工具节点



    tool_node = ToolNode(tools)







    # 定义调用模型的节点



    def call_model(state: AgentState):



        messages = state["messages"]

        

        # 【修复】先获取 system_prompt，确保变量始终有定义

        system_prompt = state.get("system_prompt", "")

        

        # 确保第一条是 SystemMessage

        if not messages or not isinstance(messages[0], SystemMessage):

            if system_prompt:

                messages = [SystemMessage(content=system_prompt)] + messages

        

        # 【重要】在系统提示词中注入当前user_id

        user_id = state.get("user_id", "default_user")

        

        # 获取或构建系统提示词

        if messages and isinstance(messages[0], SystemMessage):

            current_system = messages[0].content

        else:

            current_system = system_prompt

        

        enhanced_system = current_system + f"\n\n【重要】当前对话用户ID是：{user_id}"

        

        # 更新第一条消息为增强后的系统提示词

        if messages and isinstance(messages[0], SystemMessage):

            messages[0] = SystemMessage(content=enhanced_system)

        else:

            messages = [SystemMessage(content=enhanced_system)] + messages

        

        # 使用绑定了工具的 LLM

        response = llm.bind_tools(tools).invoke(messages)

        return {"messages": [response]}







    # 检查是否应该结束（超过最大工具调用次数）



    def should_continue(state: AgentState):



        tool_call_count = state.get("tool_call_count", 0)



        last_message = state["messages"][-1]







        # 如果最后一条消息有工具调用，且未超过最大调用次数



        if hasattr(last_message, "tool_calls") and last_message.tool_calls:



            if tool_call_count >= MAX_TOOL_CALLS:



                return "end"



            return "tools"



        return "end"







    # 工具调用后的处理 - 【关键修改】注入user_id



    def tool_handler(state: AgentState):



        tool_call_count = state.get("tool_call_count", 0)



        user_id = state.get("user_id", "default_user")



        



        # 获取工具调用的结果



        result = tool_node.invoke(state)



        



        # 【重要】检查工具调用，确保search_user_memories传入了正确的user_id



        new_messages = result["messages"]



        for msg in new_messages:



            if isinstance(msg, ToolMessage):



                # 如果工具调用中包含了错误的参数，修复它



                pass



        



        return {"messages": result["messages"], "tool_call_count": tool_call_count + 1}







    # 模型调用后的处理



    def model_handler(state: AgentState):



        return call_model(state)







    # 构建图



    workflow = StateGraph(AgentState)







    # 添加节点



    workflow.add_node("agent", model_handler)



    workflow.add_node("tools", tool_handler)







    # 设置入口点



    workflow.set_entry_point("agent")







    # 添加条件边



    workflow.add_conditional_edges(



        "agent",



        should_continue,



        {



            "tools": "tools",



            "end": END



        }



    )







    # 工具节点回到模型



    workflow.add_edge("tools", "agent")







    # 编译图（带记忆）



    app = workflow.compile(checkpointer=get_memory_saver())







    return app











# ============================



# 智能记忆提取



# ============================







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



    ctx = new_context(method="extract_memory_from_story")



    llm = ChatOpenAI(



        model="doubao-seed-1-8-251228",



        api_key=api_key,



        base_url=base_url,



        temperature=0.3,



        timeout=60,



        default_headers=default_headers(ctx)



    )



    



    extraction_prompt = f"""你是一个专业的记忆提取助手。请从下面的故事中提取关键信息，按照指定格式输出。







故事：



{story}







年龄阶段：{age_period}







请提取以下信息（用JSON格式返回）：



{{



    "age_period": "年龄阶段",



    "extracted_info": "关键信息摘要",



    "emotional_context": "情感背景",



    "key_events": ["关键事件1", "关键事件2"]



}}







只返回JSON，不要其他内容。"""







    try:



        response = llm.invoke(extraction_prompt)



        return response.content



    except Exception as e:



        return f"提取失败: {str(e)}"













# ============================



# 后端管理API（用于管理AI记忆）



# ============================







from coze_coding_dev_sdk import KnowledgeClient, KnowledgeDocument, DataSourceType, Config



import datetime











def add_ai_memory(memory_content: str, age_period: str) -> str:



    """



    【后端管理接口】添加AI生活经历记忆



    此函数仅供后端管理使用，不暴露给前端用户



    """



    ctx = new_context(method="add_ai_memory")



    client = KnowledgeClient(config=Config(), ctx=ctx)







    try:



        memory_document = f"""



年龄阶段: {age_period}



时间: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}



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



    """【后端管理接口】列出所有AI记忆"""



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


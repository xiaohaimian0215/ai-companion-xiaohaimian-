
#!/usr/bin/env python3

# -*- coding: utf-8 -*-



"""

AI情感伴侣 HTTP服务

提供Web界面和API接口

"""



import os

import sys

import json

import logging

from datetime import datetime

from typing import Optional

from functools import wraps



# 添加项目根目录到路径

project_root = os.path.dirname(os.path.abspath(__file__))

if project_root not in sys.path:

    sys.path.insert(0, project_root)



from flask import Flask, render_template, request, jsonify, Response, stream_with_context

from flask_cors import CORS

from agents.agent import build_agent, add_ai_memory, list_all_ai_memories, extract_memory_from_story



# 设置日志

logging.basicConfig(

    level=logging.INFO,

    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'

)

logger = logging.getLogger(__name__)



# 创建Flask应用

app = Flask(__name__)

CORS(app)



# 配置

app.config['JSON_AS_ASCII'] = False

app.config['JSONIFY_MIMETYPE'] = 'application/json;charset=utf-8'



# 全局Agent实例

_agent = None

_system_prompt = None



def load_system_prompt():

    """加载系统提示词"""

    global _system_prompt

    try:

        config_path = "/root/config/agent_llm_config.json"

        with open(config_path, 'r', encoding='utf-8') as f:

            config = json.load(f)

        _system_prompt = config.get('sp', '')

        return _system_prompt

    except Exception as e:

        logger.error(f"加载系统提示词失败: {e}")

        return ''



def get_agent():

    """获取Agent实例"""

    global _agent

    if _agent is None:

        try:

            _agent = build_agent()

            logger.info("Agent初始化成功")

        except Exception as e:

            logger.error(f"Agent初始化失败: {e}")

            _agent = None

    return _agent



# =============== 路由定义 ===============



@app.route('/', methods=['GET'])

def index():

    """首页 - 聊天界面"""

    return render_template('index.html')



@app.route('/health', methods=['GET'])

def health():

    """健康检查"""

    agent = get_agent()

    return jsonify({

        'status': 'ok',

        'service': 'AI情感伴侣',

        'agent_status': 'ready' if agent else 'not_ready'

    })



@app.route('/api/chat', methods=['POST'])

def chat():

    """对话接口"""

    try:

        data = request.get_json()

        user_id = data.get('user_id', 'anonymous')

        message = data.get('message', '')

        conversation_id = data.get('conversation_id')



        if not message:

            return jsonify({

                'code': -1,

                'message': '消息内容不能为空',

                'data': None

            }), 400



        agent = get_agent()

        if not agent:

            return jsonify({

                'code': -1,

                'message': 'Agent未初始化',

                'data': None

            }), 500



        # 获取系统提示词

        system_prompt = load_system_prompt()



        # 调用Agent，传递完整的state

        config = {

            'configurable': {

                'thread_id': conversation_id or f'{user_id}_{int(datetime.now().timestamp())}'

            }

        }



        response = agent.invoke(

            {

                'messages': [{'role': 'user', 'content': message}],

                'system_prompt': system_prompt,

                'user_id': user_id,

                'tool_call_count': 0

            },

            config=config

        )



        # 获取回复

        if response and 'messages' in response:

            ai_message = response['messages'][-1]

            ai_response = ai_message.content

        else:

            ai_response = '抱歉，我没有理解你的意思。'



        # 自动保存用户记忆

        try:

            from tools.memory_manager import save_user_memory

            save_user_memory.invoke({

                'user_id': user_id,

                'content': message,

                'ai_response': ai_response

            })

        except Exception as save_error:

            logger.error(f"保存用户记忆失败: {save_error}")




        # 处理多条消息（用 ||| 分隔符）
        if '|||' in ai_response:
            messages_list = [msg.strip() for msg in ai_response.split('|||')]
            return jsonify({
                'code': 0,
                'message': 'success',
                'data': {
                    'messages': messages_list,
                    'conversation_id': config['configurable']['thread_id']
                }
            })
        else:
            return jsonify({

            'code': 0,

            'message': 'success',

            'data': {

                'response': ai_response,

                'conversation_id': config['configurable']['thread_id']

            }

        })



    except Exception as e:

        logger.error(f"对话处理失败: {e}")

        import traceback

        return jsonify({

            'code': -1,

            'message': f'对话处理失败: {str(e)}',

            'data': {

                'error': traceback.format_exc()

            }

        }), 500



@app.route('/api/chat/stream', methods=['POST'])

def chat_stream():

    """流式对话接口"""

    try:

        data = request.get_json()

        user_id = data.get('user_id', 'anonymous')

        message = data.get('message', '')

        conversation_id = data.get('conversation_id')



        if not message:

            return jsonify({

                'code': -1,

                'message': '消息内容不能为空',

                'data': None

            }), 400



        agent = get_agent()

        if not agent:

            return jsonify({

                'code': -1,

                'message': 'Agent未初始化',

                'data': None

            }), 500



        # 获取系统提示词

        system_prompt = load_system_prompt()



        def generate():

            try:

                config = {

                    'configurable': {

                        'thread_id': conversation_id or f'{user_id}_{int(datetime.now().timestamp())}'

                    }

                }



                full_response = ''

                for chunk in agent.stream(

                    {

                        'messages': [{'role': 'user', 'content': message}],

                        'system_prompt': system_prompt,

                        'user_id': user_id,

                        'tool_call_count': 0

                    },

                    config=config

                ):

                    if 'messages' in chunk:

                        for msg in chunk['messages']:

                            if hasattr(msg, 'content') and msg.content:

                                full_response += msg.content

                                yield msg.content



                # 保存用户记忆

                try:

                    from tools.memory_manager import save_user_memory

                    save_user_memory.invoke({

                        'user_id': user_id,

                        'content': message,

                        'ai_response': full_response

                    })

                except:

                    pass



            except Exception as e:

                logger.error(f"流式输出失败: {e}")

                yield f'\n[错误: {str(e)}]'



        return Response(

            stream_with_context(generate()),

            mimetype='text/event-stream',

            headers={

                'Cache-Control': 'no-cache',

                'X-Accel-Buffering': 'no'

            }

        )



    except Exception as e:

        logger.error(f"流式对话初始化失败: {e}")

        return jsonify({

            'code': -1,

            'message': f'流式对话失败: {str(e)}',

            'data': None

        }), 500



@app.route('/api/admin/memories', methods=['GET', 'POST'])

def manage_memories():

    """AI记忆管理接口（需要密码验证）"""

    try:

        # 检查密码（支持从header、URL参数、body中获取）
        password = request.headers.get('X-Admin-Password') or request.args.get('password')
        if request.method == 'POST' and not password:
            # 从body中读取密码
            data = request.get_json()
            password = data.get('password') if data else None
        


        if not password or password != 'jyy123':

            return jsonify({

                'code': -1,

                'message': '需要管理员密码',

                'data': None

            }), 401



        if request.method == 'GET':

            # 获取所有AI记忆

            memories = list_all_ai_memories()

            return jsonify({

                'code': 0,

                'message': 'success',

                'data': {

                    'memories': memories

                }

            })



        elif request.method == 'POST':

            # 添加AI记忆

            data = request.get_json()

            story = data.get('original_story', '').strip()



            if not story:

                return jsonify({

                    'code': -1,

                    'message': '故事内容不能为空',

                    'data': None

                }), 400



            # 使用Agent提取记忆

            agent = get_agent()

            if not agent:

                return jsonify({

                    'code': -1,

                    'message': 'Agent未初始化',

                    'data': None

                }), 500



            # 调用Agent提取记忆

            try:

                result = extract_memory_from_story(story, "现在")

                if result:

                    add_ai_memory(result, "现在")

                    # 解析 JSON 字符串

                    import json as json_lib

                    try:

                        parsed_result = json_lib.loads(result) if isinstance(result, str) else result

                        extracted_info = parsed_result.get('extracted_info', result)

                    except:

                        extracted_info = result

                    

                    return jsonify({

                        'code': 0,

                        'message': '记忆添加成功',

                        'data': {

                            'extracted_info': extracted_info,

                            'original_story': story

                        }

                    })

                else:

                    return jsonify({

                        'code': -1,

                        'message': '未能从故事中提取有效记忆',

                        'data': None

                    }), 400

            except Exception as e:

                logger.error(f"提取记忆失败: {e}")

                return jsonify({

                    'code': -1,

                    'message': f'提取记忆失败: {str(e)}',

                    'data': None

                }), 500



    except Exception as e:

        logger.error(f"记忆管理失败: {e}")

        import traceback

        return jsonify({

            'code': -1,

            'message': f'操作失败: {str(e)}',

            'data': {

                'error': traceback.format_exc()

            }

        }), 500



@app.route('/api/admin/memory/add', methods=['POST'])

def add_memory():

    """添加AI记忆接口（简化版，直接添加）"""

    try:

        # 检查密码

        password = request.headers.get('X-Admin-Password') or request.args.get('password')

        if not password or password != 'jyy123':

            return jsonify({

                'code': -1,

                'message': '需要管理员密码',

                'data': None

            }), 401



        data = request.get_json()

        memory_content = data.get('memory', '').strip()

        age_period = data.get('age_period', '现在').strip()



        if not memory_content:

            return jsonify({

                'code': -1,

                'message': '记忆内容不能为空',

                'data': None

            }), 400



        # 构造记忆

        memory_text = f"[{age_period}] {memory_content}"

        add_ai_memory(memory_text)



        return jsonify({

            'code': 0,

            'message': '记忆添加成功',

            'data': {

                'memory': memory_text

            }

        })



    except Exception as e:

        logger.error(f"添加记忆失败: {e}")

        import traceback

        return jsonify({

            'code': -1,

            'message': f'添加记忆失败: {str(e)}',

            'data': {

                'error': traceback.format_exc()

            }

        }), 500



@app.route('/api/admin/memory/list', methods=['GET'])

def list_memories():

    """获取所有AI记忆列表"""

    try:

        # 检查密码

        password = request.headers.get('X-Admin-Password') or request.args.get('password')

        if not password or password != 'jyy123':

            return jsonify({

                'code': -1,

                'message': '需要管理员密码',

                'data': None

            }), 401



        result = list_all_ai_memories()



        # 解析记忆列表

        if not result:

            memories_list = []

        else:

            lines_list = result.split('\n\n')

            memories_list = [line.strip() for line in lines_list if line.strip()]



        return jsonify({

            'code': 0,

            'message': 'success',

            'data': {

                'memories': memories_list,

                'count': len(memories_list)

            }

        })



    except Exception as e:

        logger.error(f"获取记忆失败: {e}")

        import traceback



        return jsonify({

            "code": -1,

            "message": f"获取记忆失败: {str(e)}",

            "data": {

                "error": traceback.format_exc()

            }

        }), 500



@app.route("/memories", methods=["GET"])

def memories():

    """记忆管理页面"""

    return render_template("memories.html")



# 404处理

@app.errorhandler(404)

def not_found(error):

    return jsonify({

        'code': -1,

        'message': '接口不存在',

        'data': None

    }), 404



# =============== 启动服务 ===============

if __name__ == '__main__':

    print("=" * 60)

    print("AI情感伴侣 HTTP服务启动中...")

    print("=" * 60)

    print(f"服务地址: http://0.0.0.0:8000")

    print(f"健康检查: http://localhost:8000/health")

    print(f"对话接口: http://localhost:8000/api/chat")

    print(f"流式接口: http://localhost:8000/api/chat/stream")

    print("=" * 60)



    app.run(

        host='0.0.0.0',

        port=8000,

        debug=False

    )


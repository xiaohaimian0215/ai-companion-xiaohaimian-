
"""

创建知识库用于存储AI和用户记忆

"""

import os

import sys



# 添加项目根目录到 Python 路径

sys.path.insert(0, '/root')



from coze_coding_dev_sdk import KnowledgeClient, Config

from coze_coding_utils.runtime_ctx.context import new_context





def create_knowledge_base():

    """创建知识库"""

    

    try:

        # 初始化客户端

        config = Config()

        ctx = new_context(method="create_knowledge_base")

        client = KnowledgeClient(config=config, ctx=ctx)

        

        print("正在创建知识库...")

        

        # 创建知识库

        kb_id = client.create_knowledge_base(

            name="AI情感伴侣记忆库",

            description="存储AI生活经历和用户对话记忆"

        )

        

        print(f"\n✓ 知识库创建成功！")

        print(f"知识库ID: {kb_id}")

        print(f"\n请将以下配置添加到 .env 文件：")

        print(f"KNOWLEDGE_BASE_ID={kb_id}")

        

        # 自动更新 .env 文件

        env_path = '/root/.env'

        with open(env_path, 'r') as f:

            content = f.read()

        

        # 替换 KNOWLEDGE_BASE_ID

        new_content = content.replace('KNOWLEDGE_BASE_ID=', f'KNOWLEDGE_BASE_ID={kb_id}')

        

        with open(env_path, 'w') as f:

            f.write(new_content)

        

        print(f"\n✓ 已自动更新 .env 文件")

        

        return kb_id

        

    except Exception as e:

        print(f"\n✗ 创建知识库失败: {str(e)}")

        import traceback

        traceback.print_exc()

        return None





if __name__ == "__main__":

    print("=" * 60)

    print("创建知识库")

    print("=" * 60)

    print()

    

    kb_id = create_knowledge_base()

    

    if kb_id:

        print("\n" + "=" * 60)

        print("✓ 知识库创建完成！")

        print("=" * 60 + "\n")

        sys.exit(0)

    else:

        print("\n" + "=" * 60)

        print("✗ 知识库创建失败")

        print("=" * 60 + "\n")

        sys.exit(1)


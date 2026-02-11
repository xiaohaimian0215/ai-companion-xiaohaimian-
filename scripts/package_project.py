#!/usr/bin/env python3
"""
AI情感伴侣 - 项目打包脚本
将项目打包成tar.gz文件，方便下载和部署到您的服务器
"""
import os
import tarfile
import shutil

# 需要打包的目录和文件
INCLUDE_ITEMS = [
    'src/',
    'config/',
    'docs/',
    'scripts/',
    'tests/',
    'requirements.txt',
    'README.md',
    '.coze'
]

# 需要排除的文件和目录
EXCLUDE_PATTERNS = [
    '__pycache__',
    '*.pyc',
    '.git',
    'node_modules',
    '*.log',
    '.DS_Store',
    'venv',
    'env',
    '.venv'
]

def should_exclude(name):
    """检查是否应该排除某个文件/目录"""
    for pattern in EXCLUDE_PATTERNS:
        if pattern in name or name.endswith(pattern):
            return True
    return False

def create_package():
    """创建项目压缩包"""
    package_name = 'ai-companion.tar.gz'
    
    # 删除旧的压缩包
    if os.path.exists(package_name):
        os.remove(package_name)
        print(f"✓ 删除旧的压缩包: {package_name}")
    
    # 创建新的压缩包
    print(f"\n正在打包项目...")
    
    with tarfile.open(package_name, 'w:gz') as tar:
        for item in INCLUDE_ITEMS:
            if os.path.exists(item):
                if os.path.isfile(item):
                    tar.add(item, arcname=item)
                    print(f"  添加文件: {item}")
                elif os.path.isdir(item):
                    # 递归添加目录中的文件
                    for root, dirs, files in os.walk(item):
                        # 过滤掉排除的目录
                        dirs[:] = [d for d in dirs if not should_exclude(d)]
                        
                        for file in files:
                            if not should_exclude(file):
                                file_path = os.path.join(root, file)
                                tar.add(file_path, arcname=file_path)
                                print(f"  添加: {file_path}")
            else:
                print(f"  ⚠️  跳过不存在的: {item}")
    
    # 获取文件大小
    size_mb = os.path.getsize(package_name) / (1024 * 1024)
    
    print(f"\n{'='*60}")
    print(f"✓ 打包完成!")
    print(f"{'='*60}")
    print(f"文件名: {package_name}")
    print(f"文件大小: {size_mb:.2f} MB")
    print(f"文件位置: {os.path.abspath(package_name)}")
    print(f"{'='*60}")
    
    return package_name

def main():
    """主函数"""
    print("╔" + "=" * 58 + "╗")
    print("║" + " " * 10 + "AI情感伴侣 - 项目打包" + " " * 23 + "║")
    print("╚" + "=" * 58 + "╝")
    print()
    
    try:
        package_name = create_package()
        
        print("\n" + "="*60)
        print("下一步操作：")
        print("="*60)
        print()
        print("1. 下载压缩包:")
        print(f"   请从您的文件管理器中下载: {os.path.abspath(package_name)}")
        print()
        print("2. 上传到您的服务器:")
        print("   scp ai-companion.tar.gz root@your_server_ip:/root/")
        print()
        print("3. 在服务器上解压:")
        print("   ssh root@your_server_ip")
        print("   cd /root")
        print("   tar -xzf ai-companion.tar.gz")
        print("   cd /root")
        print()
        print("4. 运行部署脚本:")
        print("   bash scripts/deploy_to_server.sh")
        print()
        print("="*60)
        print()
        
    except Exception as e:
        print(f"\n❌ 打包失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())

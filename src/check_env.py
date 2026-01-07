"""
环境检查脚本
检查Python、依赖、项目结构、Cookie配置
"""

import sys
import os
import subprocess

def check_python():
    """检查Python是否安装"""
    print("[1/5] Checking Python...")
    try:
        result = subprocess.run(['python', '--version'], capture_output=True, text=True)
        print(f"[OK] Python {result.stdout.strip().replace('Python ', '')} is installed")
        return True
    except:
        print("[ERROR] Python not found")
        print("Please install Python from: https://www.python.org/downloads/")
        return False

def check_pip():
    """检查pip是否可用"""
    print("\n[2/5] Checking pip...")
    try:
        subprocess.run(['pip', '--version'], capture_output=True, check=True)
        print("[OK] pip is installed")
        return True
    except:
        print("[ERROR] pip not found")
        print("Trying to fix pip...")
        try:
            subprocess.run([sys.executable, '-m', 'ensurepip', '--default-pip'], check=True)
            print("[OK] pip fixed")
            return True
        except:
            print("[FAILED] Cannot fix pip automatically")
            return False

def check_dependencies():
    """检查并安装依赖"""
    print("\n[3/5] Checking dependencies...")

    # 检查requests
    try:
        __import__('requests')
        print("[OK] requests is installed")
    except ImportError:
        print("[MISSING] requests - Installing...")
        try:
            subprocess.run([sys.executable, '-m', 'pip', 'install', 'requests',
                          '-i', 'https://pypi.tuna.tsinghua.edu.cn/simple'],
                          check=True)
            print("[OK] requests installed")
        except:
            print("[ERROR] Failed to install requests")
            return False

    return True

def check_project_structure():
    """检查项目结构"""
    print("\n[4/5] Checking project structure...")

    required_files = [
        ('src', 'directory'),
        ('src/config.py', 'file'),
        ('src/bilibili_video_extractor.py', 'file'),
        ('src/main.py', 'file'),
        ('src/check_env.py', 'file'),
    ]

    all_ok = True
    for path, type_ in required_files:
        exists = os.path.exists(path)
        if exists:
            print(f"[OK] {path} exists")
        else:
            print(f"[ERROR] {path} not found")
            all_ok = False

    # 创建output目录
    output_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'output')
    if not os.path.exists(output_dir):
        print("[CREATE] output directory")
        os.makedirs(output_dir)
    else:
        print("[OK] output directory exists")

    return all_ok

def check_cookie():
    """检查Cookie配置"""
    print("\n[5/5] Checking Cookie configuration...")

    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from config import get_cookie_string

        cookie = get_cookie_string()

        if '请填写' in cookie or not cookie or len(cookie) < 50:
            print("[WARNING] Cookie not configured")
            print("\n" + "=" * 80)
            print("IMPORTANT: You must configure Bilibili Cookie to use this tool!")
            print("=" * 80)
            print("\nPlease follow the steps in README.md to configure Cookie")
            print("Or edit src/config.py file manually")
            return False
        else:
            print("[OK] Cookie is configured")
            return True

    except Exception as e:
        print(f"[ERROR] {str(e)}")
        return False

def main():
    """主函数"""
    print("=" * 80)
    print("B站视频搜索和字幕提取工具 - 环境检查")
    print("=" * 80)
    print()

    errors = 0

    # 检查Python
    if not check_python():
        errors += 1
        input("\nPress Enter to exit...")
        sys.exit(1)

    # 检查pip
    if not check_pip():
        errors += 1
        input("\nPress Enter to exit...")
        sys.exit(1)

    # 检查依赖
    if not check_dependencies():
        errors += 1

    # 检查项目结构
    if not check_project_structure():
        errors += 1

    # 检查Cookie
    if not check_cookie():
        errors += 1
        input("\nPress Enter to exit...")
        sys.exit(1)

    # 总结
    print("\n" + "=" * 80)
    print("Environment Check Complete")
    print("=" * 80)
    print()

    if errors > 0:
        print(f"Found {errors} error(s), please fix and retry")
        input("\nPress Enter to exit...")
        sys.exit(1)
    else:
        print("[OK] All checks passed!")
        print("\nStarting program...")
        print("=" * 80)
        print()

        # 启动主程序
        import subprocess
        subprocess.run([sys.executable, 'src/main.py'])

        print("\n" + "=" * 80)
        print("Program finished")
        input("\nPress Enter to exit...")

if __name__ == '__main__':
    main()

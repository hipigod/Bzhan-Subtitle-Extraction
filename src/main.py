"""
B站视频搜索和字幕提取工具 - 主程序（生产版）
真正可以双击运行的版本
"""

import sys
import os

# 添加src目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def safe_input(prompt=""):
    """安全的输入函数，处理EOF情况"""
    try:
        return input(prompt)
    except EOFError:
        # 如果没有输入（比如从bat双击运行时），返回默认值
        return ""

def get_key_input():
    """获取键盘输入，支持方向键、ESC键"""
    try:
        import msvcrt
        key = msvcrt.getch()

        # 检测是否是方向键（方向键会返回两个字节）
        if key == b'\xe0':  # 方向键的前缀
            key = msvcrt.getch()
            if key == b'K':  # 左方向键
                return 'left'
            elif key == b'M':  # 右方向键
                return 'right'

        # ESC键（ASCII码27）
        if key == b'\x1b':
            return 'esc'

        # 如果是回车键
        if key == b'\r':
            return 'enter'

        # 如果是数字键
        if key.isdigit():
            return key.decode('utf-8')

        # 其他情况返回空
        return None
    except:
        # 如果msvcrt不可用（非Windows系统），回退到标准输入
        return None

def format_number(num):
    """格式化数字，将大数字转换为万、亿单位"""
    try:
        num = int(num)
        if num >= 100000000:  # 1亿以上
            return f"{num / 100000000:.1f}亿"
        elif num >= 10000:  # 1万以上
            return f"{num / 10000:.1f}万"
        else:
            return str(num)
    except:
        return "0"

def main():
    """主函数"""
    print("=" * 60)
    print("B站视频搜索和字幕提取工具")
    print("=" * 60)
    print()

    # 导入模块
    try:
        from bilibili_video_extractor import BilibiliExtractor
        from config import get_cookie_string
        print("[OK] 模块导入成功")
    except Exception as e:
        print(f"[错误] 模块导入失败: {str(e)}")
        print()
        print("请确保：")
        print("1. Python已正确安装")
        print("2. requirements.txt中的依赖已安装")
        print("3. src/目录存在且包含必要文件")
        print()
        safe_input("按回车键退出...")
        return

    # 检查Cookie
    cookie_str = get_cookie_string()

    if '请填写' in cookie_str or not cookie_str:
        print("[错误] Cookie未配置！")
        print()
        print("请按照以下步骤配置Cookie：")
        print("1. 打开浏览器，访问 https://www.bilibili.com 并登录")
        print("2. 按F12打开开发者工具")
        print("3. 点击 'Network' 标签，刷新页面")
        print("4. 复制完整的Cookie字符串")
        print("5. 编辑 src/config.py 文件，填入Cookie值")
        print()
        print("或者运行：python test/get_cookie.py")
        print()
        safe_input("按回车键退出...")
        return

    print("[OK] Cookie配置已加载")
    print()

    # 创建提取器
    try:
        extractor = BilibiliExtractor(cookie_str)
        print("[OK] 提取器创建成功")
    except Exception as e:
        print(f"[错误] 创建提取器失败: {str(e)}")
        safe_input("按回车键退出...")
        return

    print()

    # 主循环：支持连续搜索
    while True:
        # 搜索关键词
        try:
            keyword = safe_input("请输入搜索关键词或视频链接: ").strip()

            if not keyword:
                keyword = "Python"
                print(f"使用默认关键词: {keyword}")

            print(f"\n正在搜索: {keyword} ...")
            # 搜索获取结果（不设上限，尽可能多获取）
            results = extractor.search_video(keyword, page_size=50)

            if not results:
                print("未找到相关视频")
                print("\n提示：")
                print("- 检查网络连接")
                print("- 尝试更换关键词")
                print("- 确认Cookie是否有效")
                safe_input("\n按回车键继续...")
                continue

            print(f"\n找到 {len(results)} 个视频\n")

            # 分页显示逻辑
            ITEMS_PER_PAGE = 10
            total_pages = (len(results) + ITEMS_PER_PAGE - 1) // ITEMS_PER_PAGE
            current_page = 0
            selected_indices = []

            while True:
                # 显示当前页
                os.system('cls' if os.name == 'nt' else 'clear')
                print("=" * 60)
                print("B站视频搜索和字幕提取工具")
                print("=" * 60)
                print()

                start_idx = current_page * ITEMS_PER_PAGE
                end_idx = min(start_idx + ITEMS_PER_PAGE, len(results))

                print(f"搜索结果 ({current_page + 1}/{total_pages}页, 共{len(results)}条):\n")

                # 显示当前页的视频
                for i in range(start_idx, end_idx):
                    video = results[i]
                    try:
                        print(f"{i + 1}. {video['title'][:60]}")
                        print(f"   作者: {video['author']} | 时长: {video['duration']}")
                        # 显示播放量、点赞数、评论数
                        play_str = format_number(video.get('play', 0))
                        like_str = format_number(video.get('like', 0))
                        review_str = format_number(video.get('review', 0))
                        print(f"   播放: {play_str} | 点赞: {like_str} | 评论: {review_str}")
                    except:
                        print(f"{i + 1}. (标题显示错误)")
                    print()

                # 显示操作提示
                print("=" * 60)
                if current_page > 0:
                    print("[<] 上一页")
                if current_page < total_pages - 1:
                    print("[>] 下一页")
                print("[输入编号] 选择视频 (支持多选: 1,2,3 或 1 2 3)")
                print("[回车] 开始提取已选择的视频")
                print("[0] 退出")

                if selected_indices:
                    print(f"\n已选择: {len(set(selected_indices))} 个视频")

                print("=" * 60)
                print("\n请操作: ", end='', flush=True)

                # 获取用户输入
                try:
                    import msvcrt
                    # 尝试获取单个按键
                    key = get_key_input()

                    if key == 'left':
                        # 上一页
                        if current_page > 0:
                            current_page -= 1
                    elif key == 'right':
                        # 下一页
                        if current_page < total_pages - 1:
                            current_page += 1
                    elif key == 'enter':
                        # 回车键，开始处理
                        if not selected_indices:
                            print("\n未选择任何视频")
                            import time
                            time.sleep(1)
                            continue
                        break
                    elif key and key.isdigit():
                        # 输入了数字，需要完整的输入
                        # 清除缓冲区
                        while msvcrt.kbhit():
                            msvcrt.getch()

                        # 获取完整输入
                        print(key, end='', flush=True)
                        remaining_input = safe_input("")
                        full_input = key + remaining_input

                        if full_input == "0":
                            print("\n已退出")
                            return
                        else:
                            # 解析输入的编号
                            try:
                                parts = full_input.replace(',', ' ').replace('、', ' ').split()
                                for part in parts:
                                    num = int(part.strip())
                                    if 1 <= num <= len(results):
                                        if num - 1 not in selected_indices:
                                            selected_indices.append(num - 1)
                                            print(f"\n已添加: {num}")
                                    else:
                                        print(f"\n[警告] 编号 {num} 超出范围")
                                import time
                                time.sleep(1)
                            except ValueError:
                                print("\n无效的输入")
                                import time
                                time.sleep(1)
                    else:
                        # 无法识别按键，使用标准输入
                        user_input = safe_input("").strip()

                        if user_input == "0":
                            print("已退出")
                            return
                        elif user_input == "<" and current_page > 0:
                            current_page -= 1
                        elif user_input == ">" and current_page < total_pages - 1:
                            current_page += 1
                        elif user_input:
                            # 解析输入的编号
                            try:
                                parts = user_input.replace(',', ' ').replace('、', ' ').split()
                                for part in parts:
                                    num = int(part.strip())
                                    if 1 <= num <= len(results):
                                        if num - 1 not in selected_indices:
                                            selected_indices.append(num - 1)
                                            print(f"已添加: {num}")
                                    else:
                                        print(f"[警告] 编号 {num} 超出范围")
                                import time
                                time.sleep(1)
                            except ValueError:
                                print("无效的输入")
                                import time
                                time.sleep(1)
                except ImportError:
                    # msvcrt不可用，使用标准输入
                    user_input = safe_input("").strip()

                    if user_input == "0":
                        print("已退出")
                        return
                    elif user_input == "<" and current_page > 0:
                        current_page -= 1
                    elif user_input == ">" and current_page < total_pages - 1:
                        current_page += 1
                    elif user_input:
                        # 解析输入的编号
                        try:
                            parts = user_input.replace(',', ' ').replace('、', ' ').split()
                            for part in parts:
                                num = int(part.strip())
                                if 1 <= num <= len(results):
                                    if num - 1 not in selected_indices:
                                        selected_indices.append(num - 1)
                                        print(f"已添加: {num}")
                                else:
                                    print(f"[警告] 编号 {num} 超出范围")
                            import time
                            time.sleep(1)
                        except ValueError:
                            print("无效的输入")
                            import time
                            time.sleep(1)

            # 处理选中的视频
            if not selected_indices:
                print("未选择任何视频")
            else:
                # 去重
                selected_indices = list(set(selected_indices))
                print(f"\n已选择 {len(selected_indices)} 个视频，开始处理...\n")

                # 批量处理选中的视频
                success_count = 0
                for idx in sorted(selected_indices):
                    selected_video = results[idx]
                    print(f"[{idx + 1}] 正在处理: {selected_video.get('title', 'Unknown')[:60]}...")

                    # 保存字幕（自动使用视频标题作为文件名）
                    success = extractor.save_subtitle_to_file(selected_video['bvid'])

                    if success:
                        print(f"      [成功] 字幕已保存")
                        success_count += 1
                    else:
                        print(f"      [提示] 字幕下载失败（可能该视频没有字幕）")
                    print()

                print("=" * 60)
                print(f"处理完成！成功提取 {success_count}/{len(selected_indices)} 个视频的字幕")

                # 处理完成后的选项
                print("\n" + "=" * 60)
                print("[回车] 继续搜索")
                print("[ESC] 退出程序")
                print("=" * 60)
                print("\n请选择: ", end='', flush=True)

            # 等待用户选择
            try:
                import msvcrt
                while True:
                    key = get_key_input()
                    if key == 'enter':
                        print("\n")
                        break  # 继续下一次循环（继续搜索）
                    elif key == 'esc':
                        print("\n\n退出程序")
                        return  # 退出主函数
            except:
                # 如果msvcrt不可用，使用标准输入
                choice = safe_input("")
                if choice.lower() in ['esc', 'exit', 'quit', '0']:
                    print("\n退出程序")
                    return

        except KeyboardInterrupt:
            print("\n\n用户取消操作")
            break
        except Exception as e:
            print(f"\n[错误] {str(e)}")
            import traceback
            traceback.print_exc()
            safe_input("\n按回车键继续...")
            # 出错后继续循环

    # 主循环结束
    print()
    print("=" * 60)
    print("程序结束")
    print("=" * 60)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n[严重错误] {str(e)}")
        print()
        print("请截图错误信息，并查看以下文档：")
        print("- 启动问题排查.md")
        print("- 真正的测试流程.md")
        print()
        import traceback
        traceback.print_exc()
        try:
            safe_input("\n按回车键退出...")
        except:
            pass  # 最后的保障，即使出错也不崩溃

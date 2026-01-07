"""
B站视频搜索和字幕提取工具
支持搜索B站视频并自动提取字幕
"""

import os
import requests
import json
import re
from typing import List, Dict, Optional
from urllib.parse import quote


class BilibiliExtractor:
    """B站视频搜索和字幕提取类"""

    def __init__(self, cookie_str: str):
        """
        初始化B站提取器

        Args:
            cookie_str: B站的cookie字符串
        """
        self.cookie_str = cookie_str
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
            'Cookie': cookie_str,
            'Referer': 'https://www.bilibili.com',
            'Origin': 'https://www.bilibili.com',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Sec-Fetch-Dest': 'empty',
            'Sec-Fetch-Mode': 'cors',
            'Sec-Fetch-Site': 'same-site',
        })

    def search_video(self, keyword: str, page: int = 1, page_size: int = 10) -> List[Dict]:
        """
        搜索B站视频

        Args:
            keyword: 搜索关键词
            page: 页码，默认为1
            page_size: 每页结果数量，默认为10

        Returns:
            视频信息列表
        """
        search_url = f"https://api.bilibili.com/x/web-interface/search/type?search_type=video&keyword={quote(keyword)}&page={page}&page_size={page_size}"

        try:
            # 添加随机延迟避免被限流
            import time
            import random
            time.sleep(random.uniform(0.5, 1.5))

            response = self.session.get(search_url, timeout=10)
            response.raise_for_status()
            data = response.json()

            if data.get('code') == 0:
                results = []
                videos = data.get('data', {}).get('result', [])

                for video in videos:
                    # 提取视频信息
                    video_info = {
                        'bvid': video.get('bvid', ''),
                        'title': self._clean_html(video.get('title', '')),
                        'description': self._clean_html(video.get('description', '')),
                        'author': video.get('author', ''),
                        'duration': video.get('duration', ''),
                        'play': video.get('play', 0),  # 播放量
                        'video_review': video.get('video_review', 0),  # 弹幕数
                        'review': video.get('review', 0),  # 评论数
                        'favorites': video.get('favorites', 0),  # 收藏数
                        'like': video.get('like', 0),  # 点赞数
                        'pic': video.get('pic', ''),
                        'url': f"https://www.bilibili.com/video/{video.get('bvid', '')}"
                    }
                    results.append(video_info)

                return results
            else:
                print(f"搜索失败: {data.get('message', '未知错误')}")
                return []

        except Exception as e:
            print(f"搜索出错: {str(e)}")
            return []

    def get_video_info(self, bvid: str) -> Optional[Dict]:
        """
        获取视频详细信息

        Args:
            bvid: 视频的BVID

        Returns:
            视频详细信息，包含aid和cid
        """
        info_url = f"https://api.bilibili.com/x/web-interface/view?bvid={bvid}"

        try:
            response = self.session.get(info_url)
            response.raise_for_status()
            data = response.json()

            if data.get('code') == 0:
                video_data = data.get('data', {})
                return {
                    'bvid': video_data.get('bvid', ''),
                    'aid': video_data.get('aid', 0),
                    'cid': video_data.get('cid', 0),
                    'title': video_data.get('title', ''),
                    'desc': video_data.get('desc', ''),
                    'owner': video_data.get('owner', {}).get('name', ''),
                    'duration': video_data.get('duration', 0)
                }
            else:
                print(f"获取视频信息失败: {data.get('message', '未知错误')}")
                return None

        except Exception as e:
            print(f"获取视频信息出错: {str(e)}")
            return None

    def get_subtitle_list(self, bvid: str) -> List[Dict]:
        """
        获取视频字幕列表

        Args:
            bvid: 视频的BVID

        Returns:
            字幕列表
        """
        # 首先获取视频信息以获得aid和cid
        video_info = self.get_video_info(bvid)
        if not video_info:
            return []

        aid = video_info['aid']
        cid = video_info['cid']

        # 获取字幕信息
        subtitle_url = f"https://api.bilibili.com/x/player/wbi/v2?aid={aid}&cid={cid}"

        try:
            response = self.session.get(subtitle_url)
            response.raise_for_status()
            data = response.json()

            if data.get('code') == 0:
                subtitles = data.get('data', {}).get('subtitle', {}).get('subtitles', [])
                return subtitles
            else:
                print(f"获取字幕列表失败: {data.get('message', '未知错误')}")
                return []

        except Exception as e:
            print(f"获取字幕列表出错: {str(e)}")
            return []

    def download_subtitle(self, subtitle_url: str) -> Optional[str]:
        """
        下载字幕文件

        Args:
            subtitle_url: 字幕文件的URL

        Returns:
            字幕文本内容（JSON格式）
        """
        try:
            # subtitle_url格式: //aisubtitle.hdslb.com/bfs/ai_subtitle/prod/...
            # 需要加上 https: 前缀
            if subtitle_url.startswith('//'):
                full_url = f"https:{subtitle_url}"
            else:
                full_url = subtitle_url

            response = self.session.get(full_url, timeout=10)
            response.raise_for_status()
            return response.text

        except Exception as e:
            print(f"下载字幕出错: {str(e)}")
            return None

    def extract_subtitle_text(self, subtitle_json: str) -> str:
        """
        从字幕JSON中提取纯文本（不带时间戳）

        Args:
            subtitle_json: 字幕JSON字符串

        Returns:
            提取的纯文本字幕
        """
        try:
            subtitle_data = json.loads(subtitle_json)
            lines = []

            for item in subtitle_data.get('body', []):
                content = item.get('content', '')
                # 只保留文本内容，不添加时间戳
                if content:
                    lines.append(content)

            return '\n'.join(lines)

        except Exception as e:
            print(f"解析字幕JSON出错: {str(e)}")
            return ""

    def save_subtitle_to_file(self, bvid: str, output_file: str = None) -> bool:
        """
        保存视频字幕到文件（仅保留中文字幕，无时间戳）

        Args:
            bvid: 视频的BVID
            output_file: 输出文件路径，如果为None则使用视频标题

        Returns:
            是否保存成功
        """
        # 获取视频信息
        video_info = self.get_video_info(bvid)
        if not video_info:
            print(f"无法获取视频 {bvid} 的信息")
            return False

        title = video_info['title']

        # 如果没有指定输出文件，使用视频标题作为文件名
        if not output_file:
            # 清理文件名中的非法字符
            import re
            safe_title = re.sub(r'[<>:"/\\|?*]', '_', title)
            safe_title = safe_title.replace('\n', ' ').replace('\r', ' ')
            output_file = os.path.join("output", f"{safe_title}.txt")

        # 获取字幕列表
        subtitles = self.get_subtitle_list(bvid)

        if not subtitles:
            print(f"视频 {bvid} 没有字幕")
            return False

        # 查找中文字幕
        chinese_subtitle = None
        for idx, subtitle in enumerate(subtitles, 1):
            lang = subtitle.get('lan', '')
            lang_doc = subtitle.get('lan_doc', '')

            # 判断是否是中文字幕
            is_chinese = (
                'zh' in str(lang).lower() or
                'chinese' in str(lang_doc).lower() or
                '中文' in str(lang_doc) or
                'ai' in str(lang_doc).lower()  # B站的AI字幕也标记为中文
            )

            if is_chinese:
                chinese_subtitle = subtitle
                print(f"找到中文字幕: {lang_doc}")
                break

        if not chinese_subtitle:
            print(f"视频 {bvid} 没有中文字幕")
            return False

        # 下载中文字幕
        subtitle_url = chinese_subtitle.get('subtitle_url', '')
        subtitle_json = self.download_subtitle(subtitle_url)

        if not subtitle_json:
            print(f"下载字幕失败")
            return False

        # 提取字幕文本（无时间戳）
        subtitle_text = self.extract_subtitle_text(subtitle_json)

        if not subtitle_text:
            print(f"字幕内容为空")
            return False

        # 保存到文件
        try:
            # 确保output目录存在
            os.makedirs(os.path.dirname(output_file), exist_ok=True)

            # 准备输出内容
            output_content = f"视频标题: {title}\n"
            output_content += f"视频链接: https://www.bilibili.com/video/{bvid}\n"
            output_content += "=" * 80 + "\n\n"
            output_content += subtitle_text

            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(output_content)

            print(f"字幕已保存到: {output_file}")
            return True

        except Exception as e:
            print(f"保存字幕失败: {str(e)}")
            return False

    def _clean_html(self, text: str) -> str:
        """清理HTML标签"""
        if not text:
            return ""
        # 移除HTML标签
        text = re.sub(r'<[^>]+>', '', text)
        # 解码HTML实体
        text = text.replace('&quot;', '"').replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>')
        return text.strip()

    def _format_timestamp(self, seconds: float) -> str:
        """格式化时间戳"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millisecs = int((seconds % 1) * 100)

        if hours > 0:
            return f"{hours:02d}:{minutes:02d}:{secs:02d}.{millisecs:02d}"
        else:
            return f"{minutes:02d}:{secs:02d}.{millisecs:02d}"


def main():
    """主函数 - 示例用法"""
    # 从cookie中提取关键信息
    # 从截图中获取的cookie信息
    cookie_data = {
        'SESSDATA': 'a1ae763c%2C1783222750%2C...',  # 需要完整值
        'bili_jct': '9058b30376c69de93f9a5686fc5...',  # 需要完整值
        'DedeUserID': '43854612',
        'DedeUserID__ckMd5': '24253512cfc92edc',
        '_uuid': 'AA8131023-EF56-18D10-1634-...',  # 需要完整值
    }

    # 构建cookie字符串
    cookie_str = '; '.join([f"{k}={v}" for k, v in cookie_data.items()])

    # 创建提取器实例
    extractor = BilibiliExtractor(cookie_str)

    # 搜索视频
    print("=" * 80)
    print("B站视频搜索和字幕提取工具")
    print("=" * 80)

    keyword = input("\n请输入搜索关键词: ").strip()

    if not keyword:
        print("搜索关键词不能为空！")
        return

    print(f"\n正在搜索: {keyword} ...")
    results = extractor.search_video(keyword, page_size=20)

    if not results:
        print("未找到相关视频")
        return

    # 显示搜索结果
    print(f"\n找到 {len(results)} 个视频:\n")
    for idx, video in enumerate(results, 1):
        print(f"{idx}. {video['title']}")
        print(f"   作者: {video['author']} | 时长: {video['duration']} | 播放: {video['play']}")
        print(f"   链接: {video['url']}")
        print()

    # 选择视频
    choice = input("请输入要提取字幕的视频编号 (1-{}, 输入0提取所有): ".format(len(results)))

    try:
        choice_num = int(choice)
    except ValueError:
        print("无效的输入")
        return

    if choice_num == 0:
        # 提取所有视频的字幕
        for video in results:
            print(f"\n正在处理: {video['title']}")
            extractor.save_subtitle_to_file(video['bvid'])
    elif 1 <= choice_num <= len(results):
        # 提取指定视频的字幕
        selected_video = results[choice_num - 1]
        print(f"\n正在处理: {selected_video['title']}")
        extractor.save_subtitle_to_file(selected_video['bvid'])
    else:
        print("无效的选择")


if __name__ == "__main__":
    main()

"""
B站Cookie配置文件
请在这里填入你从浏览器复制的完整cookie值
"""

# B站Cookie配置
# 请从浏览器开发者工具中复制完整的cookie值
BILIBILI_COOKIE = {
    'SESSDATA': 'a1ae763c%2C1783222750%2C4bfc4%2A11CjDW_d5TiScmWgztXLBQdgmBKBFDg4DGbMa5b6GDG1OrefMLGDz5_vXVgvCT6i3MQ7QSVnlHNi1XWDFIaUI2bXVzQWNJYXZ0VGF4RkQ5RFdYSllNMjlydTVmd1NyellrODU3aVFUY1h6Y2lkbTdxeGVVaFBqZlN5ZFVpTWdQZHlWcmxqSlltODFnIIEC',  # 必填
    'bili_jct': '9058b30376c69de93f9a5686fc595b30',  # 必填
    'DedeUserID': '43854612',
    'DedeUserID__ckMd5': '24253512cfc92edc',
    '_uuid': 'AA8131023-EF56-18D10-1634-ADE15637105E739493infoc',
    'buvid3': 'FEADF954-93DB-0ACD-71E5-B8F36E3EE8E839396infoc',
    'buvid4': '1F3DB231-0BAF-8E54-1E64-E527AC14DDC040368-025090810-Uf+NB1IByY43y5SFioJgCw%3D%3D',
}


def get_cookie_string() -> str:
    """
    将cookie字典转换为字符串格式

    Returns:
        cookie字符串
    """
    return '; '.join([f"{k}={v}" for k, v in BILIBILI_COOKIE.items() if v and '请填写' not in v])

# encoding:utf-8
import http.client
import json
import requests
from datetime import datetime
import certifi
import ssl
from urllib3.exceptions import InsecureRequestWarning

# 禁用SSL警告（仅用于开发环境）
requests.packages.urllib3.disable_warnings(InsecureRequestWarning)


def safe_request(url, headers=None):
    """安全的请求函数，包含多种错误处理"""
    try:
        # 方法1：使用verify=False（临时方案）
        response = requests.get(url, headers=headers, verify=False, timeout=10)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"请求失败，尝试备用方法: {e}")
        try:
            # 方法2：使用certifi证书
            response = requests.get(url, headers=headers, verify=certifi.where(), timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"备用请求也失败: {e}")
            return None


def get_black_silk_image():
    url = "https://v2.xxapi.cn/api/heisi"
    headers = {'User-Agent': 'xiaoxiaoapi/1.0.0 (https://xxapi.cn)'}
    data = safe_request(url, headers)
    return data.get('data',
                    'https://placeholder.com/default-image.jpg') if data else 'https://placeholder.com/default-image.jpg'


def get_horoscope():
    zodiac_signs = ['aries', 'taurus', 'gemini', 'cancer', 'leo', 'virgo',
                    'libra', 'scorpio', 'sagittarius', 'capricorn', 'aquarius', 'pisces']
    sign = 'aries'
    url = f"https://v2.xxapi.cn/api/horoscope?type={sign}&time=today"
    headers = {'User-Agent': 'xiaoxiaoapi/1.0.0 (https://xxapi.cn)'}
    data = safe_request(url, headers)

    # 默认星座数据
    default_data = {
        'title': '未知星座',
        'luckycolor': '未知',
        'luckynumber': '未知',
        'shortcomment': '暂无数据',
        'index': {'all': '0%', 'health': '0%', 'love': '0%', 'money': '0%', 'work': '0%'},
        'todo': {'yi': '无', 'ji': '无'},
        'fortunetext': {
            'all': '暂无运势数据',
            'health': '暂无健康数据',
            'love': '暂无爱情数据',
            'money': '暂无财运数据',
            'work': '暂无工作数据'
        }
    }

    return {**default_data, **(data.get('data', {}))} if data else default_data


def get_history_today():
    url = "https://v2.xxapi.cn/api/history"
    headers = {'User-Agent': 'xiaoxiaoapi/1.0.0 (https://xxapi.cn)'}
    data = safe_request(url, headers)
    return data.get('data', ["暂无历史数据"]) if data else ["暂无历史数据"]


def get_csdn_hot():
    url = "https://v2.xxapi.cn/api/csdnhot"
    headers = {'User-Agent': 'xiaoxiaoapi/1.0.0 (https://xxapi.cn)'}
    data = safe_request(url, headers)
    if not data or not data.get('data'):
        return [{
            'title': 'CSDN数据获取失败',
            'url': 'https://www.csdn.net',
            'viewCount': '0'
        }]

    result = data['data'][:5]
    # 确保每项都有必需的字段
    for item in result:
        if 'title' not in item:
            item['title'] = '标题获取失败'
        if 'url' not in item:
            item['url'] = '#'
        if 'viewCount' not in item:
            item['viewCount'] = '0'
    return result


def get_daily_english():
    url = "https://v2.xxapi.cn/api/randomenglishwords"
    headers = {'User-Agent': 'xiaoxiaoapi/1.0.0 (https://xxapi.cn)'}
    data = safe_request(url, headers)
    if not data:
        return {
            'word': 'example',
            'sentences': [{'s_content': 'This is an example sentence.', 's_cn': '这是一个示例句子。'}],
            'ukphone': "'ɪɡˌzæm.pəl",
            'usphone': "'ɪɡˌzæm.pəl",
            'translations': [{'pos': 'n', 'tran_cn': '例子'}],
            'synonyms': [{'pos': 'n', 'tran': '示例', 'Hwds': [{'word': 'sample'}]}]
        }
    result = data.get('data', {})
    # 确保返回的数据结构完整
    if 'sentences' not in result:
        result['sentences'] = [{'s_content': '暂无例句', 's_cn': '暂无翻译'}]
    if 'translations' not in result:
        result['translations'] = [{'pos': '未知', 'tran_cn': '暂无翻译'}]
    return result


def get_dog_diary():
    url = "https://v2.xxapi.cn/api/dog"
    headers = {'User-Agent': 'xiaoxiaoapi/1.0.0 (https://xxapi.cn)'}
    data = safe_request(url, headers)
    return data.get('data', "获取舔狗日记失败") if data else "获取舔狗日记失败"


def get_wenchang_lingqian():
    url = "https://v2.xxapi.cn/api/wenchangdijunrandom"
    headers = {'User-Agent': 'xiaoxiaoapi/1.0.0 (https://xxapi.cn)'}
    data = safe_request(url, headers)
    return data.get('data', None) if data else None


def generate_html_content():
    # 获取所有数据
    image_url = get_black_silk_image()
    horoscope = get_horoscope()
    history = get_history_today()
    csdn_hot = get_csdn_hot()
    english_data = get_daily_english()
    dog_diary = get_dog_diary()
    wenchang_data = get_wenchang_lingqian()

    # 提取英语句子（添加边界检查）
    sentences = english_data.get('sentences', [])
    if sentences:
        english_sentence = sentences[0].get('s_content', 'No sentence available')
        english_translation = sentences[0].get('s_cn', '无翻译')
    else:
        english_sentence = 'No sentence available'
        english_translation = '无翻译'

    today = datetime.now().strftime("%Y年%m月%d日 %A")

    # 星座HTML
    zodiac_html = f"""
    <div class="section">
        <h2 class="section-title"><span class="emoji">✨</span>{horoscope.get('title', '未知星座')} 今日运势</h2>
        <div class="zodiac-card">
            <p><strong>幸运色:</strong> {horoscope.get('luckycolor', '未知')} 🎨</p>
            <p><strong>幸运数字:</strong> {horoscope.get('luckynumber', '未知')} 🔢</p>
            <p><strong>短评:</strong> {horoscope.get('shortcomment', '暂无数据')} 💫</p>
            <p><strong>综合运势:</strong> {horoscope.get('index', {}).get('all', '0%')} 📊</p>
            <p><strong>详细运势:</strong> {horoscope.get('fortunetext', {}).get('all', '暂无详细运势')}</p>
            <p><strong>宜:</strong> {horoscope.get('todo', {}).get('yi', '无')} 👍</p>
            <p><strong>忌:</strong> {horoscope.get('todo', {}).get('ji', '无')} 👎</p>
        </div>
    </div>
    """

    # 历史今天HTML
    history_html = "<ul>"
    for item in history[:5]:  # 只显示5条
        history_html += f"<li>📜 {item}</li>"
    history_html += "</ul>"

    # CSDN热门HTML
    csdn_html = "<ul>"
    for item in csdn_hot:
        csdn_html += f"<li>💻 <a href='{item['url']}'>{item['title']}</a> (👀{item.get('viewCount', '0')})</li>"
    csdn_html += "</ul>"

    # 英语学习HTML
    translations = english_data.get('translations', [])
    translation_text = ''
    if translations:
        translation_text = f"{translations[0].get('pos', '')} - {translations[0].get('tran_cn', '')}"
    else:
        translation_text = '暂无词性信息'

    english_html = f"""
    <div class="section">
        <h2 class="section-title"><span class="emoji">📚</span>每日英语</h2>
        <div class="english-card">
            <div class="english-word">{english_data.get('word', 'example')}</div>
            <div class="english-phonetic">
                🇬🇧 [{english_data.get('ukphone', '')}] 🇺🇸 [{english_data.get('usphone', '')}]
            </div>
            <div class="english-meaning"><strong>翻译:</strong> {translation_text}</div>
            <div><strong>例句:</strong></div>
            <div class='english-example'>
                <div>🇬🇧 {english_sentence}</div>
                <div>🇨🇳 {english_translation}</div>
            </div>
        </div>
    </div>
    """

    # 舔狗日记HTML
    dog_html = f"""
    <div class="section">
        <h2 class="section-title"><span class="emoji">🐶</span>舔狗日记</h2>
        <div class="dog-diary">
            {dog_diary}
        </div>
    </div>
    """

    # 文昌帝君灵签HTML
    if wenchang_data:
        wenchang_html = f"""
        <div class="section">
            <h2 class="section-title"><span class="emoji">🀄</span>文昌帝君灵签</h2>
            <div class="wenchang-title">{wenchang_data['title']}</div>
            <div class="wenchang-poem">{wenchang_data['poem']}</div>
            <img src="{wenchang_data['pic']}" class="wenchang-image" alt="文昌帝君灵签">
            <div class="wenchang-content">
                {wenchang_data['content']}
            </div>
        </div>
        """
    else:
        wenchang_html = """
        <div class="section">
            <h2 class="section-title"><span class="emoji">🀄</span>文昌帝君灵签</h2>
            <p>获取灵签信息失败</p>
        </div>
        """

    # 完整的HTML内容
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>每日精选推送 - {today}</title>
        <style>
            body {{
                font-family: 'Microsoft YaHei', sans-serif;
                background-color: #fff5f7;
                color: #333;
                line-height: 1.6;
                margin: 0;
                padding: 0;
            }}
            .container {{
                max-width: 800px;
                margin: 0 auto;
                padding: 20px;
            }}
            .header {{
                text-align: center;
                margin-bottom: 30px;
                background: linear-gradient(45deg, #ff9a9e, #fad0c4);
                padding: 20px;
                border-radius: 15px;
                color: white;
                box-shadow: 0 4px 15px rgba(255, 105, 140, 0.3);
            }}
            .section {{
                background: white;
                border-radius: 15px;
                padding: 20px;
                margin-bottom: 25px;
                box-shadow: 0 4px 10px rgba(0, 0, 0, 0.05);
                border-left: 5px solid #ff9a9e;
            }}
            .section-title {{
                color: #ff6b81;
                font-size: 20px;
                margin-top: 0;
                display: flex;
                align-items: center;
            }}
            .zodiac-card {{
                background: linear-gradient(135deg, #a1c4fd, #c2e9fb);
                color: #333;
                padding: 15px;
                border-radius: 10px;
                margin-bottom: 15px;
            }}
            .dog-diary {{
                background: #f8e8e8;
                padding: 15px;
                border-radius: 10px;
                font-style: italic;
                position: relative;
            }}
            .dog-diary:before {{
                content: "❝";
                font-size: 50px;
                color: #ff9a9e;
                position: absolute;
                left: 5px;
                top: -10px;
                opacity: 0.3;
            }}
            .english-word {{
                font-size: 24px;
                font-weight: bold;
                color: #ff6b81;
                margin-bottom: 10px;
            }}
            .english-phonetic {{
                color: #888;
                font-size: 14px;
                margin-bottom: 15px;
            }}
            .english-meaning {{
                margin-bottom: 15px;
            }}
            .english-example {{
                background: #f0f7ff;
                padding: 10px;
                border-radius: 5px;
                margin-bottom: 5px;
            }}
            .image-container {{
                text-align: center;
                margin: 20px 0;
            }}
            .image-container img {{
                max-width: 100%;
                border-radius: 10px;
                box-shadow: 0 5px 15px rgba(0, 0, 0, 0.2);
            }}
            .wenchang-title {{
                font-weight: bold;
                color: #ff6b81;
                margin-bottom: 5px;
            }}
            .wenchang-poem {{
                font-style: italic;
                color: #666;
                margin: 10px 0;
                padding-left: 15px;
                border-left: 3px solid #ff9a9e;
            }}
            .wenchang-content {{
                margin-top: 15px;
                line-height: 1.8;
            }}
            .wenchang-image {{
                width: 100%;
                max-width: 300px;
                border-radius: 10px;
                margin: 15px auto;
                display: block;
            }}
            .girl-image {{
                width: 100%;
                border-radius: 10px;
                margin-top: 10px;
                box-shadow: 0 4px 10px rgba(0, 0, 0, 0.1);
            }}
            .emoji {{
                font-size: 24px;
                margin-right: 10px;
            }}
            ul {{
                padding-left: 20px;
            }}
            li {{
                margin-bottom: 8px;
            }}
            a {{
                color: #0066cc;
                text-decoration: none;
            }}
            a:hover {{
                text-decoration: underline;
            }}
            .footer {{
                text-align: center;
                margin-top: 30px;
                color: #666;
                font-size: 12px;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🌸 每日精选推送 🌸</h1>
                <p>{today}</p>
            </div>

            {zodiac_html}

            <div class="section">
                <h2 class="section-title"><span class="emoji">📷</span>每日美图</h2>
                <div class="image-container">
                    <img src="{image_url}" class="girl-image" alt="每日美图" onerror="this.src='https://placeholder.com/default-image.jpg'">
                </div>
            </div>

            {dog_html}

            {english_html}

            <div class="section">
                <h2 class="section-title"><span class="emoji">📅</span>历史上的今天</h2>
                {history_html}
            </div>

            <div class="section">
                <h2 class="section-title"><span class="emoji">🔥</span>CSDN热门文章</h2>
                {csdn_html}
            </div>

            {wenchang_html}

            <div class="footer">
                <p>🎉 感谢使用每日推送服务 | 数据更新于 {datetime.now().strftime('%H:%M')}</p>
            </div>
        </div>
    </body>
    </html>
    """

    return html_content


def send_pushplus_message():
    try:
        # 创建安全连接
        context = ssl.create_default_context(cafile=certifi.where())
        conn = http.client.HTTPSConnection("www.pushplus.plus", context=context, timeout=10)

        html_content = generate_html_content()

        payload = json.dumps({
            "token": "",
            "title": f"🌸 每日精选推送 {datetime.now().strftime('%Y年%m月%d日')}",
            "content": html_content,
            "template": "html"
        })

        headers = {'Content-Type': 'application/json'}
        conn.request("POST", "/send", payload, headers)

        res = conn.getresponse()
        data = res.read()
        print("推送结果:", data.decode("utf-8"))
    except Exception as e:
        print(f"推送失败: {e}")
    finally:
        if 'conn' in locals():
            conn.close()


if __name__ == "__main__":
    send_pushplus_message()

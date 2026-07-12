#!/usr/bin/env python3
"""Gemini 视觉验证工具 — 替代 vision_analyze（vision_analyze 工具已坏）

依赖: pip install requests
环境: APIMART_API_KEY (env var)

用法:
    python3 gemini-vision-replacement.py <image_path> <question>

示例:
    python3 gemini-vision-replacement.py first_frame.png \
      "用中文回答：人物正面/背面？年龄？服装颜色款式？"

为什么用 gemini-2.5-flash-nothinking:
- gemini-2.5-pro: 思考模式会截断输出（实测 max_tokens=800 也只输出半句话）
- gemini-2.0-flash: APIMart 偶发 get_channel_failed
- gemini-2.5-flash-thinking: 同 pro，思考模式截断
- gemini-2.5-flash-nothinking: 3-5 秒返回，准确率高
- gemini-2.5-flash: 也可用，但偶尔会触发 thinking 路径
"""
import os
import sys
import base64
import requests

MODEL = 'gemini-2.5-flash-nothinking'
TIMEOUT = 60
MAX_TOKENS = 800
API_BASE = 'https://api.apimart.ai/v1'


def _api_key() -> str:
    key = os.environ.get('APIMART_API_KEY')
    if not key:
        sys.exit('ERROR: APIMART_API_KEY env var not set')
    return key


def analyze(image_path: str, question: str) -> str:
    if not os.path.isfile(image_path):
        return f"ERROR: 文件不存在: {image_path}"

    with open(image_path, 'rb') as f:
        img_b64 = base64.b64encode(f.read()).decode()

    ext = os.path.splitext(image_path)[1].lower()
    mime = {'.jpg': 'image/jpeg', '.jpeg': 'image/jpeg',
            '.png': 'image/png'}.get(ext, 'image/jpeg')

    content = [
        {"type": "image_url",
         "image_url": {"url": f"data:{mime};base64,{img_b64}"}},
        {"type": "text", "text": question},
    ]

    try:
        resp = requests.post(
            f'{API_BASE}/chat/completions',
            headers={'Authorization': f'Bearer {_api_key()}',
                     'Content-Type': 'application/json'},
            json={'model': MODEL,
                  'messages': [{'role': 'user', 'content': content}],
                  'max_tokens': MAX_TOKENS,
                  'stream': False},
            timeout=TIMEOUT)
        data = resp.json()
        if 'choices' in data:
            return data['choices'][0]['message']['content']
        return f"ERROR: API 响应无 choices 字段: {data}"
    except requests.Timeout:
        return "ERROR: 请求超时（60s）"
    except Exception as e:
        return f"ERROR: {type(e).__name__}: {e}"


if __name__ == '__main__':
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    print(analyze(sys.argv[1], sys.argv[2]))

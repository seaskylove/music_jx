#!/usr/bin/env python3

def detect_platform(url):
    """根据 URL 检测平台"""
    if "kuwo.cn" in url:
        return "kuwo"
    elif "163.com" in url or "music.163.com" in url:
        return "netease"
    elif "douyin.com" in url or "qishui.douyin.com" in url:
        return "qishui"
    return None


# 测试链接
test_urls = [
    "https://qishui.douyin.com/s/iQ5HUqTB/",
    "https://music.163.com/#/song?id=525238891",
    "https://www.kuwo.cn/play_detail/148411214"
]

import json
with open("mock_responses.json", "r", encoding="utf-8") as f:
    MOCK_RESPONSES = json.load(f)

print("测试平台识别和数据获取：")
print("=" * 60)

for url in test_urls:
    platform = detect_platform(url)
    print(f"\n链接: {url}")
    print(f"识别平台: {platform}")
    
    if platform in MOCK_RESPONSES:
        print(f"有对应数据: ✅")
        data = MOCK_RESPONSES[platform]
        print(f"响应 code: {data.get('code')}")
        print(f"歌曲名: {data.get('data', {}).get('title', 'N/A')}")
        print(f"歌手: {data.get('data', {}).get('artist', 'N/A')}")
    else:
        print(f"有对应数据: ❌ (MOCK_RESPONSES 中找不到键 '{platform}')")
        print(f"可用的键: {list(MOCK_RESPONSES.keys())}")

print("\n" + "=" * 60)

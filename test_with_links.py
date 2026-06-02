#!/usr/bin/env python3
"""
使用真实链接测试音乐解析 API (Mock 模式)
"""

import requests
import json

BASE_URL = "http://localhost:5001"

# 用户提供的测试链接
TEST_LINKS = [
    {
        "platform": "汽水音乐",
        "url": "https://qishui.douyin.com/s/iQ5HUqTB/"
    },
    {
        "platform": "网易云音乐",
        "url": "https://music.163.com/#/song?id=525238891"
    },
    {
        "platform": "酷我音乐", 
        "url": "https://www.kuwo.cn/play_detail/148411214"
    }
]


def test_api(endpoint, params=None):
    """测试 API 端点"""
    try:
        url = f"{BASE_URL}{endpoint}"
        print(f"🔍 测试: {url}")
        
        response = requests.get(url, params=params, timeout=5)
        response.raise_for_status()
        
        result = response.json()
        print(f"✅ 成功! 状态码: {response.status_code}")
        print(json.dumps(result, ensure_ascii=False, indent=2))
        
        return result
        
    except requests.exceptions.RequestException as e:
        print(f"❌ 请求失败: {e}")
        return None


def main():
    """主测试函数"""
    print("="*60)
    print("🎵 音乐解析 API 测试 (Mock 模式)")
    print("="*60)
    
    print(f"\n服务器地址: {BASE_URL}")
    print("="*60)
    
    # 1. 测试单个平台的 API
    print("\n" + "#"*60)
    print("# 1. 测试单个平台 API")
    print("#"*60)
    
    print("\n📋 测试酷我音乐:")
    kuwo_result = test_api("/api/kuwo")
    
    print("\n📋 测试网易云音乐:")
    netease_result = test_api("/api/netease")
    
    print("\n📋 测试汽水音乐:")
    qishui_result = test_api("/api/qishui")
    
    # 2. 测试统一解析接口
    print("\n" + "#"*60)
    print("# 2. 测试统一解析接口 (/api/parse)")
    print("#"*60)
    
    for test_case in TEST_LINKS:
        print(f"\n🎯 测试 {test_case['platform']}:")
        print(f"   链接: {test_case['url']}")
        
        result = test_api("/api/parse", {"url": test_case['url']})
        
        if result and result.get('code') == 200:
            data = result.get('data', {})
            print(f"\n📝 关键信息:")
            if data.get('title'):
                print(f"   歌曲名: {data['title']}")
            if data.get('artist') or data.get('artistsname'):
                print(f"   歌手: {data.get('artist') or data.get('artistsname')}")
            if data.get('album') or data.get('albumname'):
                print(f"   专辑: {data.get('album') or data.get('albumname')}")
            if data.get('music_url') or data.get('url'):
                print(f"   音乐地址: 已获取 ✓")
    
    # 3. 总结
    print("\n" + "="*60)
    print("🎉 所有测试完成!")
    print("="*60)


if __name__ == "__main__":
    main()

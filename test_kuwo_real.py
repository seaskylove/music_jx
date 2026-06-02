#!/usr/bin/env python3
# 真实酷我音乐测试脚本

import sys
import os
sys.path.insert(0, '/Users/cltx/Documents/music_jx')

from kuwo_music import parse_kuwo

# 测试链接
test_url = 'https://www.kuwo.cn/play_detail/148411214'

print("正在测试酷我音乐...")
print(f"链接: {test_url}")

try:
    result = parse_kuwo(test_url)
    print(f"\n=== 返回结果 ===")
    import json
    print(json.dumps(result, ensure_ascii=False, indent=2))
    
    if result.get('code') == 200:
        print(f"\n✓ 解析成功！")
        data = result.get('data')
        print(f"歌曲: {data.get('title')}")
        print(f"歌手: {data.get('artist')}")
        print(f"专辑: {data.get('album')}")
    else:
        print(f"✗ 解析失败！")
        
except Exception as e:
    print(f"✗ 出错了: {e}")
    import traceback
    traceback.print_exc()

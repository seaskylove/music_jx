#!/usr/bin/env python3
# 直接测试酷我API

import requests
import json

# 从PHP代码获取的headers
headers = {
    'Cookie': 'Hm_lvt_cdb524f42f0ce19b169a8071123a4797=1747998937; HMACCOUNT=3E88140C4BD6BF25; _ga=GA1.2.2122710619.1747998937; _gid=GA1.2.1827944406.1747998937; gtoken=RNbrzHWRp6DY; gid=d55a4884-42aa-4733-98eb-e7aaffc6122e; JSESSIONID=us1icx6617iy1k1ksiuykje71; Hm_lpvt_cdb524f42f0ce19b169a8071123a4797=1748000521; _gat=1; _ga_ETPBRPM9ML=GS2.2.s1747998937$o1$g1$t1748000535$j45$l0$h0; Hm_Iuvt_cdb524f42f23cer9b268564v7y735ewrq2324=jbikFazGJzBjt2bhSJGMxGfkM5zNYcis',
    'secret': '4932e2c95746126c945fe2fb3f88d3455b85b69a4fbdfa6c44b501d7dfe50cff04eb9a8e',
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36 Edg/136.0.0.0'
}

song_id = 148411214

# 1. 测试歌曲详情
print("=== 测试歌曲详情 API ===")
try:
    url = f'https://www.kuwo.cn/api/www/music/musicInfo?mid={song_id}&httpsStatus=1'
    print(f"请求: {url}")
    r = requests.get(url, headers=headers, verify=False, timeout=30)
    print(f"状态码: {r.status_code}")
    print("响应内容:")
    print(json.dumps(r.json(), ensure_ascii=False, indent=2))
except Exception as e:
    print(f"错误: {e}")

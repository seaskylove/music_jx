#!/usr/bin/env python3
# 完整测试酷我

import requests
import json
import re

headers = {
    'Cookie': 'Hm_lvt_cdb524f42f0ce19b169a8071123a4797=1747998937; HMACCOUNT=3E88140C4BD6BF25; _ga=GA1.2.2122710619.1747998937; _gid=GA1.2.1827944406.1747998937; gtoken=RNbrzHWRp6DY; gid=d55a4884-42aa-4733-98eb-e7aaffc6122e; JSESSIONID=us1icx6617iy1k1ksiuykje71; Hm_lpvt_cdb524f42f0ce19b169a8071123a4797=1748000521; _gat=1; _ga_ETPBRPM9ML=GS2.2.s1747998937$o1$g1$t1748000535$j45$l0$h0; Hm_Iuvt_cdb524f42f23cer9b268564v7y735ewrq2324=jbikFazGJzBjt2bhSJGMxGfkM5zNYcis',
    'secret': '4932e2c95746126c945fe2fb3f88d3455b85b69a4fbdfa6c44b501d7dfe50cff04eb9a8e',
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36 Edg/136.0.0.0'
}

song_id = 148411214

print("="*60)
print("1. 获取歌曲详情")
print("="*60)

url1 = f'https://www.kuwo.cn/api/www/music/musicInfo?mid={song_id}&httpsStatus=1'
r1 = requests.get(url1, headers=headers, verify=False, timeout=30)
data1 = r1.json()
print(json.dumps(data1, ensure_ascii=False, indent=2))

print("\n" + "="*60)
print("2. 获取播放链接")
print("="*60)
url2 = f'https://www.kuwo.cn/api/v1/www/music/playUrl?mid={song_id}&type=music&httpsStatus=1'
r2 = requests.get(url2, headers=headers, verify=False, timeout=30)
data2 = r2.json()
print(json.dumps(data2, ensure_ascii=False, indent=2))

print("\n" + "="*60)
print("3. 获取歌词")
print("="*60)
url3 = f'https://www.kuwo.cn/newh5/singles/songinfoandlrc?musicId={song_id}'
r3 = requests.get(url3, headers=headers, verify=False, timeout=30)
data3 = r3.json()
print(json.dumps(data3, ensure_ascii=False, indent=2))

import re
import requests


ERROR_INVALID_PARAMS = 1001
ERROR_URL_PARSE_FAILED = 1002
ERROR_API_REQUEST_FAILED = 1003

KUWO_API_HEADERS = {
    'Cookie': 'Hm_lvt_cdb524f42f0ce19b169a8071123a4797=1747998937; HMACCOUNT=3E88140C4BD6BF25; _ga=GA1.2.2122710619.1747998937; _gid=GA1.2.1827944406.1747998937; gtoken=RNbrzHWRp6DY; gid=d55a4884-42aa-4733-98eb-e7aaffc6122e; JSESSIONID=us1icx6617iy1k1ksiuykje71; Hm_lpvt_cdb524f42f0ce19b169a8071123a4797=1748000521; _gat=1; _ga_ETPBRPM9ML=GS2.2.s1747998937$o1$g1$t1748000535$j45$l0$h0; Hm_Iuvt_cdb524f42f23cer9b268564v7y735ewrq2324=jbikFazGJzBjt2bhSJGMxGfkM5zNYcis',
    'secret': '4932e2c95746126c945fe2fb3f88d3455b85b69a4fbdfa6c44b501d7dfe50cff04eb9a8e',
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36 Edg/136.0.0.0'
}


def send_request(url, require_code_200=True):
    """更健壮的请求方法"""
    try:
        response = requests.get(url, headers=KUWO_API_HEADERS, timeout=30, verify=False)
        response.raise_for_status()
        result = response.json()
        
        if require_code_200:
            if not result or (result.get('code') not in [200, 0] and result.get('status') != 200 and result.get('msg') != 'success'):
                print(f"API返回代码不是200: {result}")
                # 不抛出异常，让调用者处理
                return result
        return result
    except Exception as e:
        print(f"请求 {url} 失败: {e}")
        return {}


def extract_song_id(url):
    patterns = [
        r'id=(\d+)',
        r'song/(\d+)',
        r'play_detail/(\d+)',
        r'\?rid=MUSIC_(\d+)'
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None


def convert_lyrics_to_lrc(lyric_list):
    lrc_content = ''
    if not lyric_list:
        return lrc_content
    for line in lyric_list:
        if 'time' not in line or 'lineLyric' not in line:
            continue
        time = float(line['time'])
        minutes = int(time // 60)
        seconds = int(time % 60)
        milliseconds = int((time - int(time)) * 1000)
        time_format = f'[{minutes:02d}:{seconds:02d}.{milliseconds:03d}]'
        lrc_content += f'{time_format}{line["lineLyric"]}\n'
    return lrc_content


def get_music_url(song_id, music_type='music'):
    api_url = f'https://www.kuwo.cn/api/v1/www/music/playUrl?mid={song_id}&type={music_type}&httpsStatus=1'
    result = send_request(api_url, require_code_200=False)
    music_url = result.get('data', {}).get('url', '')
    
    if not music_url:
        try:
            api_url2 = f'https://antiserver.kuwo.cn/anti.s?type=convert_url3&rid={song_id}&format=mp3'
            result2 = send_request(api_url2, require_code_200=False)
            music_url = result2.get('data', {}).get('url', '')
        except:
            pass
            
    return music_url


def get_lyrics(song_id):
    lyrics = ''
    try:
        lyrics_url = f'https://www.kuwo.cn/openapi/v1/www/lyric/getlyric?musicId={song_id}'
        result = send_request(lyrics_url, require_code_200=False)
        lyrics = convert_lyrics_to_lrc(result.get('data', {}).get('lrclist', []))
    except Exception as e:
        print(f"获取歌词失败: {e}")
        
    if not lyrics:
        try:
            api_url2 = f'https://www.kuwo.cn/newh5/singles/songinfoandlrc?musicId={song_id}'
            result2 = send_request(api_url2, require_code_200=False)
            lyrics = convert_lyrics_to_lrc(result2.get('data', {}).get('lrclist', []))
        except Exception as e:
            print(f"获取备用歌词也失败: {e}")
            
    return lyrics


def get_song_details(song_id):
    api_url = f'https://www.kuwo.cn/api/www/music/musicInfo?mid={song_id}&httpsStatus=1'
    result = send_request(api_url, require_code_200=False)
    data = result.get('data', {})
    return {
        'title': data.get('name', '未知标题'),
        'artist': data.get('artist', '未知艺术家'),
        'album': data.get('album', '未知专辑'),
        'pic': data.get('pic', ''),
        'releaseDate': data.get('releaseDate', ''),
        'albumpic': data.get('albumpic', ''),
        'songTimeMinutes': data.get('songTimeMinutes', ''),
        'pic120': data.get('pic120', ''),
        'albuminfo': data.get('albuminfo', '')
    }


def get_music_info(song_id):
    song_details = get_song_details(song_id)
    music_url = get_music_url(song_id)
    lyrics = get_lyrics(song_id)
    
    return {
        'musicUrl': music_url,
        'lyrics': lyrics,
        **song_details
    }


def parse_kuwo(url):
    song_id = extract_song_id(url)
    if not song_id:
        return {
            'code': ERROR_URL_PARSE_FAILED,
            'msg': '无法从URL中提取歌曲ID',
            'data': None
        }
    try:
        music_info = get_music_info(song_id)
        
        # 只要能获取到歌曲名，就算成功
        if music_info.get('title'):
            return {
                'code': 200,
                'msg': '成功',
                'platform': 'kuwo',
                'data': {
                    'song_id': song_id,
                    'title': music_info['title'],
                    'artist': music_info['artist'],
                    'album': music_info['album'],
                    'pic': music_info['pic'],
                    'releaseDate': music_info['releaseDate'],
                    'albumpic': music_info['albumpic'],
                    'songTimeMinutes': music_info['songTimeMinutes'],
                    'pic120': music_info['pic120'],
                    'albuminfo': music_info['albuminfo'],
                    'music_url': music_info['musicUrl'],
                    'lyrics': music_info['lyrics']
                }
            }
        else:
            return {
                'code': ERROR_API_REQUEST_FAILED,
                'msg': '未能获取到歌曲信息',
                'data': None
            }
    except Exception as e:
        print(f"解析失败: {e}")
        import traceback
        traceback.print_exc()
        return {
            'code': ERROR_API_REQUEST_FAILED,
            'msg': str(e),
            'data': None
        }

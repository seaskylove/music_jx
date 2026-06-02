import re
import json
from urllib.parse import urlparse, parse_qs, unquote
import requests


def format_file_size(bytes_size):
    if bytes_size == 0:
        return '0 Bytes'
    units = ['Bytes', 'KB', 'MB', 'GB', 'TB']
    bytes_size = max(bytes_size, 0)
    pow_idx = min(int((bytes_size).bit_length() - 1) // 10, len(units) - 1)
    size = bytes_size / (1024 ** pow_idx)
    return f'{size:.2f} {units[pow_idx]}'


def get_final_url(url):
    try:
        response = requests.head(url, allow_redirects=True, timeout=30, verify=False)
        return response.url
    except:
        return None


def extract_id(url):
    parsed_url = urlparse(url)
    params = parse_qs(parsed_url.query)
    if 'track_id' in params:
        return params['track_id'][0]
    if 'ugc_video_id' in params:
        return params['ugc_video_id'][0]
    path_match = re.search(r'/(?:track|video)/(\d+)', parsed_url.path)
    if path_match:
        return path_match.group(1)
    decoded_url = unquote(url)
    track_match = re.search(r'[?&]track_id=(\d+)', decoded_url)
    if track_match:
        return track_match.group(1)
    ugc_match = re.search(r'[?&]ugc_video_id=(\d+)', decoded_url)
    if ugc_match:
        return ugc_match.group(1)
    return None


def curl_request(url, headers=None, data=None):
    default_headers = {
        'User-Agent': 'Mozilla/5.0 (Linux; Android 10) AppleWebKit/537.36'
    }
    if headers:
        default_headers.update(headers)
    try:
        if data:
            response = requests.post(url, headers=default_headers, data=data, timeout=30, verify=False)
        else:
            response = requests.get(url, headers=default_headers, timeout=30, verify=False)
        return response.text
    except Exception as e:
        return None


def convert_qishui_lyrics_to_lrc(raw_lyrics):
    if not raw_lyrics:
        return ''
    lrc_content = ''
    if raw_lyrics.startswith('['):
        lines = raw_lyrics.split('\n')
        for line in lines:
            line = line.strip()
            if not line:
                continue
            match = re.match(r'^\[(\d+),(\d+)\](.*)$', line)
            if match:
                start_ms = int(match.group(1))
                text = match.group(3)
                text = re.sub(r'<\d+,\d+,\d+>', '', text)
                if text.strip():
                    minutes = start_ms // 60000
                    seconds = (start_ms % 60000) // 1000
                    milliseconds = start_ms % 1000
                    time_tag = f'[{minutes:02d}:{seconds:02d}.{milliseconds:03d}]'
                    lrc_content += f'{time_tag}{text}\n'
    return lrc_content


def parse_qishui(url):
    track_id = extract_id(url)
    if not track_id:
        redirect_url = get_final_url(url)
        if redirect_url:
            track_id = extract_id(redirect_url)
    if not track_id:
        return {
            'code': 400,
            'msg': '无法解析视频ID',
            'data': None
        }
    headers = {
        'cookie': '',
        'User-Agent': 'Mozilla/5.0 (Linux; Android 10) AppleWebKit/537.36',
        'X-Requested-With': 'XMLHttpRequest'
    }
    api_url = f'https://beta-luna.douyin.com/luna/h5/seo_track?track_id={track_id}&device_platform=web'
    response_text = curl_request(api_url, headers)
    if not response_text:
        return {
            'code': 404,
            'msg': '获取失败',
            'data': None
        }
    try:
        result = json.loads(response_text)
    except json.JSONDecodeError:
        return {
            'code': 404,
            'msg': '解析失败',
            'data': None
        }
    music_info_json = result.get('seo_track', {}).get('track', {})
    music_url = ''
    video_meta = {}
    if 'track_player' in result and 'video_model' in result['track_player']:
        try:
            music_url_list = json.loads(result['track_player']['video_model'])
            music_url_json = music_url_list['video_list'][0]
            music_url = music_url_json.get('main_url', music_url_json.get('backup_url', ''))
            video_meta = music_url_json.get('video_meta', {})
        except:
            pass
    elif 'track_player' in result and 'url_player_info' in result['track_player']:
        music_url_list_text = curl_request(result['track_player']['url_player_info'])
        if music_url_list_text:
            try:
                music_url_list_json = json.loads(music_url_list_text)
                if 'Result' in music_url_list_json and 'Data' in music_url_list_json['Result']:
                    play_info = music_url_list_json['Result']['Data']['PlayInfoList'][0]
                    music_url = play_info.get('MainPlayUrl', play_info.get('BackupPlayUrl', ''))
            except:
                pass
    if not music_url:
        return {
            'code': 404,
            'msg': '获取失败',
            'data': None
        }
    raw_lyrics = result.get('lyric', {}).get('content', '')
    return {
        'code': 200,
        'msg': 'success',
        'platform': 'qishui',
        'data': {
            'url': music_url,
            'video_meta': video_meta,
            'lyrics': convert_qishui_lyrics_to_lrc(raw_lyrics),
            'albumname': music_info_json.get('album', {}).get('name', '未知专辑'),
            'artistsid': music_info_json.get('artists', [{}])[0].get('user_info', {}).get('id', 0),
            'artistsname': music_info_json.get('artists', [{}])[0].get('user_info', {}).get('nickname', '未知艺术家'),
            'artistsmedium_avatar_url': music_info_json.get('artists', [{}])[0].get('user_info', {}).get('medium_avatar_url', {}).get('urls', [])
        }
    }

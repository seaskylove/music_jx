import os
import re
from flask import Flask, request, jsonify, render_template, redirect
from netease_music import NeteaseMusicAPI
from kuwo_music import parse_kuwo
from qishui_music import parse_qishui

app = Flask(__name__)

COOKIE_STRING = 'MUSIC_U=;os=pc;appver=8.9.75;'
LEVEL_PRIORITY = ['jymaster', 'hires', 'lossless', 'exhigh', 'standard', 'sky', 'jyeffect']


def extract_id_from_url(url):
    patterns = [
        r'[?&]id=(\d+)',
        r'song\?id=(\d+)',
        r'song/(\d+)',
        r'#/song\?id=(\d+)',
        r'#/song/(\d+)',
        r'(\d{5,})'
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None


def format_size(bytes_size):
    if bytes_size >= 1073741824:
        return f'{bytes_size / 1073741824:.2f}GB'
    elif bytes_size >= 1048576:
        return f'{bytes_size / 1048576:.2f}MB'
    elif bytes_size >= 1024:
        return f'{bytes_size / 1024:.2f}KB'
    else:
        return f'{bytes_size}B'


def format_level(level):
    level_map = {
        'standard': '标准音质',
        'exhigh': '极高音质',
        'lossless': '无损音质',
        'hires': 'Hires音质',
        'jyeffect': '高清环绕声',
        'sky': '沉浸环绕声',
        'jymaster': '超清母带'
    }
    return level_map.get(level, level)


def is_valid_level(level):
    valid_levels = {
        'standard', 'exhigh', 'lossless', 'hires',
        'jyeffect', 'sky', 'jymaster'
    }
    return level in valid_levels


def parse_netease(url, level='standard'):
    api = NeteaseMusicAPI()
    cookies = api.load_cookie_from_string(COOKIE_STRING)
    song_id = extract_id_from_url(url)
    if not song_id:
        return {'code': 400, 'msg': '无法从URL中提取歌曲ID', 'data': None}
    song_detail = api.get_song_detail(song_id, cookies)
    if not song_detail.get('songs'):
        return {'code': 404, 'msg': '未找到歌曲', 'data': None}
    song = song_detail['songs'][0]
    lyric_result = api.get_lyric(song_id, cookies)
    if not is_valid_level(level):
        level = 'standard'
    current_level_idx = LEVEL_PRIORITY.index(level) if level in LEVEL_PRIORITY else LEVEL_PRIORITY.index('standard')
    music_url = ''
    size = 0
    actual_level = level
    while current_level_idx < len(LEVEL_PRIORITY):
        try_level = LEVEL_PRIORITY[current_level_idx]
        url_result = api.get_music_url(song_id, try_level, cookies)
        if (url_result.get('data') and 
            len(url_result['data']) > 0 and 
            url_result['data'][0].get('url')):
            url_data = url_result['data'][0]
            music_url = url_data['url'].replace('http://', 'https://')
            size = url_data.get('size', 0)
            actual_level = url_data.get('level', try_level)
            break
        current_level_idx += 1
    artists = []
    if 'ar' in song:
        for artist in song['ar']:
            artists.append(artist['name'])
    return {
        'code': 200,
        'msg': '成功',
        'platform': '163music',
        'data': {
            'song_id': song_id,
            'title': song.get('name', ''),
            'artist': '/'.join(artists),
            'album': song.get('al', {}).get('name', ''),
            'pic': song.get('al', {}).get('picUrl', ''),
            'music_url': music_url,
            'lyrics': lyric_result.get('lrc', {}).get('lyric', ''),
            'songTimeMinutes': '',
            'size': format_size(size),
            'level': format_level(actual_level)
        }
    }


def detect_platform(url):
    if 'kuwo.cn' in url:
        return 'kuwo'
    elif '163.com' in url or 'music.163.com' in url:
        return '163music'
    elif 'douyin.com' in url or 'qishui.douyin.com' in url:
        return 'qishui'
    return None


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/parse', methods=['GET', 'POST'])
def parse_music():
    if request.method == 'GET':
        url = request.args.get('url', '')
        level = request.args.get('level', 'standard')
    else:
        url = request.form.get('url', '')
        level = request.form.get('level', 'standard')
    if not url:
        return jsonify({'code': 400, 'msg': '缺少url参数', 'data': None})
    platform = detect_platform(url)
    if not platform:
        return jsonify({'code': 400, 'msg': '不支持的链接', 'data': None})
    try:
        if platform == 'kuwo':
            result = parse_kuwo(url)
        elif platform == '163music':
            result = parse_netease(url, level)
        elif platform == 'qishui':
            result = parse_qishui(url)
        else:
            return jsonify({'code': 400, 'msg': '不支持的平台', 'data': None})
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'msg': str(e), 'data': None})


@app.route('/api/netease', methods=['GET', 'POST'])
def netease_endpoint():
    if request.method == 'GET':
        url_param = request.args.get('url', '')
        level = request.args.get('level', 'standard')
    else:
        url_param = request.form.get('url', '')
        level = request.form.get('level', 'standard')
    if not url_param:
        return jsonify({'code': 400, 'msg': '缺少url参数', 'data': None})
    result = parse_netease(url_param, level)
    return jsonify(result)


@app.route('/api/kuwo', methods=['GET', 'POST'])
def kuwo_endpoint():
    if request.method == 'GET':
        url_param = request.args.get('url', '')
    else:
        url_param = request.form.get('url', '')
    if not url_param:
        return jsonify({'code': 400, 'msg': '缺少url参数', 'data': None})
    result = parse_kuwo(url_param)
    return jsonify(result)


@app.route('/api/qishui', methods=['GET', 'POST'])
def qishui_endpoint():
    if request.method == 'GET':
        url_param = request.args.get('url', '')
    else:
        url_param = request.form.get('url', '')
    if not url_param:
        return jsonify({'code': 400, 'msg': '缺少url参数', 'data': None})
    result = parse_qishui(url_param)
    return jsonify(result)


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)

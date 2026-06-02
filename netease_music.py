import base64
import hashlib
import json
import random
from urllib.parse import urlparse, quote
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
import requests


class NeteaseMusicAPI:
    def __init__(self, cookies=None):
        self.user_agent = 'Mozilla/5.0 (Windows NT 10.0; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Safari/537.36 Chrome/91.0.4472.164 NeteaseMusicDesktop/2.10.2.200154'
        self.aes_key = b'e82ckenh8dichen8'
        self.cookies = {
            'os': 'pc',
            'appver': '',
            'osver': '',
            'deviceId': 'pyncm!'
        }
        if cookies:
            self.cookies.update(cookies)

    @staticmethod
    def hex_digest(data):
        return ''.join([hex(b)[2:].zfill(2) for b in data])

    @staticmethod
    def hash_digest(text):
        return hashlib.md5(text.encode('utf-8')).digest()

    @staticmethod
    def hash_hex_digest(text):
        return NeteaseMusicAPI.hex_digest(NeteaseMusicAPI.hash_digest(text))

    def aes_encrypt(self, data):
        padder = padding.PKCS7(algorithms.AES(self.aes_key).block_size).padder()
        padded_data = padder.update(data.encode()) + padder.finalize()
        cipher = Cipher(algorithms.AES(self.aes_key), modes.ECB())
        encryptor = cipher.encryptor()
        return encryptor.update(padded_data) + encryptor.finalize()

    def post(self, url, params, cookies=None):
        all_cookies = {**self.cookies, **(cookies or {})}
        headers = {
            'User-Agent': self.user_agent,
            'Referer': ''
        }
        response = requests.post(
            url,
            headers=headers,
            cookies=all_cookies,
            data={'params': params},
            timeout=15,
            verify=False
        )
        response.raise_for_status()
        return response.text

    def simple_post(self, url, data, cookies=None):
        all_cookies = {**self.cookies, **(cookies or {})}
        headers = {
            'User-Agent': self.user_agent,
            'Referer': 'https://music.163.com/'
        }
        response = requests.post(
            url,
            headers=headers,
            cookies=all_cookies,
            data=data,
            timeout=15,
            verify=False
        )
        return response.text

    def simple_get(self, url, cookies=None):
        all_cookies = {**self.cookies, **(cookies or {})}
        headers = {
            'User-Agent': self.user_agent,
            'Referer': 'https://music.163.com/'
        }
        response = requests.get(
            url,
            headers=headers,
            cookies=all_cookies,
            timeout=15,
            verify=False
        )
        response.raise_for_status()
        return response.text

    def get_music_url(self, song_id, level='standard', cookies=None):
        url = 'https://interface3.music.163.com/eapi/song/enhance/player/url/v1'
        config = {
            'os': 'pc',
            'appver': '',
            'osver': '',
            'deviceId': 'pyncm!',
            'requestId': str(random.randint(20000000, 30000000))
        }
        ids = [song_id] if isinstance(song_id, str) else song_id
        payload = {
            'ids': ids,
            'level': level,
            'encodeType': 'flac',
            'header': json.dumps(config)
        }
        if level == 'sky':
            payload['immerseType'] = 'c51'
        url_path = urlparse(url).path.replace('/eapi/', '/api/')
        digest = self.hash_hex_digest(f'nobody{url_path}use{json.dumps(payload)}md5forencrypt')
        params = f'{url_path}-36cd479b6b5-{json.dumps(payload)}-36cd479b6b5-{digest}'
        encrypted = self.aes_encrypt(params)
        encrypted_hex = self.hex_digest(encrypted)
        response = self.post(url, encrypted_hex, cookies)
        return json.loads(response)

    def get_song_detail(self, song_id, cookies=None):
        url = 'https://interface3.music.163.com/eapi/v3/song/detail'
        config = {
            'os': 'pc',
            'appver': '',
            'osver': '',
            'deviceId': 'pyncm!',
            'requestId': str(random.randint(20000000, 30000000))
        }
        payload = {
            'c': json.dumps([{'id': int(song_id), 'v': 0}]),
            'header': json.dumps(config)
        }
        url_path = urlparse(url).path.replace('/eapi/', '/api/')
        digest = self.hash_hex_digest(f'nobody{url_path}use{json.dumps(payload)}md5forencrypt')
        params = f'{url_path}-36cd479b6b5-{json.dumps(payload)}-36cd479b6b5-{digest}'
        encrypted = self.aes_encrypt(params)
        encrypted_hex = self.hex_digest(encrypted)
        response = self.post(url, encrypted_hex, cookies)
        return json.loads(response)

    def get_lyric(self, song_id, cookies=None):
        url = 'https://interface3.music.163.com/eapi/song/lyric'
        config = {
            'os': 'pc',
            'appver': '',
            'osver': '',
            'deviceId': 'pyncm!',
            'requestId': str(random.randint(20000000, 30000000))
        }
        payload = {
            'id': song_id,
            'cp': 'false',
            'tv': '0',
            'lv': '0',
            'rv': '0',
            'kv': '0',
            'yv': '0',
            'ytv': '0',
            'yrv': '0',
            'header': json.dumps(config)
        }
        url_path = urlparse(url).path.replace('/eapi/', '/api/')
        digest = self.hash_hex_digest(f'nobody{url_path}use{json.dumps(payload)}md5forencrypt')
        params = f'{url_path}-36cd479b6b5-{json.dumps(payload)}-36cd479b6b5-{digest}'
        encrypted = self.aes_encrypt(params)
        encrypted_hex = self.hex_digest(encrypted)
        response = self.post(url, encrypted_hex, cookies)
        return json.loads(response)

    def get_search_music(self, keywords, limit=10, offset=0, cookies=None):
        url = 'https://interface3.music.163.com/eapi/cloudsearch/pc'
        config = {
            'os': 'pc',
            'appver': '',
            'osver': '',
            'deviceId': 'pyncm!',
            'requestId': str(random.randint(20000000, 30000000))
        }
        payload = {
            's': keywords,
            'type': 1,
            'limit': limit,
            'offset': offset,
            'header': json.dumps(config)
        }
        url_path = urlparse(url).path.replace('/eapi/', '/api/')
        digest = self.hash_hex_digest(f'nobody{url_path}use{json.dumps(payload)}md5forencrypt')
        params = f'{url_path}-36cd479b6b5-{json.dumps(payload)}-36cd479b6b5-{digest}'
        encrypted = self.aes_encrypt(params)
        encrypted_hex = self.hex_digest(encrypted)
        response = self.post(url, encrypted_hex, cookies)
        result = json.loads(response)
        songs = []
        if 'result' in result and 'songs' in result['result']:
            for item in result['result']['songs']:
                artists = []
                if 'ar' in item:
                    for artist in item['ar']:
                        artists.append(artist['name'])
                songs.append({
                    'id': item['id'],
                    'name': item['name'],
                    'artists': '/'.join(artists),
                    'album': item['al']['name'] if 'al' in item else '',
                    'picUrl': item['al']['picUrl'] if 'al' in item else '',
                    'duration': item.get('dt', 0)
                })
        return {
            'songs': songs,
            'total': result.get('result', {}).get('songCount', 0)
        }

    def get_playlist_detail(self, playlist_id, cookies=None):
        url = 'https://music.163.com/api/v6/playlist/detail'
        payload = {'id': playlist_id}
        response = self.simple_post(url, payload, cookies)
        result = json.loads(response)
        if 'playlist' not in result:
            return None
        playlist = result['playlist']
        info = {
            'id': playlist.get('id'),
            'name': playlist.get('name', ''),
            'coverImgUrl': playlist.get('coverImgUrl', ''),
            'creator': playlist.get('creator', {}).get('nickname', ''),
            'trackCount': playlist.get('trackCount', 0),
            'description': playlist.get('description', ''),
            'tracks': []
        }
        track_ids = []
        if 'trackIds' in playlist and isinstance(playlist['trackIds'], list):
            for track in playlist['trackIds']:
                track_ids.append(str(track['id']))
        for i in range(0, len(track_ids), 100):
            batch_ids = track_ids[i:i + 100]
            for song_id in batch_ids:
                song_result = self.get_song_detail(song_id, cookies)
                if 'songs' in song_result and isinstance(song_result['songs'], list):
                    for song in song_result['songs']:
                        artists = []
                        if 'ar' in song and isinstance(song['ar'], list):
                            for artist in song['ar']:
                                artists.append(artist['name'])
                        info['tracks'].append({
                            'id': song['id'],
                            'name': song['name'],
                            'artists': '/'.join(artists),
                            'album': song.get('al', {}).get('name', ''),
                            'picUrl': song.get('al', {}).get('picUrl', '')
                        })
        return info

    def get_album_detail(self, album_id, cookies=None):
        url = f'https://music.163.com/api/v1/album/{album_id}'
        response = self.simple_get(url, cookies)
        result = json.loads(response)
        if 'album' not in result:
            return None
        album = result['album']
        info = {
            'id': album.get('id'),
            'name': album.get('name', ''),
            'coverImgUrl': self.get_pic_url(album['pic']) if 'pic' in album else '',
            'artist': album.get('artist', {}).get('name', ''),
            'publishTime': album.get('publishTime'),
            'description': album.get('description', ''),
            'songs': []
        }
        if 'songs' in result and isinstance(result['songs'], list):
            for song in result['songs']:
                artists = []
                if 'ar' in song and isinstance(song['ar'], list):
                    for artist in song['ar']:
                        artists.append(artist['name'])
                info['songs'].append({
                    'id': song['id'],
                    'name': song['name'],
                    'artists': '/'.join(artists),
                    'album': song.get('al', {}).get('name', ''),
                    'picUrl': self.get_pic_url(song['al']['pic']) if 'al' in song and 'pic' in song['al'] else ''
                })
        return info

    def encrypt_id(self, id_str):
        magic = '3go8&$8*3*3h0k(2)2'
        song_id = list(id_str)
        for i in range(len(song_id)):
            song_id[i] = chr(ord(song_id[i]) ^ ord(magic[i % len(magic)]))
        m = ''.join(song_id)
        md5_bytes = hashlib.md5(m.encode()).digest()
        result = base64.b64encode(md5_bytes).decode()
        result = result.replace('/', '_').replace('+', '-')
        return result

    def get_pic_url(self, pic_id, size=300):
        enc_id = self.encrypt_id(str(pic_id))
        return f'https://p3.music.126.net/{enc_id}/{pic_id}.jpg?param={size}y{size}'

    @staticmethod
    def load_cookie_from_string(cookie_string):
        if not cookie_string:
            raise Exception('Cookie字符串不能为空')
        cookie_content = cookie_string.strip().replace('\r\n', '').replace('\n', '').replace('\r', '')
        cookies = {}
        pairs = cookie_content.split(';')
        for pair in pairs:
            pair = pair.strip()
            if '=' in pair:
                key, value = pair.split('=', 1)
                cookies[key.strip()] = value.strip()
        return cookies

    def set_cookies(self, cookies):
        self.cookies.update(cookies)

    def get_cookies(self):
        return self.cookies

<?php
/**
 * 音乐解析下载工具
 * 支持：酷我音乐、网易云音乐、抖音/汽水音乐
 */

error_reporting(0);
session_start();

header('Content-Type: text/html; charset=utf-8');

$action = $_GET['action'] ?? '';
$url = $_GET['url'] ?? '';

if ($action === 'parse' && !empty($url)) {
    echo parseMusic($url);
    exit;
}

if ($action === 'download' && !empty($_POST['type'])) {
    header('Content-Type: application/json; charset=utf-8');
    $type = $_POST['type'];
    $title = $_POST['title'] ?? 'unknown';
    $artist = $_POST['artist'] ?? 'unknown';
    $downloadPath = $_POST['downloadPath'] ?? '';
    $musicUrl = $_POST['musicUrl'] ?? '';
    $lyrics = $_POST['lyrics'] ?? '';
    $coverUrl = $_POST['coverUrl'] ?? '';
    
    if (empty($downloadPath)) {
        echo json_encode(['code' => 400, 'msg' => '请设置下载路径']);
        exit;
    }
    
    if (!is_dir($downloadPath)) {
        if (!mkdir($downloadPath, 0777, true)) {
            echo json_encode(['code' => 400, 'msg' => '无法创建下载目录']);
            exit;
        }
    }
    
    $baseName = sanitizeFileName($title) . ' - ' . sanitizeFileName($artist);
    $downloadedFiles = [];
    
    try {
        if ($type === 'music' || $type === 'all') {
            if (!empty($musicUrl)) {
                $musicFile = $downloadPath . DIRECTORY_SEPARATOR . $baseName . '.mp3';
                if (downloadFile($musicUrl, $musicFile)) {
                    $downloadedFiles[] = $musicFile;
                }
            }
        }
        
        if ($type === 'lyrics' || $type === 'all') {
            if (!empty($lyrics)) {
                $lyricsFile = $downloadPath . DIRECTORY_SEPARATOR . $baseName . '.lrc';
                if (file_put_contents($lyricsFile, $lyrics) !== false) {
                    $downloadedFiles[] = $lyricsFile;
                }
            }
        }
        
        if ($type === 'cover' || $type === 'all') {
            if (!empty($coverUrl)) {
                $ext = getImageExtension($coverUrl);
                $coverFile = $downloadPath . DIRECTORY_SEPARATOR . $baseName . $ext;
                if (downloadFile($coverUrl, $coverFile)) {
                    $downloadedFiles[] = $coverFile;
                }
            }
        }
        
        echo json_encode([
            'code' => 200,
            'msg' => '下载完成',
            'files' => $downloadedFiles
        ]);
    } catch (Exception $e) {
        echo json_encode([
            'code' => 500,
            'msg' => '下载失败: ' . $e->getMessage()
        ]);
    }
    exit;
}

function sanitizeFileName($name) {
    $name = preg_replace('/[^\w\s\-_()（）\[\]]/u', '', $name);
    $name = preg_replace('/\s+/', ' ', $name);
    return trim($name);
}

function getImageExtension($url) {
    $url = parse_url($url, PHP_URL_PATH);
    $ext = pathinfo($url, PATHINFO_EXTENSION);
    if (in_array($ext, ['jpg', 'jpeg', 'png', 'gif', 'webp'])) {
        return '.' . $ext;
    }
    return '.jpg';
}

function downloadFile($url, $savePath) {
    $ch = curl_init();
    curl_setopt($ch, CURLOPT_URL, $url);
    curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
    curl_setopt($ch, CURLOPT_SSL_VERIFYPEER, false);
    curl_setopt($ch, CURLOPT_SSL_VERIFYHOST, false);
    curl_setopt($ch, CURLOPT_FOLLOWLOCATION, true);
    curl_setopt($ch, CURLOPT_TIMEOUT, 60);
    curl_setopt($ch, CURLOPT_CONNECTTIMEOUT, 10);
    $content = curl_exec($ch);
    $httpCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);
    curl_close($ch);
    
    if ($httpCode >= 200 && $httpCode < 300 && !empty($content)) {
        return file_put_contents($savePath, $content) !== false;
    }
    return false;
}

function parseMusic($url) {
    $parsed = parse_url($url);
    $host = $parsed['host'] ?? '';

    if (strpos($host, 'kuwo.cn') !== false) {
        return parseKuwo($url);
    } elseif (strpos($host, '163.com') !== false || strpos($host, 'music.163.com') !== false) {
        return parse163music($url);
    } elseif (strpos($host, 'douyin.com') !== false || strpos($host, 'qishui.douyin.com') !== false) {
        return parseQishui($url);
    } else {
        return json_encode(['code' => 400, 'msg' => '不支持的链接', 'data' => null]);
    }
}

function parseKuwo($url) {
    preg_match('/play_detail\/(\d+)/', $url, $matches);
    if (empty($matches[1])) {
        preg_match('/id=(\d+)/', $url, $matches);
    }
    if (empty($matches[1])) {
        preg_match('/song\/(\d+)/', $url, $matches);
    }
    if (empty($matches[1])) {
        return json_encode(['code' => 400, 'msg' => '无法解析酷我音乐ID', 'data' => null]);
    }
    $songId = $matches[1];

    $headers = [
        'Cookie: Hm_lvt_cdb524f42f0ce19b169a8071123a4797=1747998937; HMACCOUNT=3E88140C4BD6BF25; _ga=GA1.2.2122710619.1747998937; _gid=GA1.2.1827944406.1747998937; gtoken=RNbrzHWRp6DY; gid=d55a4884-42aa-4733-98eb-e7aaffc6122e; JSESSIONID=us1icx6617iy1k1ksiuykje71; Hm_lpvt_cdb524f42f0ce19b169a8071123a4797=1748000521; _gat=1; _ga_ETPBRPM9ML=GS2.2.s1747998937$o1$g1$t1748000535$j45$l0$h0; Hm_Iuvt_cdb524f42f23cer9b268564v7y735ewrq2324=jbikFazGJzBjt2bhSJGMxGfkM5zNYcis',
        'secret: 4932e2c95746126c945fe2fb3f88d3455b85b69a4fbdfa6c44b501d7dfe50cff04eb9a8e',
        'User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36 Edg/136.0.0.0'
    ];

    $apiUrl = "https://www.kuwo.cn/api/v1/www/music/playUrl?mid={$songId}&type=music&httpsStatus=1";
    $ch = curl_init();
    curl_setopt($ch, CURLOPT_URL, $apiUrl);
    curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
    curl_setopt($ch, CURLOPT_HTTPHEADER, $headers);
    curl_setopt($ch, CURLOPT_SSL_VERIFYPEER, false);
    curl_setopt($ch, CURLOPT_TIMEOUT, 30);
    $response = curl_exec($ch);
    curl_close($ch);

    $result = json_decode($response, true);
    if (empty($result['data']['url'])) {
        $apiUrl2 = "https://antiserver.kuwo.cn/anti.s?type=convert_url3&rid={$songId}&format=mp3";
        $ch = curl_init();
        curl_setopt($ch, CURLOPT_URL, $apiUrl2);
        curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
        curl_setopt($ch, CURLOPT_HTTPHEADER, $headers);
        curl_setopt($ch, CURLOPT_SSL_VERIFYPEER, false);
        curl_setopt($ch, CURLOPT_TIMEOUT, 30);
        $response2 = curl_exec($ch);
        curl_close($ch);
        $result2 = json_decode($response2, true);
        $musicUrl = $result2['data']['url'] ?? '';
    } else {
        $musicUrl = $result['data']['url'];
    }

    $lyricsUrl = "https://www.kuwo.cn/openapi/v1/www/lyric/getlyric?musicId={$songId}";
    $ch = curl_init();
    curl_setopt($ch, CURLOPT_URL, $lyricsUrl);
    curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
    curl_setopt($ch, CURLOPT_HTTPHEADER, $headers);
    curl_setopt($ch, CURLOPT_SSL_VERIFYPEER, false);
    curl_setopt($ch, CURLOPT_TIMEOUT, 30);
    $lyricResponse = curl_exec($ch);
    curl_close($ch);
    $lyricResult = json_decode($lyricResponse, true);
    $lyrics = convertLyricsToLrc($lyricResult['data']['lrclist'] ?? []);
    if (empty($lyrics)) {
        $apiUrl3 = "https://www.kuwo.cn/newh5/singles/songinfoandlrc?musicId={$songId}";
        $ch = curl_init();
        curl_setopt($ch, CURLOPT_URL, $apiUrl3);
        curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
        curl_setopt($ch, CURLOPT_HTTPHEADER, $headers);
        curl_setopt($ch, CURLOPT_SSL_VERIFYPEER, false);
        curl_setopt($ch, CURLOPT_TIMEOUT, 30);
        $lyricResponse2 = curl_exec($ch);
        curl_close($ch);
        $lyricResult2 = json_decode($lyricResponse2, true);
        $lyrics = convertLyricsToLrc($lyricResult2['data']['lrclist'] ?? []);
    }

    $detailUrl = "https://www.kuwo.cn/api/www/music/musicInfo?mid={$songId}&httpsStatus=1";
    $ch = curl_init();
    curl_setopt($ch, CURLOPT_URL, $detailUrl);
    curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
    curl_setopt($ch, CURLOPT_HTTPHEADER, $headers);
    curl_setopt($ch, CURLOPT_SSL_VERIFYPEER, false);
    curl_setopt($ch, CURLOPT_TIMEOUT, 30);
    $detailResponse = curl_exec($ch);
    curl_close($ch);
    $detailResult = json_decode($detailResponse, true);
    $data = $detailResult['data'] ?? [];

    return json_encode([
        'code' => 200,
        'msg' => '成功',
        'platform' => 'kuwo',
        'data' => [
            'song_id' => $songId,
            'title' => $data['name'] ?? '未知标题',
            'artist' => $data['artist'] ?? '未知艺术家',
            'album' => $data['album'] ?? '未知专辑',
            'pic' => $data['pic'] ?? '',
            'music_url' => $musicUrl,
            'lyrics' => $lyrics,
            'songTimeMinutes' => $data['songTimeMinutes'] ?? ''
        ]
    ]);
}

function parse163music($url) {
    preg_match('/[?&]id=(\d+)/', $url, $matches);
    if (empty($matches[1])) {
        preg_match('/song\?id=(\d+)/', $url, $matches);
    }
    if (empty($matches[1])) {
        preg_match('/song\/(\d+)/', $url, $matches);
    }
    if (empty($matches[1])) {
        preg_match('/#\/song\?id=(\d+)/', $url, $matches);
    }
    if (empty($matches[1])) {
        return json_encode(['code' => 400, 'msg' => '无法解析网易云音乐ID', 'data' => null]);
    }
    $songId = $matches[1];

    require_once dirname(__DIR__) . '/music_jx/getMusicapi.php';
    $api = new NeteaseMusicAPI();
    $cookieString = 'MUSIC_U=;os=pc;appver=8.9.75;';
    $cookies = [];
    try {
        $cookies = $api->loadCookieFromString($cookieString);
    } catch (Exception $e) {}

    $urlResult = $api->getMusicUrl($songId, 'lossless', $cookies);
    $musicUrl = $urlResult['data'][0]['url'] ?? '';

    $detailResult = $api->getSongDetail($songId, $cookies);
    $songName = $detailResult['songs'][0]['name'] ?? '未知标题';
    $picUrl = $detailResult['songs'][0]['al']['picUrl'] ?? '';
    $artistNames = [];
    foreach ($detailResult['songs'][0]['ar'] as $ar) {
        $artistNames[] = $ar['name'];
    }
    $artist = implode('/', $artistNames);
    $album = $detailResult['songs'][0]['al']['name'] ?? '未知专辑';

    $lyricResult = $api->getLyric($songId, $cookies);
    $lyrics = $lyricResult['lrc']['lyric'] ?? '';

    return json_encode([
        'code' => 200,
        'msg' => '成功',
        'platform' => '163music',
        'data' => [
            'song_id' => $songId,
            'title' => $songName,
            'artist' => $artist,
            'album' => $album,
            'pic' => $picUrl,
            'music_url' => $musicUrl,
            'lyrics' => $lyrics,
            'songTimeMinutes' => ''
        ]
    ]);
}

function parseQishui($url) {
    $trackId = extractQishuiId($url);
    if (empty($trackId)) {
        return json_encode(['code' => 400, 'msg' => '无法解析汽水音乐ID', 'data' => null]);
    }

    $headers = [
        'cookie: ',
        'User-Agent: Mozilla/5.0 (Linux; Android 10) AppleWebKit/537.36',
        'X-Requested-With: XMLHttpRequest',
    ];

    $ch = curl_init();
    curl_setopt($ch, CURLOPT_URL, 'https://beta-luna.douyin.com/luna/h5/seo_track?track_id=' . $trackId . '&device_platform=web');
    curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
    curl_setopt($ch, CURLOPT_HTTPHEADER, $headers);
    curl_setopt($ch, CURLOPT_SSL_VERIFYPEER, false);
    curl_setopt($ch, CURLOPT_TIMEOUT, 30);
    $response = curl_exec($ch);
    curl_close($ch);

    $result = json_decode($response, true);

    if (empty($result)) {
        return json_encode(['code' => 400, 'msg' => '汽水音乐解析失败', 'data' => null]);
    }

    $musicinfojson = $result['seo_track']['track'] ?? [];
    $musicUrl = '';
    $video_meta = [];
    $rawLyrics = $result['lyric']['content'] ?? '';

    if (!empty($result) && isset($result['track_player']['video_model'])) {
        $musicurllist = json_decode($result['track_player']['video_model'], true);
        $musicurljson = $musicurllist['video_list'][0];
        $musicUrl = $musicurljson['main_url'] ?? $musicurljson['backup_url'];
        $video_meta = $musicurljson['video_meta'] ?? [];
    } elseif (!empty($result) && isset($result['track_player']['url_player_info'])) {
        $ch = curl_init();
        curl_setopt($ch, CURLOPT_URL, $result['track_player']['url_player_info']);
        curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
        curl_setopt($ch, CURLOPT_HTTPHEADER, $headers);
        curl_setopt($ch, CURLOPT_SSL_VERIFYPEER, false);
        curl_setopt($ch, CURLOPT_TIMEOUT, 30);
        $musicurllistcurl = curl_exec($ch);
        curl_close($ch);
        $musicurllistjson = (json_decode($musicurllistcurl, true))['Result']['Data']['PlayInfoList'][0] ?? [];
        $musicUrl = $musicurllistjson['MainPlayUrl'] ?? $musicurllistjson['BackupPlayUrl'] ?? '';
    }

    $title = $musicinfojson['album']['name'] ?? '汽水音乐';
    $artist = $musicinfojson['artists'][0]['user_info']['nickname'] ?? '未知艺术家';
    $cover = $musicinfojson['artists'][0]['user_info']['medium_avatar_url']['urls'][0] ?? '';

    $lyrics = convertQishuiLyricsToLrc($rawLyrics);

    return json_encode([
        'code' => 200,
        'msg' => '成功',
        'platform' => 'qishui',
        'data' => [
            'song_id' => $trackId,
            'title' => $title,
            'artist' => $artist,
            'album' => $title,
            'pic' => $cover,
            'music_url' => $musicUrl,
            'lyrics' => $lyrics,
            'songTimeMinutes' => ''
        ]
    ]);
}

function extractQishuiId($url) {
    $query = parse_url($url, PHP_URL_QUERY);
    parse_str($query, $params);

    if (isset($params['track_id'])) {
        return $params['track_id'];
    }

    $path = parse_url($url, PHP_URL_PATH);
    if (preg_match('/\/(?:track|video)\/(\d+)/', $path, $matches)) {
        return $matches[1];
    }

    if (preg_match('/[?&]track_id=([^&]+)/', $url, $matches)) {
        return $matches[1];
    }

    $ch = curl_init();
    curl_setopt($ch, CURLOPT_URL, $url);
    curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
    curl_setopt($ch, CURLOPT_FOLLOWLOCATION, false);
    curl_setopt($ch, CURLOPT_NOBODY, true);
    curl_setopt($ch, CURLOPT_SSL_VERIFYPEER, false);
    curl_setopt($ch, CURLOPT_TIMEOUT, 10);
    curl_setopt($ch, CURLOPT_CONNECTTIMEOUT, 5);
    curl_exec($ch);
    $finalUrl = curl_getinfo($ch, CURLINFO_EFFECTIVE_URL);
    $httpCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);
    $redirectUrl = curl_getinfo($ch, CURLINFO_REDIRECT_URL);
    curl_close($ch);

    if ($redirectUrl) {
        $finalUrl = $redirectUrl;
    }

    if (!$finalUrl || $finalUrl === $url) {
        $ch = curl_init();
        curl_setopt($ch, CURLOPT_URL, $url);
        curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
        curl_setopt($ch, CURLOPT_FOLLOWLOCATION, true);
        curl_setopt($ch, CURLOPT_NOBODY, true);
        curl_setopt($ch, CURLOPT_SSL_VERIFYPEER, false);
        curl_setopt($ch, CURLOPT_TIMEOUT, 10);
        curl_setopt($ch, CURLOPT_CONNECTTIMEOUT, 5);
        curl_exec($ch);
        $finalUrl = curl_getinfo($ch, CURLINFO_EFFECTIVE_URL);
        curl_close($ch);
    }

    if ($finalUrl) {
        preg_match('/track_id=([^&]+)/', $finalUrl, $matches);
        if (!empty($matches[1])) {
            return $matches[1];
        }
    }

    return null;
}

function convertQishuiLyricsToLrc($rawLyrics) {
    if (empty($rawLyrics)) return '';

    $lrcContent = '';

    if (strpos($rawLyrics, '[') === 0) {
        $lines = explode("\n", $rawLyrics);
        foreach ($lines as $line) {
            $line = trim($line);
            if (empty($line)) continue;

            if (preg_match('/^\[(\d+),(\d+)\](.*)$/', $line, $matches)) {
                $startMs = intval($matches[1]);
                $text = $matches[3];

                $text = preg_replace('/<\d+,\d+,\d+>/', '', $text);

                if (!empty(trim($text))) {
                    $minutes = floor($startMs / 60000);
                    $seconds = floor(($startMs % 60000) / 1000);
                    $milliseconds = $startMs % 1000;
                    $timeTag = sprintf("[%02d:%02d.%03d]", $minutes, $seconds, $milliseconds);
                    $lrcContent .= $timeTag . $text . "\n";
                }
            }
        }
    }

    return $lrcContent;
}

function convertLyricsToLrc($lyricArray) {
    $lrcContent = '';
    foreach ($lyricArray as $line) {
        if (!isset($line['time']) || !isset($line['lineLyric'])) {
            continue;
        }
        $time = floatval($line['time']);
        $minutes = floor($time / 60);
        $seconds = floor($time % 60);
        $milliseconds = round(($time - floor($time)) * 1000);
        $timeFormat = sprintf("[%02d:%02d.%03d]", $minutes, $seconds, $milliseconds);
        $lrcContent .= "{$timeFormat}{$line['lineLyric']}\n";
    }
    return $lrcContent;
}
?>
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>音乐解析下载工具</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            max-width: 600px;
            margin: 0 auto;
        }
        .card {
            background: white;
            border-radius: 16px;
            padding: 30px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.2);
        }
        h1 {
            text-align: center;
            color: #333;
            margin-bottom: 30px;
            font-size: 24px;
        }
        .input-group {
            margin-bottom: 20px;
        }
        label {
            display: block;
            margin-bottom: 8px;
            color: #555;
            font-weight: 500;
        }
        input[type="text"] {
            width: 100%;
            padding: 14px 16px;
            border: 2px solid #e0e0e0;
            border-radius: 10px;
            font-size: 16px;
            transition: border-color 0.3s;
        }
        input[type="text"]:focus {
            outline: none;
            border-color: #667eea;
        }
        .btn {
            display: inline-block;
            padding: 14px 28px;
            border: none;
            border-radius: 10px;
            font-size: 16px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s;
            text-align: center;
        }
        .btn-primary {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            width: 100%;
        }
        .btn-primary:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 20px rgba(102, 126, 234, 0.4);
        }
        .btn-primary:disabled {
            opacity: 0.6;
            cursor: not-allowed;
            transform: none;
        }
        .result {
            margin-top: 30px;
            display: none;
        }
        .result.show {
            display: block;
        }
        .song-info {
            background: #f8f9fa;
            border-radius: 12px;
            padding: 20px;
            margin-bottom: 20px;
        }
        .song-cover {
            width: 100%;
            max-width: 200px;
            display: block;
            margin: 0 auto 20px;
            border-radius: 12px;
            box-shadow: 0 5px 20px rgba(0,0,0,0.1);
        }
        .info-row {
            display: flex;
            margin-bottom: 15px;
            align-items: center;
        }
        .info-row label {
            width: 80px;
            margin-bottom: 0;
            flex-shrink: 0;
        }
        .info-row input {
            flex: 1;
            padding: 10px 12px;
            border: 1px solid #ddd;
            border-radius: 8px;
            font-size: 14px;
        }
        .download-buttons {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 12px;
            margin-top: 20px;
        }
        .btn-download {
            background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
            color: white;
            padding: 12px 16px;
            font-size: 14px;
        }
        .btn-download:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(17, 153, 142, 0.4);
        }
        .btn-download.cover {
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        }
        .btn-download.cover:hover {
            box-shadow: 0 5px 15px rgba(245, 87, 108, 0.4);
        }
        .btn-download.lyrics {
            background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
        }
        .btn-download.lyrics:hover {
            box-shadow: 0 5px 15px rgba(79, 172, 254, 0.4);
        }
        .btn-download.music {
            background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);
        }
        .btn-download.music:hover {
            box-shadow: 0 5px 15px rgba(250, 112, 154, 0.4);
        }
        .btn-download.all {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            grid-column: span 3;
        }
        .btn-download.all:hover {
            box-shadow: 0 5px 20px rgba(102, 126, 234, 0.4);
        }
        .loading {
            text-align: center;
            padding: 20px;
            display: none;
        }
        .loading.show {
            display: block;
        }
        .spinner {
            width: 40px;
            height: 40px;
            border: 4px solid #f3f3f3;
            border-top: 4px solid #667eea;
            border-radius: 50%;
            animation: spin 1s linear infinite;
            margin: 0 auto 15px;
        }
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        .platform-tag {
            display: inline-block;
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 12px;
            margin-bottom: 15px;
        }
        .platform-kuwo { background: #ff6b6b; color: white; }
        .platform-163music { background: #ff4757; color: white; }
        .platform-qishui { background: #2ed573; color: white; }
        .error {
            background: #ff4757;
            color: white;
            padding: 15px;
            border-radius: 10px;
            text-align: center;
            display: none;
        }
        .error.show {
            display: block;
        }
        .hint {
            font-size: 12px;
            color: #999;
            margin-top: 8px;
        }
        .file-name-preview {
            background: #fff3cd;
            padding: 10px;
            border-radius: 8px;
            margin-top: 15px;
            font-size: 13px;
            color: #856404;
            display: none;
        }
        .file-name-preview.show {
            display: block;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="card">
            <h1>音乐解析下载工具</h1>
            <div class="input-group">
                <label for="musicUrl">音乐链接</label>
                <input type="text" id="musicUrl" placeholder="请输入酷我、网易云、抖音/汽水音乐链接" value="<?php echo htmlspecialchars($url); ?>">
                <div class="hint">支持：酷我音乐、网易云音乐、抖音/汽水音乐</div>
            </div>
            <div class="input-group">
                <label for="downloadPath">下载路径</label>
                <input type="text" id="downloadPath" placeholder="请输入保存路径（如：/Users/xxx/Music）">
                <div class="hint">服务器端将直接保存到该路径</div>
            </div>
            <button class="btn btn-primary" id="parseBtn" onclick="parseMusic()">解析音乐</button>

            <div class="loading" id="loading">
                <div class="spinner"></div>
                <div>解析中...</div>
            </div>

            <div class="error" id="error"></div>

            <div class="result" id="result">
                <div class="platform-tag" id="platformTag"></div>
                <img class="song-cover" id="songCover" src="" alt="封面">
                <div class="song-info">
                    <div class="info-row">
                        <label>歌曲名</label>
                        <input type="text" id="songTitle">
                    </div>
                    <div class="info-row">
                        <label>歌手</label>
                        <input type="text" id="songArtist">
                    </div>
                    <div class="info-row">
                        <label>专辑</label>
                        <input type="text" id="songAlbum">
                    </div>
                </div>

                <div class="file-name-preview" id="fileNamePreview">
                    文件命名：<span id="fileName"></span>
                </div>

                <div class="download-buttons">
                    <button class="btn btn-download music" onclick="downloadMusic()">下载歌曲</button>
                    <button class="btn btn-download lyrics" onclick="downloadLyrics()">下载歌词</button>
                    <button class="btn btn-download cover" onclick="downloadCover()">下载封面</button>
                    <button class="btn btn-download all" onclick="downloadAll()">一键下载全部</button>
                </div>
            </div>
        </div>
    </div>

    <script>
        let musicData = null;

        function parseMusic() {
            const url = document.getElementById('musicUrl').value.trim();
            if (!url) {
                showError('请输入音乐链接');
                return;
            }

            document.getElementById('loading').classList.add('show');
            document.getElementById('error').classList.remove('show');
            document.getElementById('result').classList.remove('show');
            document.getElementById('parseBtn').disabled = true;

            fetch('?action=parse&url=' + encodeURIComponent(url))
                .then(response => response.json())
                .then(data => {
                    document.getElementById('loading').classList.remove('show');
                    document.getElementById('parseBtn').disabled = false;

                    if (data.code === 200) {
                        musicData = data.data;
                        musicData.platform = data.platform;
                        showResult(data);
                    } else {
                        showError(data.msg || '解析失败');
                    }
                })
                .catch(err => {
                    document.getElementById('loading').classList.remove('show');
                    document.getElementById('parseBtn').disabled = false;
                    showError('解析出错: ' + err.message);
                });
        }

        function showResult(data) {
            document.getElementById('result').classList.add('show');

            document.getElementById('platformTag').textContent = getPlatformName(data.platform);
            document.getElementById('platformTag').className = 'platform-tag platform-' + data.platform;

            document.getElementById('songCover').src = data.data.pic || 'data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200" viewBox="0 0 200 200"><rect fill="#ddd" width="200" height="200"/><text x="50%" y="50%" dominant-baseline="middle" text-anchor="middle" fill="#999">无封面</text></svg>';
            document.getElementById('songTitle').value = data.data.title || '';
            document.getElementById('songArtist').value = data.data.artist || '';
            document.getElementById('songAlbum').value = data.data.album || '';

            updateFileNamePreview();
        }

        function getPlatformName(platform) {
            const names = {
                'kuwo': '酷我音乐',
                '163music': '网易云音乐',
                'qishui': '汽水音乐'
            };
            return names[platform] || platform;
        }

        function getFileName(suffix) {
            const title = document.getElementById('songTitle').value.trim() || '未知歌曲';
            const artist = document.getElementById('songArtist').value.trim() || '未知歌手';
            return title + '-' + artist + suffix;
        }

        function updateFileNamePreview() {
            const title = document.getElementById('songTitle').value.trim();
            const artist = document.getElementById('songArtist').value.trim();
            if (title && artist) {
                document.getElementById('fileNamePreview').classList.add('show');
                document.getElementById('fileName').textContent =
                    title + '-' + artist + '.mp3 / ' + title + '-' + artist + '.lrc / ' + title + '-' + artist + '.jpg';
            } else {
                document.getElementById('fileNamePreview').classList.remove('show');
            }
        }

        document.getElementById('songTitle').addEventListener('input', updateFileNamePreview);
        document.getElementById('songArtist').addEventListener('input', updateFileNamePreview);

        function downloadMusic() {
            serverDownload('music');
        }

        function downloadLyrics() {
            serverDownload('lyrics');
        }

        function downloadCover() {
            serverDownload('cover');
        }

        function downloadAll() {
            serverDownload('all');
        }

        function serverDownload(type) {
            if (!musicData) {
                alert('请先解析音乐');
                return;
            }

            const downloadPath = document.getElementById('downloadPath').value.trim();
            if (!downloadPath) {
                alert('请设置下载路径');
                document.getElementById('downloadPath').focus();
                return;
            }

            const formData = new FormData();
            formData.append('type', type);
            formData.append('title', document.getElementById('songTitle').value || musicData.title);
            formData.append('artist', document.getElementById('songArtist').value || musicData.artist);
            formData.append('downloadPath', downloadPath);
            formData.append('musicUrl', musicData.music_url || '');
            formData.append('lyrics', musicData.lyrics || '');
            formData.append('coverUrl', musicData.pic || '');

            const btnText = {
                'music': '下载歌曲',
                'lyrics': '下载歌词',
                'cover': '下载封面',
                'all': '一键下载全部'
            };

            const allBtns = [
                { el: document.querySelector('.download-buttons .btn.music'), text: '下载歌曲' },
                { el: document.querySelector('.download-buttons .btn.lyrics'), text: '下载歌词' },
                { el: document.querySelector('.download-buttons .btn.cover'), text: '下载封面' },
                { el: document.querySelector('.download-buttons .btn.all'), text: '一键下载全部' }
            ];

            allBtns.forEach(({ el }) => {
                if (el) {
                    el.disabled = true;
                    el.textContent = '下载中...';
                }
            });

            fetch('?action=download', {
                method: 'POST',
                body: formData
            })
                .then(response => response.json())
                .then(data => {
                    allBtns.forEach(({ el, text }) => {
                        if (el) {
                            el.disabled = false;
                            el.textContent = text;
                        }
                    });
                    if (data.code === 200) {
                        alert('下载成功！\n保存到：\n' + (data.files || []).join('\n'));
                    } else {
                        alert('下载失败：' + data.msg);
                    }
                })
                .catch(err => {
                    allBtns.forEach(({ el, text }) => {
                        if (el) {
                            el.disabled = false;
                            el.textContent = text;
                        }
                    });
                    console.error('Download error:', err);
                    alert('下载出错，请检查网络或下载路径');
                });
        }

        function showError(msg) {
            const errorEl = document.getElementById('error');
            errorEl.textContent = msg;
            errorEl.classList.add('show');
        }

        <?php if (!empty($url)): ?>
        window.onload = function() {
            parseMusic();
        };
        <?php endif; ?>
    </script>
</body>
</html>
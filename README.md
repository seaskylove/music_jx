# 音乐解析API (Python版)

# ！声明 ！
本项目为开源软件，遵循MIT许可证。任何个人或组织均可自由使用、修改和分发本项目的源代码。然而，我们明确声明，本项目及其任何衍生作品不得用于任何商业或付费项目。任何违反此声明的行为都将被视为对本项目许可证的侵犯。我们鼓励大家在遵守开源精神和许可证的前提下，积极贡献和分享代码。

## 🚀 项目简介
本工具用于解析音乐真实链接，获取音乐的详细信息，如音乐地址、封面图、作者信息等。

## 功能特点
- 支持多种音乐平台的链接解析（酷我音乐、网易云音乐、汽水音乐）
- 快速获取音乐相关信息
- 返回结构化的 JSON 数据
- 提供美观的 Web 界面
- 支持歌曲、歌词、封面的批量下载

## 📦 安装与部署

### 1. 下载代码
```
git clone https://github.com/jiuhunwl/music_jx.git

cd music_jx
```

### 2. 安装依赖
```bash
pip install -r requirements.txt
```

### 3. 启动服务
```bash
python app.py
```

服务默认运行在 `http://0.0.0.0:5000`，你可以通过浏览器访问该地址使用 Web 界面。

## 🔌 API 接口

### 统一解析接口
**接口地址**: `/api/parse`  
**请求方式**: GET / POST  
**请求参数**:
| 参数名 | 类型 | 描述 | 是否必填 |
| ---- | ---- | ---- | ---- |
| url | 字符串 | 音乐链接 | 是 |
| level | 字符串 | 音质等级（仅网易云有效） | 否 |

### 各平台单独接口
- 网易云音乐: `/api/netease`
- 酷我音乐: `/api/kuwo`
- 汽水音乐: `/api/qishui`

### 请求示例
```plaintext
GET http://localhost:5000/api/parse?url=https://www.kuwo.cn/play_detail/382383309
```

### 请求结果
```plaintext
{
    "code": 200,
    "message": "成功",
    "platform": "kuwo",
    "data": {
        "song_id": "382383309",
        "title": "情没有对错",
        "artist": "鱼蛋",
        "album": "情没有对错",
        "pic": "https://img2.kuwo.cn/star/albumcover/500/s4s57/45/4185451017.png",
        "releaseDate": "2024-06-18",
        "albumpic": "https://img2.kuwo.cn/star/albumcover/500/s4s57/45/4185451017.png",
        "songTimeMinutes": "04:17",
        "pic120": "https://img2.kuwo.cn/star/albumcover/120/s4s57/45/4185451017.png",
        "albuminfo": "缘分哪有对或错\n前路纵冷冷的过\n没法潇洒怎么经起 这风浪",
        "music_url": "https://er-sycdn.kuwo.cn/...",
        "lyrics_url": "[00:00.160]情没有对错 - 鱼蛋\n..."
    }
}
```

## 📁 项目结构
```
music_jx/
├── app.py                  # 主 Flask 应用
├── netease_music.py        # 网易云音乐解析模块
├── kuwo_music.py           # 酷我音乐解析模块
├── qishui_music.py         # 汽水音乐解析模块
├── requirements.txt        # 依赖包列表
├── templates/
│   └── index.html         # Web 界面
└── README.md              # 项目说明
```

## 📮 联系我们
**作者**：JH-Ahua
**接口演示官网**：[https://api.bugpk.com/](https://api.bugpk.com/)
**反馈邮箱**：[admin@bugpk.com](mailto:admin@bugpk.com)
**GitHub**：[https://github.com/jiuhunwl](https://github.com/jiuhunwl)

# Bilibili Downloader 参考文档

## 目录结构

```
bilibili-downloader/
├── SKILL.md          # 技能配置和使用说明
├── scripts/          # 脚本目录
│   ├── bilibili_downloader.py  # 核心下载和截图功能
│   ├── chat_handler.py         # 用户对话处理
│   └── time_parser.py          # 自然语言时间解析
└── reference/        # 参考文档目录
    └── README.md     # 本参考文档
```

## 脚本说明

### bilibili_downloader.py
- 核心功能：视频下载、截图、转码
- 支持格式：4K、1080P、720P 等
- 自动转码：检测并转码 AV1/HEVC 等不兼容编码

### chat_handler.py
- 功能：处理用户输入和对话流程
- 流程：获取视频链接 → 获取 Cookie → 下载视频 → 截图操作
- 支持跨平台：Windows、macOS

### time_parser.py
- 功能：解析自然语言时间表达式
- 支持格式：
  - "26分26秒" → "26:26"
  - "1小时30分" → "1:30:00"
  - "15秒" → "15"
  - 标准格式："00:07:48"、"7:48"、"468"

## 使用方法

1. 触发技能：输入"下载b站"等关键词
2. 提供视频链接
3. 提供 Cookie 信息
4. 等待视频下载完成
5. 选择是否需要截图
6. 选择截图模式并提供参数

## 注意事项

1. 请确保只下载自己拥有版权或获得授权的内容
2. Cookie 具有时效性，过期后需要重新获取
3. 部分视频可能需要 B 站大会员权限
4. 下载和转码过程可能需要较长时间
5. 截图功能需要 FFmpeg 支持

## 依赖要求

- Python 3.8+
- yt-dlp
- FFmpeg
- Cookie-Editor 浏览器插件（用于获取 Cookie）
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import subprocess
import argparse
import json
from datetime import datetime
from pathlib import Path


def setup_environment():
    """设置环境变量，确保能找到ffmpeg和yt-dlp"""
    current_path = os.environ.get('PATH', '')
    
    ffmpeg_paths = [
        r"C:\ffmpeg\bin\ffmpeg.exe",
        r"C:\Program Files\ffmpeg\bin\ffmpeg.exe",
        r"C:\Program Files (x86)\ffmpeg\bin\ffmpeg.exe",
        os.path.expanduser(r"~\ffmpeg\bin\ffmpeg.exe"),
        r"D:\ffmpeg\bin\ffmpeg.exe",
        r"E:\ffmpeg\bin\ffmpeg.exe",
        r"D:\node_modules\ffmpeg-7.1.1-essentials_build\bin\ffmpeg.exe",
    ]
    
    for ffmpeg_path in ffmpeg_paths:
        ffmpeg_dir = str(Path(ffmpeg_path).parent)
        if os.path.exists(ffmpeg_path):
            if ffmpeg_dir not in current_path:
                os.environ['PATH'] = ffmpeg_dir + ';' + current_path
            break


setup_environment()


def convert_cookies_to_netscape(json_file, netscape_file):
    """将JSON格式cookie转换为Netscape格式"""
    try:
        with open(json_file, 'r', encoding='utf-8') as f:
            cookies = json.load(f)
        
        lines = ["# Netscape HTTP Cookie File", ""]
        
        for cookie in cookies:
            domain = cookie.get('domain', '')
            if domain.startswith('.'):
                domain_flag = 'TRUE'
            else:
                domain_flag = 'FALSE'
            
            path = cookie.get('path', '/')
            secure = 'TRUE' if cookie.get('secure', False) else 'FALSE'
            
            expires = int(cookie.get('expirationDate', 0)) if cookie.get('expirationDate') else 0
            name = cookie.get('name', '')
            value = cookie.get('value', '')
            
            lines.append(f"{domain}\t{domain_flag}\t{path}\t{secure}\t{expires}\t{name}\t{value}")
        
        with open(netscape_file, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))
        
        return True
    except Exception as e:
        print(f"转换cookie失败: {e}")
        return False


class BilibiliDownloader:
    def __init__(self, output_dir="downloads", cookie_file=None):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.cookie_file = cookie_file
        self.cookies = None
        
        self.ffmpeg_path = None
        self.ffprobe_path = None
        self.ytdlp_path = None
        self.find_tools()
    
    def find_tools(self):
        """查找ffmpeg、ffprobe和yt-dlp的路径"""
        import shutil
        
        ffmpeg_paths = [
            r"C:\ffmpeg\bin\ffmpeg.exe",
            r"C:\Program Files\ffmpeg\bin\ffmpeg.exe",
            r"C:\Program Files (x86)\ffmpeg\bin\ffmpeg.exe",
            os.path.expanduser(r"~\ffmpeg\bin\ffmpeg.exe"),
            r"D:\ffmpeg\bin\ffmpeg.exe",
            r"E:\ffmpeg\bin\ffmpeg.exe",
            r"D:\node_modules\ffmpeg-7.1.1-essentials_build\bin\ffmpeg.exe",
        ]
        
        self.ffmpeg_path = shutil.which('ffmpeg')
        if not self.ffmpeg_path:
            for path in ffmpeg_paths:
                if os.path.exists(path):
                    self.ffmpeg_path = path
                    break
        
        self.ffprobe_path = shutil.which('ffprobe')
        if not self.ffprobe_path and self.ffmpeg_path:
            ffprobe_path = str(Path(self.ffmpeg_path).parent / 'ffprobe.exe')
            if os.path.exists(ffprobe_path):
                self.ffprobe_path = ffprobe_path
        
        self.ytdlp_path = shutil.which('yt-dlp')
        if not self.ytdlp_path:
            try:
                result = subprocess.run(['python', '-m', 'yt_dlp', '--version'], 
                                       capture_output=True, text=True, timeout=10)
                if result.returncode == 0:
                    self.ytdlp_path = 'python -m yt_dlp'
            except:
                pass
    
    def check_dependencies(self):
        """检查必要的依赖是否安装"""
        missing = []
        
        print(f"ffmpeg: {self.ffmpeg_path}")
        print(f"ffprobe: {self.ffprobe_path}")
        print(f"yt-dlp: {self.ytdlp_path}")
        
        if not self.ffmpeg_path:
            missing.append('ffmpeg')
        if not self.ffprobe_path:
            missing.append('ffprobe')
        if not self.ytdlp_path:
            missing.append('yt-dlp')
        
        if missing:
            print(f"\n错误: 缺少必要的依赖: {', '.join(missing)}")
            print("请安装以下工具:")
            print("  - yt-dlp: pip install yt-dlp")
            print("  - ffmpeg: https://ffmpeg.org/download.html")
            return False
        return True
    
    def load_cookies(self):
        """加载cookie文件，支持JSON和Netscape格式"""
        if not self.cookie_file or not Path(self.cookie_file).exists():
            return False
        
        try:
            cookie_path = Path(self.cookie_file)
            
            with open(self.cookie_file, 'r', encoding='utf-8') as f:
                content = f.read(100).strip()
            
            if content.startswith('# Netscape HTTP Cookie File'):
                print(f"已加载cookie文件: {self.cookie_file}")
                return True
            elif content.startswith('['):
                print(f"检测到JSON格式cookie，正在转换...")
                netscape_cookies = str(cookie_path).replace('.txt', '_netscape.txt').replace('.json', '_netscape.txt')
                if convert_cookies_to_netscape(str(cookie_path), netscape_cookies):
                    self.cookie_file = netscape_cookies
                    print(f"已转换cookie为Netscape格式: {self.cookie_file}")
                    return True
            else:
                print(f"警告: cookie文件格式不正确: {content[:50]}")
            return False
        except Exception as e:
            print(f"加载cookie失败: {e}")
            return False
    
    def get_ytdlp_cmd(self):
        """获取yt-dlp命令列表"""
        if self.ytdlp_path == 'python -m yt_dlp':
            return ['python', '-m', 'yt_dlp']
        return [self.ytdlp_path]
    
    def transcode_video(self, input_path, output_path=None, vcodec='h264', acodec='aac'):
        """转码视频为通用格式"""
        if output_path is None:
            output_path = str(input_path).replace('.mp4', '_compatible.mp4')
        
        input_path = Path(input_path)
        output_path = Path(output_path)
        
        print(f"\n正在转码视频: {input_path.name}")
        print(f"  输出格式: H.264 + AAC (通用兼容性)")
        print(f"  提示: 转码可能需要几分钟到十几分钟，请耐心等待...")
        
        cmd = [
            self.ffmpeg_path,
            '-i', str(input_path),
            '-c:v', vcodec,
            '-c:a', acodec,
            '-preset', 'medium',
            '-crf', '23',
            '-movflags', '+faststart',
            '-y',
            str(output_path)
        ]
        
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1
        )
        
        for line in iter(process.stdout.readline, ''):
            line = line.strip()
            if line and ('frame=' in line or 'time=' in line or 'bitrate=' in line):
                print(f"  转码进度: {line[:80]}")
        
        process.wait()
        
        if process.returncode == 0:
            if output_path.exists():
                new_size = output_path.stat().st_size
                print(f"\n✅ 转码完成: {output_path.name}")
                print(f"   大小: {new_size / (1024*1024):.2f} MB")
                
                if input_path.exists() and str(input_path) != str(output_path):
                    input_path.unlink()
                    print(f"   已删除原始文件")
                
                return str(output_path)
        else:
            print(f"\n❌ 转码失败")
            return None
        
        return None
    
    def get_video_info(self, video_path):
        """获取视频编码和时长信息"""
        try:
            cmd = [
                self.ffprobe_path,
                '-v', 'error',
                '-show_entries', 'format=format_name,codec_name,width,height,duration',
                '-of', 'json',
                video_path
            ]
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            info = json.loads(result.stdout)
            return info
        except Exception as e:
            print(f"获取视频信息失败: {e}")
            return None
    
    def need_transcode(self, video_path):
        """检查是否需要转码"""
        info = self.get_video_info(video_path)
        if not info:
            return False
        
        format_info = info.get('format', {})
        codec_name = format_info.get('codec_name', '')
        
        need_codecs = ['av1', 'hevc', 'av01']
        if codec_name.lower() in need_codecs:
            return True, codec_name.upper()
        return False, codec_name.upper()
    
    def parse_timestamp(self, timestamp_str):
        """解析时间戳字符串（支持多种格式）
        
        支持格式:
        - "468" -> 468秒
        - "7:48" -> 7分48秒 = 468秒
        - "00:07:48" -> 7分48秒 = 468秒
        - "1:30:45" -> 1小时30分45秒 = 5445秒
        """
        timestamp_str = timestamp_str.strip()
        
        if ':' in timestamp_str:
            parts = timestamp_str.split(':')
            if len(parts) == 3:
                h, m, s = int(parts[0]), int(parts[1]), int(parts[2])
                return h * 3600 + m * 60 + s
            elif len(parts) == 2:
                m, s = int(parts[0]), int(parts[1])
                return m * 60 + s
        else:
            return int(timestamp_str)
    
    def format_timestamp(self, seconds):
        """将秒数格式化为 HH:MM:SS"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    
    def download_video(self, url, quality='best', transcode=True):
        """下载视频"""
        output_template = str(self.output_dir / '%(title)s_%(height)s.%(ext)s')
        
        cmd = self.get_ytdlp_cmd()
        
        if quality == '4k' or quality == '2160':
            cmd.extend([
                '-f', 'bestvideo[height<=2160][vcodec^=avc]+bestaudio/bestvideo[height<=2160]+bestaudio/best[height<=2160]',
            ])
        elif quality == '1080':
            cmd.extend([
                '-f', 'bestvideo[height<=1080][vcodec^=avc]+bestaudio/bestvideo[height<=1080]+bestaudio/best[height<=1080]',
            ])
        elif quality == '720':
            cmd.extend([
                '-f', 'bestvideo[height<=720][vcodec^=avc]+bestaudio/bestvideo[height<=720]+bestaudio/best[height<=720]',
            ])
        else:
            cmd.extend([
                '-f', 'bestvideo[height<=2160][vcodec^=avc]+bestaudio/bestvideo[height<=2160]+bestaudio/best',
            ])
        
        cmd.extend([
            '--merge-output-format', 'mp4',
            '--output', output_template,
            '--no-playlist',
            '--geo-bypass',
            url
        ])
        
        if self.cookie_file:
            cmd.insert(1, '--cookies')
            cmd.insert(2, self.cookie_file)
            print(f"使用cookie文件: {self.cookie_file}")
        
        try:
            print(f"\n开始下载视频 (质量: {quality})...")
            print(f"视频链接: {url}")
            print(f"提示: 首次运行需要获取视频信息，请耐心等待...\n")
            
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1
            )
            
            output_lines = []
            for line in iter(process.stdout.readline, ''):
                line = line.strip()
                if line:
                    output_lines.append(line)
                    if '[download]' in line or '%' in line:
                        print(line)
                    elif 'ETA' in line or 'of' in line.lower() or 'Destination' in line:
                        print(line)
            
            process.wait()
            result_stdout = '\n'.join(output_lines)
            
            if process.returncode == 0:
                video_files = list(self.output_dir.glob("*.mp4"))
                if video_files:
                    video_path = max(video_files, key=os.path.getctime)
                    original_size = video_path.stat().st_size
                    print(f"\n✅ 下载完成: {video_path.name} ({original_size / (1024*1024):.2f} MB)")
                    print(f"视频路径: {video_path.absolute()}")
                    
                    if transcode:
                        need, codec = self.need_transcode(video_path)
                        if need:
                            print(f"检测到编码: {codec}，正在转码为通用格式...")
                            new_path = self.transcode_video(str(video_path))
                            if new_path:
                                return new_path
                            else:
                                print("⚠️ 转码失败，保留原始文件")
                                return str(video_path)
                        else:
                            print(f"视频编码: {codec}，无需转码")
                            return str(video_path)
                    else:
                        return str(video_path)
            else:
                print(f"\n下载失败 (返回码: {process.returncode})")
                if result_stdout:
                    if "Sign in" in result_stdout or "login" in result_stdout.lower():
                        print("错误: 需要登录才能下载此视频")
                    elif "This video is not available" in result_stdout or "not available" in result_stdout.lower():
                        print("错误: 视频不可用，可能需要大会员权限")
                    elif "Unable to download webpage" in result_stdout:
                        print("错误: 无法访问视频页面，请检查cookie是否有效")
                    else:
                        print(f"错误信息: {result_stdout[-500:]}")
                return None
                
        except subprocess.TimeoutExpired:
            print(f"下载超时 (超过1小时)")
            return None
        except Exception as e:
            print(f"下载异常: {e}")
            return None
    
    def capture_screenshots(self, video_path, fixed_timestamps=None, interval_seconds=None, 
                           output_dir=None, scale="3840:2160"):
        """从视频中提取截图
        
        Args:
            video_path: 视频文件路径
            fixed_timestamps: 固定时间点列表（秒或时间格式 "HH:MM:SS"）
            interval_seconds: 固定间隔（秒）
            output_dir: 输出目录
            scale: 截图分辨率
        """
        if output_dir is None:
            output_dir = self.output_dir / "screenshots"
        
        output_dir = Path(output_dir)
        output_dir.mkdir(exist_ok=True)
        
        if not os.path.exists(video_path):
            print(f"错误: 视频文件不存在: {video_path}")
            return False
        
        try:
            info = self.get_video_info(video_path)
            if not info:
                return False
            
            duration = float(info['format']['duration'])
            width = info.get('format', {}).get('width', '?')
            height = info.get('format', {}).get('height', '?')
            codec = info.get('format', {}).get('codec_name', '?')
            
            print(f"\n视频信息:")
            print(f"  时长: {self.format_timestamp(duration)} ({duration:.2f}秒)")
            print(f"  分辨率: {width}x{height}")
            print(f"  编码: {codec}")
            print(f"  截图分辨率: {scale}")
            
            timestamps = []
            
            if fixed_timestamps and len(fixed_timestamps) > 0:
                print(f"\n固定时间点截图模式:")
                for ts in fixed_timestamps:
                    seconds = self.parse_timestamp(ts)
                    if 0 <= seconds <= duration:
                        timestamps.append(seconds)
                        print(f"  + {ts} -> {self.format_timestamp(seconds)}")
                    else:
                        print(f"  ⚠ {ts} 超出视频时长范围，已跳过")
            elif interval_seconds and interval_seconds > 0:
                print(f"\n等间隔截图模式:")
                print(f"  间隔: {interval_seconds}秒 ({interval_seconds // 60}分钟)")
                current_time = 0
                while current_time < duration:
                    timestamps.append(current_time)
                    current_time += interval_seconds
                print(f"  将生成 {len(timestamps)} 张截图")
            else:
                print(f"\n错误: 请指定固定时间点 (--timestamps) 或间隔 (--interval)")
                return False
            
            if not timestamps:
                print("错误: 没有有效的截图时间点")
                return False
            
            print(f"\n开始生成截图...")
            video_name = Path(video_path).stem
            
            success_count = 0
            for i, timestamp in enumerate(timestamps, 1):
                time_str = self.format_timestamp(timestamp)
                output_file = output_dir / f"{video_name}_screenshot_{i:03d}_{time_str.replace(':', '-')}.png"
                
                cmd = [
                    self.ffmpeg_path,
                    '-ss', str(timestamp),
                    '-i', video_path,
                    '-vframes', '1',
                ]
                
                if scale and scale != "original":
                    cmd.extend(['-vf', f'scale={scale}'])
                
                cmd.extend([
                    '-q:v', '2',
                    '-y',
                    str(output_file)
                ])
                
                try:
                    result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
                    if result.returncode == 0 and output_file.exists():
                        file_size = output_file.stat().st_size
                        print(f"  ✅ [{i}/{len(timestamps)}] {output_file.name} ({file_size}字节)")
                        success_count += 1
                    else:
                        print(f"  ❌ [{i}/{len(timestamps)}] 时间点 {time_str} 截图失败")
                        if result.stderr:
                            error = result.stderr.strip()
                            if 'invalid' in error.lower() or 'out of range' in error.lower():
                                print(f"     时间点超出范围")
                except subprocess.TimeoutExpired:
                    print(f"  ❌ [{i}/{len(timestamps)}] 时间点 {time_str} 截图超时")
                except Exception as e:
                    print(f"  ❌ [{i}/{len(timestamps)}] 错误: {e}")
            
            print(f"\n✅ 截图完成! 成功: {success_count}/{len(timestamps)}")
            print(f"截图保存在: {output_dir}")
            return True
            
        except Exception as e:
            print(f"获取视频信息失败: {e}")
            return False


def main():
    parser = argparse.ArgumentParser(description='B站视频下载和截图工具', formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('url', nargs='?', help='B站视频链接')
    parser.add_argument('--download-only', action='store_true', help='仅下载视频，不截图')
    parser.add_argument('--screenshot-only', action='store_true', help='仅截图，需要提供视频文件路径')
    parser.add_argument('--video-file', help='视频文件路径(截图模式使用)')
    parser.add_argument('--quality', default='4k', help='视频质量 (4k, 2160, 1080, 720, best), 默认为4k')
    parser.add_argument('--interval', type=int, default=None, help='截图间隔(秒)，例如 600 表示每10分钟截一张')
    parser.add_argument('--timestamps', nargs='+', default=None, 
                       help='固定时间点截图，支持格式: 468, 7:48, 00:07:48, 1:30:45')
    parser.add_argument('--output', default='downloads', help='输出目录, 默认为downloads')
    parser.add_argument('--cookie', default='cookie.txt', help='cookie文件路径')
    parser.add_argument('--scale', default='3840:2160', help='截图分辨率, 默认为3840:2160 (4K)')
    parser.add_argument('--no-transcode', action='store_true', help='不转码，直接下载原始格式')
    
    args = parser.parse_args()
    
    downloader = BilibiliDownloader(args.output, args.cookie)
    
    if not downloader.check_dependencies():
        return
    
    downloader.load_cookies()
    
    if args.screenshot_only:
        if not args.video_file or not os.path.exists(args.video_file):
            print("错误: 截图模式需要提供有效的视频文件路径")
            print("示例: python bilibili_screenshot.py --screenshot-only --video-file downloads\\video.mp4")
            return
        
        downloader.capture_screenshots(
            args.video_file,
            fixed_timestamps=args.timestamps,
            interval_seconds=args.interval,
            scale=args.scale
        )
        return
    
    if not args.url:
        parser.print_help()
        print("\n使用示例:")
        print("=" * 60)
        print("【一步完成】下载视频 + 截图")
        print("  python bilibili_screenshot.py \"https://www.bilibili.com/bangumi/play/ep1231575\"")
        print("  python bilibili_screenshot.py \"https://www.bilibili.com/bangumi/play/ep1231575\" --timestamps 00:07:48 00:15:30 01:30:00")
        print("  python bilibili_screenshot.py \"https://www.bilibili.com/bangumi/play/ep1231575\" --interval 600")
        print()
        print("【两步完成】先下载，再截图")
        print("  # 步骤1: 下载视频")
        print("  python bilibili_screenshot.py \"https://www.bilibili.com/bangumi/play/ep1231575\" --download-only")
        print()
        print("  # 步骤2: 截图（使用刚下载的视频）")
        print("  python bilibili_screenshot.py --screenshot-only --video-file downloads\\凡人修仙传第167集_2160.mp4 --timestamps 00:07:48")
        print()
        print("【时间点格式】")
        print("  --timestamps 468          (秒)")
        print("  --timestamps 7:48         (分:秒)")
        print("  --timestamps 00:07:48     (时:分:秒)")
        print("  --timestamps 1:30:45      (时:分:秒)")
        print("=" * 60)
        return
    
    video_path = downloader.download_video(args.url, args.quality, transcode=not args.no_transcode)
    
    if video_path and not args.download_only:
        print("\n" + "=" * 60)
        print("开始截图...")
        downloader.capture_screenshots(
            video_path,
            fixed_timestamps=args.timestamps,
            interval_seconds=args.interval,
            scale=args.scale
        )


if __name__ == "__main__":
    main()

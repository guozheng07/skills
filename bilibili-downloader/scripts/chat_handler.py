#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import json
import argparse
from pathlib import Path

# 添加脚本目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from bilibili_downloader import BilibiliDownloader
from time_parser import parse_natural_language_time
from dialog_agent import DialogAgent

class ChatHandler:
    def __init__(self):
        self.video_url = None
        self.cookie_data = None
        self.downloader = None
        self.video_path = None
        self.output_dir = self.get_default_output_dir()
        self.agent = DialogAgent()
    
    def get_default_output_dir(self):
        """获取默认输出目录（桌面）"""
        if sys.platform == 'win32':
            desktop = Path.home() / 'Desktop'
        else:  # macOS
            desktop = Path.home() / 'Desktop'
        output_dir = desktop / 'bilibili_downloads'
        output_dir.mkdir(exist_ok=True)
        return str(output_dir)
    
    def save_cookie(self, cookie_json):
        """保存Cookie到文件"""
        cookie_file = Path(self.output_dir) / 'cookie.txt'
        try:
            # 确保cookie_json是有效的JSON
            if isinstance(cookie_json, str):
                try:
                    cookies = json.loads(cookie_json)
                except json.JSONDecodeError:
                    # 如果不是有效的JSON，尝试解析为列表
                    cookies = cookie_json
            else:
                cookies = cookie_json
            
            with open(cookie_file, 'w', encoding='utf-8') as f:
                if isinstance(cookies, list):
                    json.dump(cookies, f, ensure_ascii=False, indent=2)
                else:
                    f.write(str(cookies))
            return str(cookie_file)
        except Exception as e:
            print(f"保存Cookie失败: {e}")
            return None
    
    def process_video_url(self, url):
        """处理视频链接"""
        self.video_url = url
        print(f"视频链接: {url}")
        return True
    
    def process_cookie(self, cookie_json):
        """处理Cookie信息"""
        self.cookie_data = cookie_json
        cookie_file = self.save_cookie(cookie_json)
        if not cookie_file:
            print("错误: Cookie保存失败")
            return False
        
        # 初始化下载器
        self.downloader = BilibiliDownloader(self.output_dir, cookie_file)
        
        # 检查依赖
        if not self.downloader.check_dependencies():
            print("错误: 缺少必要的依赖")
            return False
        
        # 加载Cookie
        if not self.downloader.load_cookies():
            print("警告: Cookie加载失败，可能无法访问会员内容")
        
        return True
    
    def download_video(self):
        """下载视频"""
        if not self.video_url or not self.downloader:
            print("错误: 缺少视频链接或下载器未初始化")
            return False
        
        print("\n开始下载视频...")
        print(f"默认下载路径: {self.output_dir}")
        
        # 默认下载最高清视频
        self.video_path = self.downloader.download_video(self.video_url, quality='4k')
        
        if self.video_path:
            print(f"\n✅ 视频下载完成！")
            print(f"视频保存位置: {self.video_path}")
            return True
        else:
            print("\n❌ 视频下载失败")
            return False
    
    def process_screenshot_request(self, user_input):
        """处理截图请求"""
        if not self.video_path:
            print("错误: 视频未下载完成")
            return False
        
        # 使用对话代理理解用户意图
        intent = self.agent.understand_intent(user_input)
        
        if intent == 'screenshot_fixed_time':
            # 提取时间点信息
            timestamps = self.agent.extract_time(user_input)
            if timestamps:
                print(f"\n开始固定时间点截图...")
                success = self.downloader.capture_screenshots(
                    self.video_path,
                    fixed_timestamps=timestamps
                )
                if success:
                    screenshots_dir = Path(self.output_dir) / 'screenshots'
                    print(f"✅ 截图完成！")
                    print(f"截图保存位置: {screenshots_dir}")
                return success
            else:
                print("错误: 无法解析时间点")
                return False
        
        elif intent == 'screenshot_interval':
            # 提取时间间隔
            interval_seconds = self.agent.extract_interval(user_input)
            if interval_seconds:
                print(f"\n开始等间隔截图...")
                success = self.downloader.capture_screenshots(
                    self.video_path,
                    interval_seconds=interval_seconds
                )
                if success:
                    screenshots_dir = Path(self.output_dir) / 'screenshots'
                    print(f"✅ 截图完成！")
                    print(f"截图保存位置: {screenshots_dir}")
                return success
            else:
                print("错误: 无法解析时间间隔")
                return False
        
        elif intent == 'screenshot_generic':
            # 通用截图请求，默认在开头截图
            print(f"\n开始默认截图...")
            success = self.downloader.capture_screenshots(
                self.video_path,
                fixed_timestamps=['0']
            )
            if success:
                screenshots_dir = Path(self.output_dir) / 'screenshots'
                print(f"✅ 截图完成！")
                print(f"截图保存位置: {screenshots_dir}")
            return success
        
        else:
            print("错误: 无法解析截图请求")
            print("提示: 请使用以下格式之一:")
            print("1. 固定时间点截图：例如'对5分05秒的视频进行截图'")
            print("2. 等间隔截图：例如'每隔10分钟截图'")
            return False
    
    def run_workflow(self):
        """运行完整工作流程"""
        # 解析命令行参数
        parser = argparse.ArgumentParser(description='B站视频下载和截图工具')
        parser.add_argument('--url', help='B站视频链接')
        args = parser.parse_args()
        
        # 步骤1: 获取视频链接
        video_url = None
        
        # 方法1: 从命令行参数获取
        if args.url:
            video_url = args.url.strip()
            print(f"从命令行获取视频链接: {video_url}")
        # 方法2: 从标准输入获取（管道传递）
        elif not sys.stdin.isatty():
            video_url = sys.stdin.read().strip()
            print(f"从标准输入获取视频链接: {video_url}")
        # 方法3: 交互式输入
        else:
            print("请提供B站视频链接:")
            video_url = input().strip()
        
        if not video_url:
            print("错误: 视频链接不能为空")
            return
        
        if not self.process_video_url(video_url):
            return
        
        # 步骤2: 询问是否需要下载大会员视频
        print("\n是否需要下载大会员视频（最高分辨率）？(是/否)")
        vip_choice = input().strip().lower()
        need_cookie = vip_choice in ['是', 'y', 'yes']
        
        # 步骤3: 根据用户选择决定是否获取Cookie
        cookie_file = None
        if need_cookie:
            print("\n请提供B站Cookie信息（支持JSON、Header String、Netscape格式）:")
            print("\n如果您不知道如何获取Cookie，可以按照以下步骤操作:")
            print("1. 使用Chrome、Edge或Firefox浏览器访问B站并登录您的账号")
            print("2. 安装Cookie-Editor浏览器插件:")
            print("   - Chrome/Edge: 访问Chrome网上应用店搜索'Cookie-Editor'")
            print("   - Firefox: 访问Firefox附加组件商店搜索'Cookie-Editor'")
            print("3. 安装完成后，打开B站页面，点击浏览器右上角的Cookie-Editor图标")
            print("4. 在弹出的窗口中，点击'Export'按钮")
            print("5. 选择任意格式（推荐JSON格式），复制生成的Cookie内容")
            print("6. 将复制的Cookie内容粘贴到下方输入框中")
            print("\n提示: Cookie信息是安全的，仅用于访问您账号下的视频权限，不会被存储或分享")
            cookie_json = input().strip()
            if cookie_json:
                cookie_file = self.save_cookie(cookie_json)
                if not cookie_file:
                    print("警告: Cookie保存失败，将尝试无需登录下载")
            else:
                print("\n未提供Cookie信息，将尝试无需登录下载（可能无法获取最高分辨率）")
        
        # 初始化下载器
        self.downloader = BilibiliDownloader(self.output_dir, cookie_file)
        
        # 检查依赖
        if not self.downloader.check_dependencies():
            return
        
        # 加载Cookie（如果有）
        if cookie_file:
            if not self.downloader.load_cookies():
                print("警告: Cookie加载失败，可能无法访问会员内容")
        
        # 步骤4: 下载视频
        if not self.download_video():
            return
        
        # 步骤5: 截图操作
        print("\n视频下载完成！")
        print("\n是否需要对下载的视频进行截图？(是/否)")
        screenshot_choice = input().strip().lower()
        
        if screenshot_choice in ['是', 'y', 'yes']:
            print("\n支持的截图模式:")
            print("1. 固定时间点截图：")
            print("   - 说明：在指定的时间点截图")
            print("   - 示例：'固定时间点 26分26秒'")
            print("   - 支持自然语言：'26分26秒'、'1小时30分'、'15秒'")
            print("   - 支持标准格式：'00:07:48'、'7:48'、'468'")
            print("2. 等间隔截图：")
            print("   - 说明：按照指定的时间间隔自动截图")
            print("   - 示例：'等间隔 10分钟'")
            print("   - 说明：'10分钟'表示每10分钟截一张图")
            print("\n请选择截图模式并提供参数:")
            print("例如：输入'固定时间点 26分26秒'或'等间隔 10分钟'")
            screenshot_input = input().strip()
            self.process_screenshot_request(screenshot_input)
        else:
            print("\n操作完成！视频已保存到:")
            print(self.output_dir)


if __name__ == "__main__":
    handler = ChatHandler()
    handler.run_workflow()

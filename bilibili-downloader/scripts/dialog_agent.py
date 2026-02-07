#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import re
from time_parser import parse_natural_language_time

class DialogAgent:
    """对话代理类，用于理解用户意图和提取信息"""
    
    def understand_intent(self, user_input):
        """理解用户意图
        
        Args:
            user_input: 用户输入的自然语言
        
        Returns:
            意图类型字符串
        """
        user_input = user_input.lower()
        
        # 截图相关意图
        if any(keyword in user_input for keyword in ['截图', '截屏', '画面', '图片']):
            # 固定时间点截图
            if any(keyword in user_input for keyword in ['时间点', '分', '秒', ':', '时刻']):
                return 'screenshot_fixed_time'
            # 等间隔截图
            elif any(keyword in user_input for keyword in ['间隔', '每隔', '每', '定期']):
                return 'screenshot_interval'
            else:
                return 'screenshot_generic'
        
        # 下载相关意图
        elif any(keyword in user_input for keyword in ['下载', '保存', '视频']):
            return 'download_video'
        
        # 其他意图
        else:
            return 'unknown'
    
    def extract_time(self, user_input):
        """从用户输入中提取时间信息
        
        Args:
            user_input: 用户输入的自然语言
        
        Returns:
            时间戳列表
        """
        # 使用时间解析器提取时间
        timestamps = parse_natural_language_time(user_input)
        return timestamps
    
    def extract_interval(self, user_input):
        """从用户输入中提取时间间隔
        
        Args:
            user_input: 用户输入的自然语言
        
        Returns:
            时间间隔（秒）
        """
        user_input = user_input.lower()
        
        # 提取数字
        interval_match = re.search(r'(\d+)', user_input)
        if interval_match:
            interval = int(interval_match.group(1))
            
            # 确定时间单位
            if any(unit in user_input for unit in ['小时', '时']):
                return interval * 3600
            elif any(unit in user_input for unit in ['分钟', '分']):
                return interval * 60
            elif any(unit in user_input for unit in ['秒', '秒钟']):
                return interval
            else:
                # 默认分钟
                return interval * 60
        
        return None
    
    def extract_video_url(self, user_input):
        """从用户输入中提取视频链接
        
        Args:
            user_input: 用户输入的自然语言
        
        Returns:
            视频链接字符串
        """
        # 匹配B站视频链接
        b站_pattern = r'https?://(www\.)?bilibili\.com/[\w\-\./\?%&=]+'
        match = re.search(b站_pattern, user_input)
        if match:
            return match.group(0)
        
        # 匹配BV号
        bv_pattern = r'BV[0-9A-Za-z]{10,}'
        match = re.search(bv_pattern, user_input)
        if match:
            return f'https://www.bilibili.com/video/{match.group(0)}'
        
        return None

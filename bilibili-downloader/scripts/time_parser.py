#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import re

def parse_natural_language_time(time_input):
    """解析自然语言时间表达式
    
    支持的格式：
    - "26分26秒" → ["26:26"]
    - "1小时30分" → ["1:30:00"]
    - "15秒" → ["15"]
    - "00:07:48" → ["00:07:48"]
    - "7:48" → ["7:48"]
    - "468" → ["468"]
    
    Args:
        time_input: 自然语言时间表达式
    
    Returns:
        时间戳列表，格式为字符串
    """
    if not time_input:
        return []
    
    # 分割多个时间点（如果有）
    time_points = re.split(r'[,，]', time_input)
    timestamps = []
    
    for time_point in time_points:
        time_point = time_point.strip()
        if not time_point:
            continue
        
        # 检查是否已经是标准格式
        if re.match(r'^\d+$', time_point):
            # 纯数字（秒）
            timestamps.append(time_point)
        elif re.match(r'^\d+:\d+$', time_point):
            # 分:秒格式
            timestamps.append(time_point)
        elif re.match(r'^\d+:\d+:\d+$', time_point):
            # 时:分:秒格式
            timestamps.append(time_point)
        else:
            # 自然语言格式
            parsed_time = parse_chinese_time(time_point)
            if parsed_time:
                timestamps.append(parsed_time)
    
    return timestamps

def parse_chinese_time(chinese_time):
    """解析中文时间表达式
    
    Args:
        chinese_time: 中文时间表达式，如"26分26秒"
    
    Returns:
        解析后的时间字符串，如"26:26"
    """
    # 提取小时、分钟、秒
    hour_match = re.search(r'(\d+)小时', chinese_time)
    minute_match = re.search(r'(\d+)分', chinese_time)
    second_match = re.search(r'(\d+)秒', chinese_time)
    
    hour = int(hour_match.group(1)) if hour_match else 0
    minute = int(minute_match.group(1)) if minute_match else 0
    second = int(second_match.group(1)) if second_match else 0
    
    # 构建时间字符串
    if hour > 0:
        # 有时小时
        if second > 0:
            return f"{hour}:{minute:02d}:{second:02d}"
        else:
            return f"{hour}:{minute:02d}:00"
    else:
        # 无小时
        if second > 0:
            return f"{minute}:{second:02d}"
        else:
            if minute > 0:
                return f"{minute}:00"
            else:
                # 只有秒
                return f"{second}"

if __name__ == "__main__":
    # 测试用例
    test_cases = [
        "26分26秒",
        "1小时30分",
        "15秒",
        "00:07:48",
        "7:48",
        "468",
        "1小时2分3秒",
        "30分",
        "2小时",
        "26分26秒, 1小时30分, 15秒"
    ]
    
    for test_case in test_cases:
        result = parse_natural_language_time(test_case)
        print(f"输入: {test_case}")
        print(f"输出: {result}")
        print()

#! /usr/bin/env python
# -*- coding: utf-8 -*-
import socket
import sys
import os
import shutil
import platform
import json
import requests
import psutil

# hostname
def get_hostname():
    hostname = platform.node()
    return hostname

# ip
def get_ip():
    """获取本机IP地址"""
    try:
        hostname = socket.gethostname()
        ipaddr = socket.gethostbyname(hostname)
        return ipaddr
    except Exception:
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ipaddr = s.getsockname()[0]
            s.close()
            return ipaddr
        except:
            return "127.0.0.1"

# cpu
def get_cpu():
    """获取CPU信息"""
    try:
        cpu_count = psutil.cpu_count(logical=False)
        cpu_count_logical = psutil.cpu_count(logical=True)
        cpu_percent = psutil.cpu_percent(interval=1)

        cpu_info = {
            'physical_cores': cpu_count,
            'logical_cores': cpu_count_logical,
            'usage_percent': cpu_percent
        }
        return cpu_info
    except Exception as e:
        return {'error': str(e)}

# mem
def get_mem():
    """获取内存信息"""
    try:
        memory = psutil.virtual_memory()
        mem_info = {
            'total_gb': round(memory.total / (1024**3), 2),
            'available_gb': round(memory.available / (1024**3), 2),
            'used_gb': round(memory.used / (1024**3), 2),
            'usage_percent': memory.percent
        }
        return mem_info
    except Exception as e:
        return {'error': str(e)}

# disk
def get_disk():
    """枚举所有可用盘符并统计磁盘使用情况"""
    disks = []
    try:
        parts = psutil.disk_partitions(all=False)
        for p in parts:
            # 跳过无文件系统或光驱等不可统计的设备
            if not p.fstype or ('cdrom' in p.opts.lower() if hasattr(p, 'opts') else False):
                continue
            try:
                usage = psutil.disk_usage(p.mountpoint)
                letter = p.device[:2].upper() if len(p.device) >= 2 else p.device
                disks.append({
                    'drive': letter,
                    'mount': p.mountpoint,
                    'total_gb': round(usage.total / (1024**3), 2),
                    'used_gb': round(usage.used / (1024**3), 2),
                    'free_gb': round(usage.free / (1024**3), 2),
                    'usage_percent': usage.percent
                })
            except Exception as ie:
                disks.append({'drive': p.device, 'mount': p.mountpoint, 'error': str(ie)})
    except Exception as e:
        return {'error': str(e)}

    if not disks:
        try:
            drive = os.environ.get('SystemDrive') or os.path.splitdrive(os.getcwd())[0]
            root = drive + '\\'
            usage = shutil.disk_usage(root)
            disks.append({
                'drive': drive,
                'mount': root,
                'total_gb': round(usage.total / (1024**3), 2),
                'used_gb': round(usage.used / (1024**3), 2),
                'free_gb': round(usage.free / (1024**3), 2),
                'usage_percent': round((usage.used / usage.total) * 100, 2)
            })
        except Exception as e2:
            return {'error': str(e2)}
    return disks

def all_data():
    """收集所有系统信息，返回字典以便直接 JSON 提交"""
    asset_info = dict()
    asset_info['hostname'] = get_hostname()
    asset_info['ip'] = get_ip()
    asset_info['cpu'] = get_cpu()
    asset_info['mem'] = get_mem()
    asset_info['disk'] = get_disk()
    asset_info['desc'] = f"{platform.system()}-{platform.release()}"
    return asset_info


def post_data(url, data):
    """发送数据到服务器"""
    try:
        r = requests.post(url, json=data, timeout=30)
        print(f"状态码: {r.status_code}")
        if r.status_code == 200:
            print("数据发送成功!")
        else:
            print(f"发送失败: {r.text}")
        return r.status_code
    except requests.exceptions.RequestException as e:
        print(f"网络错误: {e}")
        return None


if __name__ == "__main__":
    print("Windows 11 系统监控Agent启动...")
    print("正在收集系统信息...")

    data = all_data()
    print("系统信息收集完成!")
    print(f"数据内容: {data}")

    print("正在发送数据到服务器...")
    result = post_data("http://127.0.0.1:8000/collect/", data)

    if result == 200:
        print("监控数据上报成功!")
    else:
        print("监控数据上报失败!")
#!/usr/bin/env python3
"""
构建独立版 HTML 报告脚本 (Base64 图片内嵌工具)
将 HTML 文件中引用的本地图片自动转换为 Base64 格式并嵌入，生成单文件离线报告。
用法: python3 build_standalone_report.py <输入HTML路径> [输出HTML路径]
"""
import os
import re
import base64
import sys

def build_standalone(html_path, out_path=None):
    if not out_path:
        base, ext = os.path.splitext(html_path)
        out_path = f"{base}_standalone{ext}"
        
    base_dir = os.path.dirname(os.path.abspath(html_path))
    
    with open(html_path, 'r', encoding='utf-8') as f:
        html_content = f.read()

    def replacer(match):
        asset_path = match.group(1)
        
        # 忽略外部网络链接和已经编码的数据
        if asset_path.startswith(('http://', 'https://', 'data:')):
            return asset_path
            
        full_asset_path = os.path.join(base_dir, asset_path)
        if os.path.exists(full_asset_path):
            try:
                with open(full_asset_path, 'rb') as img_f:
                    b64_data = base64.b64encode(img_f.read()).decode('utf-8')
                ext = os.path.splitext(asset_path)[1].lower().strip('.')
                mime = f'image/{ext}'
                if ext == 'svg':
                    mime = 'image/svg+xml'
                return f"data:{mime};base64,{b64_data}"
            except Exception as e:
                print(f"[警告] 处理图片失败 {asset_path}: {e}")
        else:
            print(f"[警告] 未找到图片资产: {full_asset_path}")
        return asset_path

    # 替换 <img src="..."> 中的图片链接
    html_content = re.sub(r'src=["\']([^"\']+)["\']', lambda m: f'src="{replacer(m)}"', html_content)
    # 替换 openModal('...') 交互事件中的图片参数
    html_content = re.sub(r"openModal\(['\"]([^'\"]+)['\"]\)", lambda m: f"openModal('{replacer(m)}')", html_content)

    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(html_content)

    print(f"✅ 成功生成独立单文件报告: {out_path}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python3 build_standalone_report.py <输入HTML文件路径> [输出HTML文件路径]")
        print("示例: python3 build_standalone_report.py ../reports/report.html")
        sys.exit(1)
        
    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    if not os.path.exists(input_file):
        print(f"❌ 错误: 找不到输入文件 '{input_file}'")
        sys.exit(1)
        
    build_standalone(input_file, output_file)

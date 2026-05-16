#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
竞品素材自动化采集工具 (V1.0)
功能：自动化截取竞品网页快照，支持全屏截图，支持排除干扰元素（如 Cookie 弹窗）。
依赖：pip install playwright playwright-stealth
使用：python auto_screenshot.py
"""

import os
import time
import json
from playwright.sync_api import sync_playwright
from playwright_stealth import stealth_sync

# ================= 配置区 =================
# 竞品列表：名称 -> 网址
COMPETITORS = {
    "SeerDesign_Home": "https://seerdesign.com",
    # "Competitor_A": "https://competitor-a.com/dashboard",
}

# 输出配置
OUTPUT_ROOT = "competitor_assets"
VIEWPORT_SIZE = {"width": 1440, "height": 900}
WAIT_TIME = 3000  # 页面加载后等待毫秒数
# ==========================================

def run():
    if not os.path.exists(OUTPUT_ROOT):
        os.makedirs(OUTPUT_ROOT)

    with sync_playwright() as p:
        # 启动浏览器
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            viewport=VIEWPORT_SIZE,
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
        )

        for name, url in COMPETITORS.items():
            page = context.new_page()
            # 开启隐身模式，防止被竞品网站的反爬虫机制识别
            stealth_sync(page)
            
            print(f"正在采集 [{name}] -> {url}...")
            
            try:
                # 访问网址
                page.goto(url, wait_until="networkidle", timeout=60000)
                
                # 注入 CSS 尝试隐藏常见的干扰元素（弹窗、浮窗）
                page.add_style_tag(content="""
                    #cookie-banner, .cookie-consent, .modal-backdrop, [id*='cookie'], [class*='cookie'] {
                        display: none !important;
                    }
                """)
                
                # 适当等待动效完成
                time.sleep(WAIT_TIME / 1000)
                
                # 创建竞品专属文件夹
                comp_dir = os.path.join(OUTPUT_ROOT, name)
                if not os.path.exists(comp_dir):
                    os.makedirs(comp_dir)
                
                # 1. 截图 (全页)
                full_page_path = os.path.join(comp_dir, "full_page.png")
                page.screenshot(path=full_page_path, full_page=True)
                
                # 2. 截图 (首屏)
                viewport_path = os.path.join(comp_dir, "viewport.png")
                page.screenshot(path=viewport_path)
                
                # 3. 基础元数据保存
                meta_path = os.path.join(comp_dir, "metadata.json")
                with open(meta_path, "w", encoding="utf-8") as f:
                    json.dump({
                        "name": name,
                        "url": url,
                        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                        "title": page.title()
                    }, f, ensure_ascii=False, indent=4)
                
                print(f"✅ 采集完成: {comp_dir}")
                
            except Exception as e:
                print(f"❌ 采集失败 [{name}]: {str(e)}")
            
            finally:
                page.close()

        browser.close()

if __name__ == "__main__":
    run()

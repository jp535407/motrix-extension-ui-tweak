#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Motrix 浏览器扩展 UI 精简补丁 —— 一键应用脚本

用法:
    python apply_patch.py <MotrixExtension 解压目录>

    例: python apply_patch.py C:\\MotrixExtension

作用:
    1) popup.html  注入 CSS: 隐藏顶部统计卡片、压缩资源行/工具栏、导航重排
    2) popup.html-*.js  把默认打开页从「任务」改成「嗅探」

安全:
    - 修改前自动备份为 *.orig (已存在则不覆盖)
    - 重复运行会跳过已应用的改动, 不会重复注入
    - 上游版本变化导致模式匹配失败时, 只警告并跳过, 不会改坏文件
"""

import glob
import os
import re
import shutil
import sys

MARKER = "<!-- motrix-ui-tweak-v1 -->"

CSS = r"""
      body{width:400px;min-width:400px;height:600px;margin:0;overflow:hidden}
      [data-testid="dashboard-tiles"]{display:none!important}
      [data-testid="media-panel-card"]{margin-top:4px!important;min-height:0!important}
      [data-testid^="resource-row-"]{min-height:34px!important;padding-top:2px!important;padding-bottom:2px!important}
      [data-testid^="resource-row-"] > div{padding-top:0!important;padding-bottom:0!important;padding-left:6px!important;padding-right:6px!important}
      [data-testid^="resource-thumbnail-"]{width:26px!important;height:26px!important;border-radius:6px!important}
      [data-testid^="resource-row-"] .text-xs{font-size:11px!important}
      [data-testid="media-panel-card"] .min-h-48{min-height:0!important}
      [data-testid="media-panel-footer"]{min-height:32px!important;padding-top:4px!important;padding-bottom:4px!important}
      header[data-testid],header.flex-wrap{flex-wrap:nowrap!important;gap:4px!important;min-height:0!important}
      header > div.w-\[176px\]{width:auto!important;flex:0 1 auto!important}
      header button.size-8{width:24px!important;height:24px!important}
      header button,header .min-h-8{min-height:24px!important;height:24px!important}
      header #popup-takeover-switch{transform:scale(.8);transform-origin:right center}
      header .text-sm{font-size:11px!important}
      header .py-1{padding-top:0!important;padding-bottom:0!important}
      [data-testid="compact-section-toolbar"]{padding:0 6px!important;min-height:0!important;gap:4px!important}
      [data-testid="compact-section-toolbar"] h1{display:none!important}
      [data-testid="compact-section-toolbar"] .mt-3{margin-top:2px!important}
      [data-testid="compact-section-toolbar"] [role="tablist"]{min-height:22px!important;height:22px!important;padding:1px!important;gap:0!important}
      [data-testid="compact-section-toolbar"] [role="tab"]{min-height:20px!important;height:20px!important;padding:2px 8px!important;font-size:11px!important}
      [data-testid="compact-section-toolbar"] .size-8{width:22px!important;height:22px!important}
      [data-testid="bottom-tabs"] [value="sniffer"]{order:-1!important}
      [data-testid="bottom-tabs"]{min-height:0!important;padding:2px!important;gap:2px!important}
      [data-testid="bottom-tabs"] [role="tab"]{min-height:0!important;height:auto!important;padding:2px 8px!important;gap:2px!important;font-size:6px!important}
      [data-testid="bottom-tabs"] [role="tab"] svg{width:7px!important;height:7px!important}
"""


def backup(path):
    bak = path + ".orig"
    if not os.path.exists(bak):
        shutil.copy2(path, bak)
        print("[BACKUP] " + os.path.basename(bak))
    else:
        print("[BACKUP] 已存在, 保留原备份: " + os.path.basename(bak))


def read(path):
    # newline='' 保留原始 CRLF/LF, 避免写回时字节级改变上游文件
    with open(path, "r", encoding="utf-8", newline="") as f:
        return f.read()


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


def main():
    target = sys.argv[1] if len(sys.argv) > 1 else os.getcwd()
    target = os.path.abspath(target)

    if not os.path.isfile(os.path.join(target, "manifest.json")):
        print("[ERROR] 目录里没有 manifest.json: " + target)
        print("        请传入 Motrix 扩展解压后的目录(里面有 manifest.json 那层)")
        sys.exit(1)

    print("[INFO] 目标目录: " + target)

    # ---------- 1. 默认 tab ----------
    js_files = [
        p for p in glob.glob(os.path.join(target, "assets", "popup.html-*.js"))
        if not p.endswith(".bak") and not p.endswith(".orig")
    ]
    if len(js_files) != 1:
        print("[WARN] 找到 %d 个 popup.html-*.js, 跳过默认 tab 修改" % len(js_files))
    else:
        js = js_files[0]
        s = read(js)
        old = re.compile(r"\?`tasks`:`sniffer`")
        new = re.compile(r"\?`sniffer`:`tasks`")
        n_old = len(old.findall(s))
        n_new = len(new.findall(s))
        if n_old == 1:
            backup(js)
            write(js, old.sub("?`sniffer`:`tasks`", s, count=1))
            print("[OK] 默认页已改为 sniffer (嗅探)")
        elif n_new >= 1:
            print("[SKIP] 默认页已经是 sniffer, 无需修改")
        else:
            print("[WARN] 默认 tab 模式匹配 %d 次(预期 1), 上游可能已改版, 跳过" % n_old)

    # ---------- 2. CSS 覆盖 ----------
    html = os.path.join(target, "popup.html")
    if not os.path.isfile(html):
        print("[ERROR] 找不到 popup.html")
        sys.exit(1)
    h = read(html)
    if MARKER in h:
        print("[SKIP] CSS 补丁已应用过")
    else:
        if "</head>" not in h:
            print("[ERROR] popup.html 里找不到 </head>, 跳过 CSS")
            sys.exit(1)
        backup(html)
        inject = "    " + MARKER + "\n    <style>\n" + CSS + "    </style>\n  </head>"
        h = h.replace("</head>", inject, 1)
        write(html, h)
        print("[OK] CSS 补丁已注入 (在 stylesheet 之后)")

    print("")
    print("完成。去 chrome://extensions/ 点「重新加载」, 再关掉弹窗重新打开。")
    print("回滚: 把 *.orig 改回原文件名即可。")


if __name__ == "__main__":
    main()

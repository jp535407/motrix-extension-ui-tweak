# Motrix Extension — UI 精简版补丁

针对 [motrixapp/motrix-extension](https://github.com/motrixapp/motrix-extension) 的**非官方 UI 定制补丁**。只改两件事：

1. 干掉占满屏幕的顶部统计卡片（上传/下载/活动/资源）
2. 把「页面资源」列表压紧，一屏显示更多条，并让扩展**打开即是嗅探页**

> 本项目不是 Motrix 官方发布，不提供扩展二进制整包，只提供补丁脚本。请从官方仓库下载原版后自行应用。

## 改了什么

| 位置 | 原版 | 补丁后 |
|---|---|---|
| 顶部四张统计卡片 | 占 2/3 屏幕 | 整栏隐藏 |
| 顶部连接区 | 换行、约 180px | 压成单行、约 40px |
| 「页面资源」标题栏 | 约 110px | 标题删除、筛选栏压到约 30px |
| 资源列表行 | 68px / 缩略图 44px | 34px / 缩略图 26px |
| 底部导航顺序 | 任务 → 嗅探 → 设置 | **嗅探 → 任务 → 设置** |
| 默认打开页 | 任务 | **嗅探** |

## 效果预览

嗅探页补丁后的实际效果——资源列表紧凑、底部导航为「嗅探 → 任务 → 设置」、默认停在嗅探页：

![嗅探界面效果](./screenshot-sniffer.png)

## 使用方法

**1. 下载官方原版扩展**

从 [官方 Releases](https://github.com/motrixapp/motrix-extension/releases) 下载 `motrix-extension-<版本>-chrome-edge.zip`，解压到一个固定目录，例如 `C:\MotrixExtension`。

**2. 应用补丁**

```bash
python apply_patch.py C:\MotrixExtension
```

脚本会自动备份原文件为 `*.orig`，并修改：

- `popup.html` —— 注入 CSS 覆盖（标记 `<!-- motrix-ui-tweak-v1 -->`）
- `assets/popup.html-*.js` —— 默认 tab 从 `tasks` 改为 `sniffer`

重复运行会跳过已应用的改动，不会重复注入。上游改版导致匹配失败时只警告、不改坏文件。

**3. 加载到浏览器**

`chrome://extensions/` → 打开「开发者模式」→「加载已解压的扩展程序」→ 选刚才那个目录。

改完 JS 后需要**关掉弹窗再重新打开**，默认页才会生效。

## 回滚

把 `popup.html.orig` 和 `assets/popup.html-*.js.orig` 改回原文件名，刷新扩展即可。

## 升级官方版本时

官方新版解压后重新跑一次 `python apply_patch.py <新目录>` 即可。注意升级前先备份你现在的改动，别直接整目录覆盖。

## 兼容性

- 验证版本：`v0.1.29`（补丁按该版的 DOM 结构编写）
- 依赖选择器：`data-testid="dashboard-tiles"`、`data-testid^="resource-row-"`、`data-testid="bottom-tabs"`、`[role="tablist"]`
- 上游若重构这些属性，CSS 会失效但不会报错——届时提 issue 或自行调整选择器

## 许可

原项目为 MIT License，Copyright 2026-present Dr_rOot，允许修改和再发布，条件是保留版权声明。

本项目保留原 [LICENSE](./LICENSE) 与 [THIRD_PARTY_NOTICES.md](./THIRD_PARTY_NOTICES.md)。其中 Motrix 图标与 Inter 字体各有独立许可，请一并遵守。

本项目自身改动部分同样按 MIT 提供。

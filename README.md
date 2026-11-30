# 邪神战记 词表在线仓库（JashinsenkiZhCN 分发源）

本仓库用于向插件 `JashinsenkiZhCN`（2.1.x 起；2.0 之前名为 `JashinsenkiNameTranslation`）分发**角色名/档案/界面台词词表、剧情译文包与插件本体**。
插件启动时按 `RemoteBaseUrl` 拉取 `zh-CN/manifest.json` → 比对/下载 `zh-CN/pack.json`（SHA-256 校验）→ 原子拆包写盘生效。

## 当前版本（2026-11-30）

| 项 | 值 |
|---|---|
| 插件 | `JashinsenkiZhCN` **2.1.1**（`plugin/JashinsenkiZhCN.dll`，sha256 `ebef4ca2…98a6`） |
| 更新补丁 | `JashinsenkiZhCN.Updater` 2.0.0（`patchers/JashinsenkiZhCN.Updater.dll`） |
| 词表 | 名 703 / 档案 405 / 界面台词 15290（packSha256 `51f4e7fd…737b`） |
| GUID | `local.jitsu.jashinsenki.zhcn` |

2.1.x 起为**源码重写版**：剧情汉化并入主插件（不再需要独立剧情 Mod），
并修复「未翻译的日文被套中文字库导致 □」的问题；数据表汉化（Tables）未包含。

### 从 1.10.x 升级的老用户请注意

GUID 与目录名都变了，自动更新可能留下两份插件。建议手动升级：

1. 退出游戏；
2. 删除 `BepInEx\plugins\JashinsenkiNameTranslation` 整个目录；
3. 删除 `BepInEx\patchers\JashinsenkiNameTranslation.Updater.dll`；
4. 删除 `BepInEx\config\local.jitsu.jashinsenki.names.cfg`；
5. 启动游戏，插件会自动拉取词表与剧情包（约 16MB，首次需联网）。

---
## 目录布局（提交到仓库根）

```
<repo>/
  README.md
  zh-CN/
    manifest.json      ← 清单（schemaVersion/language/packFile/packSha256/counts）
    pack.json          ← 词表包（names + profiles 两个词表对象）
```

- 每次词表有更新：重跑 `jashinsenki-cn\tools\build-release.ps1`（生成两个文件）→ 提交推送即可；
- 插件无需改版本号——manifest 的 `packSha256` 变化即触发更新。

## 建仓推送步骤（一次性）

```bash
# 1) GitHub 新建一个仓库（公开仓库才能用 raw 直链；若私有请用下方 jsdelivr/ghproxy 方案或公开）
# 2) 本地
git init <repo>
cd <repo>
# 把 release 目录内容拷进来（README.md、zh-CN/）
git add .
git commit -m "词表初始发布（names 578 / profiles 320）"
git branch -M main
git remote add origin https://github.com/<你的用户名>/<仓库名>.git
git push -u origin main
```

## 玩家/使用端配置（BepInEx\config\local.jitsu.jashinsenki.names.cfg）

```ini
[Updates]
# 例：公开仓库 raw 直链（main 分支）
RemoteBaseUrl = https://raw.githubusercontent.com/<你的用户名>/<仓库名>/main

# 或 CDN 镜像（国内更稳，可选）
# RemoteBaseUrl = https://cdn.jsdelivr.net/gh/<你的用户名>/<仓库名>@main
```

- `RemoteBaseUrl` 留空 = 纯本地（等同旧版行为）；`PreferLocalFiles = true` = 永不联网。
- 本地缺词表时首启会自动拉取；之后 `UpdateOnStartup` 启动检查更新。

## 本地自测（无需 GitHub）

把 `release\zh-CN` 通过任意静态服务器发布，例如：
```bash
python -m http.server 8123 -d F:\DeepSeek\邪神汉化\jashinsenki-cn\release
```
cfg `RemoteBaseUrl = http://127.0.0.1:8123` → 启动游戏观察日志：
- 本地词表被清空时自动拉取并“词表已加载”；
- 重新生成 pack 后重启会自动更新（日志记录 packSha256）。

## 内容来源

词表由 `F:\DeepSeek\邪神汉化\jashinsenki-cn` 工程管理（抓包→翻译→校对→`data\zh-CN\*.json`），
构建发布产物命令：`tools\build-release.ps1`。勿手工改本仓库内 pack。

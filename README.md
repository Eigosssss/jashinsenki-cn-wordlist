# 邪神战记 简体中文 · 词表与插件分发仓库

本仓库是《邪神战记》简体中文本地化插件的**在线分发源**：词表 / 剧情译文包，以及 PC、安卓两端插件的热更新。

- **PC 端**：`JashinsenkiZhCN`（BepInEx 6 / IL2CPP）
- **安卓端**：`JashinsenkiNameTranslation`（MelonLoader）

插件启动时拉取 `zh-CN/manifest.json` → 比对/下载 `zh-CN/pack.json`（SHA-256 校验）→ 原子拆包写盘生效；
剧情译文走本仓的 `story/zh-CN/`（不再依赖 lafayas 的上游仓）；安卓插件另走 `android/manifest.json` 的更新通道。

## 当前版本

| 项 | 值 |
|---|---|
| PC 插件 | `JashinsenkiZhCN` **3.1.0**（`plugin/JashinsenkiZhCN.dll`，sha256 `9908bf5a…2748fb78`） |
| PC 更新补丁 | `JashinsenkiZhCN.Updater` **2.0.0**（`patchers/JashinsenkiZhCN.Updater.dll`） |
| 安卓插件 | `JashinsenkiNameTranslation` **5.1.0**（`android/JashinsenkiNameTranslation.dll`，sha256 `cb79be90…3a6f0022`） |
| 词表 | 角色名 **859** / 档案 **461** / 额外条目 **17189**（packSha256 `dc3d0974…598f837c`） |
| GUID | `local.jitsu.jashinsenki.zhcn` |

2.1.x 起为源码重写版：剧情汉化并入主插件（不再需要独立剧情 Mod），并修掉「未翻译的日文套中文字库变 □」的问题。
PC 3.1.0 / 安卓 5.1.0 新增：启动时若确认汉化插件已是最新版本，也显示“汉化插件已是最新版本”浮窗（10 秒自动关闭）；断网、检查失败或跳过检查不会误报。走热更新，现有用户无需重装 APK。

## 目录布局

```
/
├─ README.md
├─ zh-CN/
│  ├─ manifest.json      ← 清单（schemaVersion / language / packFile / packSha256 / counts / 插件版本与哈希）
│  └─ pack.json          ← 词表包（names + profiles + extras）
├─ plugin/               ← PC 插件
│  ├─ JashinsenkiZhCN.dll              （当前 3.0.0）
│  └─ JashinsenkiNameTranslation.dll   （1.10.x 旧版，兼容用）
├─ android/              ← 安卓插件热更新
│  ├─ JashinsenkiNameTranslation.dll
│  └─ manifest.json      ← 安卓插件更新清单（channel=android）
├─ fonts/                ← 在线字体（思源宋体 CN Bold，SIL OFL 1.1，随附 LICENSE.txt）
│  └─ SourceHanSerifCN-Bold.otf
├─ story/                ← 剧情译文包（2026-12-24 起由本仓维护，原本取自 lafayas/JashinsenkiTranslation）
│  └─ zh-CN/
│     ├─ manifest.json
│     └─ pack.json
└─ patchers/             ← PC 插件自更新器
   ├─ JashinsenkiZhCN.Updater.dll
   └─ JashinsenkiNameTranslation.Updater.dll
```

## 玩家使用

插件启动后自动按 `RemoteBaseUrl` 检查更新（`zh-CN/manifest.json` 的 `packSha256` / 插件版本变化即触发下载）。
配置在 `BepInEx\config\local.jitsu.jashinsenki.names.cfg`：

```ini
[Updates]
# 公开仓库 raw 直链（main 分支）
RemoteBaseUrl = https://raw.githubusercontent.com/<用户名>/<仓库名>/main

# 或 CDN 镜像（国内更稳，可选）
# RemoteBaseUrl = https://cdn.jsdelivr.net/gh/<用户名>/<仓库名>@main
```

- `RemoteBaseUrl` 留空 = 纯本地；`PreferLocalFiles = true` = 永不联网
- 本地缺词表时首启会自动拉取；之后 `UpdateOnStartup` 启动检查更新

### 从 1.10.x 升级的老用户

GUID 与目录名都变了，自动更新可能留下两份插件。建议手动升级：

1. 退出游戏；
2. 删除 `BepInEx\plugins\JashinsenkiNameTranslation` 整个目录；
3. 删除 `BepInEx\patchers\JashinsenkiNameTranslation.Updater.dll`；
4. 删除 `BepInEx\config\local.jitsu.jashinsenki.names.cfg`；
5. 启动游戏，插件会自动拉取词表与剧情包（约 16MB，首次需联网）。

## 维护说明

- 本仓库内的 `zh-CN/pack.json`、`zh-CN/manifest.json` 由词表更新流水线生成并发布（抓包 → 翻译 → 校对 → 构建），**请勿手工修改**。
- 插件 / 补丁 DLL 由各自源码构建后放入对应目录；manifest 里的哈希由发布流程写入。
- 插件版本号不需要为了词表更新而改——`packSha256` 变化即触发词表更新。
- 工程源码、流水线与工作文档在私有仓库维护，本仓库只放分发给插件和玩家拉取的文件。
- 剧情译文包 `story/zh-CN/{manifest,pack}.json`：2026-12-24 从 `lafayas/JashinsenkiTranslation` 复制而来，之后由本仓自己维护；改译文后需重算 manifest 的 `packSha256` 并同步 `entryCount`/`sceneCount`/`generatedAt`。

<div align="right">
  <a href="README.md">English</a> ·
  <a href="README.zh-CN.md">简体中文</a>
</div>

<p align="center">
  <img src="Design/AppIcon/Frameisle-DisplayRounded-1024.png" width="96" height="96" alt="帧屿 App 图标">
</p>

<h1 align="center">帧屿 · Frameisle Player</h1>

<p align="center">
  <img src="https://img.shields.io/badge/macOS-14%2B-blue" alt="macOS 14 或更高版本">
  <img src="https://img.shields.io/badge/Apple%20silicon-arm64-blue" alt="仅支持 Apple 芯片">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-green" alt="MIT 许可证"></a>
</p>

<p align="center">
  一款面向现代 macOS 与 Apple 芯片的原生播放器，带来流畅动态、本地字幕，以及那些其他播放器放弃播放的文件。
</p>

[发布版本](https://github.com/xlongDev/frameisle-player/releases) ·
[从源码构建](#从源码构建) ·
[仓库结构](REPOSITORY_LAYOUT.md) ·
[隐私政策](PRIVACY.md)

## 项目简介

Frameisle Player（帧屿）是一款轻量、原生的 macOS 视频播放器，专为现代 macOS 与 Apple 芯片打造。它把自包含的 FFmpeg 播放核心与 Metal 渲染、macOS 系统服务结合在一起，用于字幕、HDR 和插帧。

Frameisle 派生自 MIT 许可的 [Khua Player](https://github.com/nake13/khuaplayer) 项目，并保留上游署名。应用包名为 `Frameisle`，「关于」面板显示 `Frameisle Player`。

> [!NOTE]
> 仅支持 Apple 芯片。不支持 Intel Mac；iPhone / iPad 版本已在规划中，但尚未发布。

## 功能亮点

### 播放

- 广泛支持 MKV、MP4、MOV、WebM、AVI、MPEG-TS、FLV、WMV、常见音频格式，以及更多原始与专业视频格式。
- 支持时用硬件解码，并内置软件回退，无需额外安装编解码器包。
- 对损坏或下载不完整的文件尽力恢复播放，包括 MKV、MP4 和 MPEG-TS，并在时间线上标出有问题的区域。原文件不会被修改。
- 支持续播位置、逐帧播放、截图、独立播放窗口，以及按文件格式设置默认播放器。

### 字幕

- 在「字幕 → 字幕轨道」中切换内封字幕轨，包括文本字幕和图像格式（PGS、DVD、DVB、XSUB）。
- 自动发现视频同目录下的外挂字幕文件，并按语言进行排序。
- 在 macOS 26 及更高版本上，可从本地音频生成字幕，翻译生成或已有的文本字幕，并保存为 SRT。
- 不内置字幕搜索或下载服务。

> [!NOTE]
> 字幕生成与翻译使用 Apple 的设备端语音与翻译服务。macOS 可能会在首次使用时下载语言模型。

### 动态与显示

- 在受支持的 Mac 上提供 Motion+ 自适应插帧。按住 **C** 可对比增强画面与原画面。
- 按住 **空格** 进入 Turbo 播放，音高保持不变；松开即恢复正常速度。
- 支持 HDR 播放、SDR 显示器色调映射，以及兼容显示器上的 Brightness+。
- 提供粒子星轨、Liquid 和 Classic 三种时间线样式。

### Mac 集成

- 在 Finder 中选中受支持的视频按 **空格** 即可 Quick Look 预览，包括 MKV。
- 在支持的音频设备上提供原生 5.1 与 7.1 多声道输出。
- 界面提供 17 种语言。
- 无账号、无广告、无播放分析。媒体文件与播放历史只保留在本机。

## 系统要求

| 功能 | 要求 |
| --- | --- |
| 基础播放与 Quick Look | Apple 芯片 Mac，macOS 14 或更高版本 |
| Motion+ 插帧 | macOS 26，以及支持系统帧率转换的 Mac |
| 字幕生成与翻译 | macOS 26；语言可用性取决于 macOS，首次使用可能需要下载系统语言模型 |
| Brightness+ | 支持扩展亮度余量的兼容显示器 |
| 从源码构建 | 配备 macOS 26.4 SDK 或更高版本的 Xcode、Homebrew 与 Apple 芯片 |

## 从源码构建

先安装构建工具：

```bash
brew install xcodegen meson ninja cmake pkg-config
```

如果 `xcrun metal` 不可用，请安装 Xcode 的 Metal 工具链：

```bash
xcodebuild -downloadComponent MetalToolchain
```

然后在仓库根目录执行构建：

```bash
./Apps/Mac/Scripts/build.sh          # Debug
./Apps/Mac/Scripts/build.sh Release  # 本地优化构建
```

> [!IMPORTANT]
> 请编辑 [`Apps/Mac/project.yml`](Apps/Mac/project.yml)，不要修改生成的 `Apps/Mac/Frameisle.xcodeproj`。根目录的 `Scripts/build.sh` 仍是兼容入口，参数与环境变量保持一致。

首次构建会下载校验和固定的依赖源码，用 macOS SDK 工具链编译，生成 Xcode 工程，打包运行时库，对应用进行 ad-hoc 签名，并校验 Mach-O 依赖闭包。后续构建会复用已验证的依赖标记。

运行应用，也可以通过 macOS 文档打开事件传入本地媒体文件：

```bash
./Scripts/run.sh
./Scripts/run.sh /path/to/video.mkv
```

构建产物位于 `.build/Build/Products/<configuration>/Frameisle.app`。Release 构建还会把验证过的应用部署到仓库根目录的 `Frameisle.app`；Debug 构建不会替换该副本。两处路径均已被 Git 忽略。本地 Release 构建使用 ad-hoc 签名，不是可直接分发的正式包。

提交 Pull Request 前请执行：

```bash
./Scripts/check_public_repo.sh
python3 Scripts/l10n.py check --full
```

## 项目结构

```text
Apps/Mac/                 应用目标、AppKit 界面、Quick Look 扩展与资源
Modules/MediaCore/        解封装、编解码、字幕渲染与 Metal 播放
Modules/Captions/         字幕模型、调度、语音与翻译
Modules/VideoEnhancement/ Motion+ 规划与按需加载的 Metal 内核
Platform/macOS/           Mac 音频与渲染实现
Scripts/                  依赖配方、构建与校验工具
Design/AppIcon/           可编辑图标源与静态导出
```

本仓库包含正式发布的应用源码，以及可复现的构建与打包配方。大型媒体测试文件、基准套件、生成的 Xcode 工程、依赖构建目录和缓存均有意排除在外。源码归属与构建入口详见 [REPOSITORY_LAYOUT.md](REPOSITORY_LAYOUT.md)。

## 分发

本地 `Debug` 与 `Release` 构建使用 ad-hoc 签名。`Scripts/` 中另有独立脚本用于生成 Developer ID 签名并公证的 DMG，以及 App Store 归档；发布身份、版本、构建号和 Apple Developer Team 都必须显式提供。发布应用、DMG、ZIP、归档和符号文件不进入 Git 历史。完整流程见 [RELEASING.md](RELEASING.md)。

帧屿使用自己的 `io.github.xlongdev.frameisle.*` 标识符族（主 App、Quick Look 扩展与辅助框架），不再复用上游的 `app.khuaplayer.*`，因此 Khua 的偏好设置不会延续。Sparkle 仅编译进直接分发构建，且只有在同时提供 `FRAMEISLE_SPARKLE_FEED_URL` 与 `FRAMEISLE_SPARKLE_PUBLIC_ED_KEY` 时才会启用；App Store 构建完全排除它。

> [!NOTE]
> 打包好的发布版自带播放运行时。只有从源码构建才需要 Homebrew 和编解码器包。

## 延伸阅读

- [仓库结构](REPOSITORY_LAYOUT.md) — 源码归属与构建入口
- [发布流程](RELEASING.md) — 签名、公证、App Store 与更新渠道
- [隐私政策](PRIVACY.md) — 应用收集与不收集的内容
- [第三方声明](THIRD_PARTY_NOTICES.md) — 随附依赖与许可证文本
- [贡献指南](CONTRIBUTING.md) — 仓库约定与校验命令
- [更新日志](CHANGELOG.md) — 公开发布历史
- [安全策略](SECURITY.md) — 报告安全问题

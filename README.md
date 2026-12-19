# Skill Hub | 个人技能集合

统一管理持续开发的 AI Agent 技能。

## 技能目录

| Skill | 用途 |
|---|---|
| [product-video-studio](product-video-studio/SKILL.md) | 商品识别、创意分镜、本地图生视频、质检与后期 |
| [anti-ai-style](anti-ai-style/SKILL.md) | 日常表达、LaTeX 文档、多样化 PPT、简洁代码与自然视频 |
| [pptx](pptx/SKILL.md) | 可编辑 PPT 制作、逐字标题设计、叙事拆解、真实照片背景与全页质检 |

## Windows 安装

在已安装 Git 和 Codex 的电脑上，将仓库克隆到任意长期保存的位置。打开 PowerShell，进入仓库根目录，运行：

```powershell
powershell -ExecutionPolicy Bypass -File .\install-skills.ps1
```

脚本将技能链接至当前用户的 Codex skills 目录。重启 Codex 或打开新会话即可发现技能；更新仓库后链接仍指向最新源码。若存在同名技能，脚本会保留原有目录并提示。

每个技能的本地运行环境需要单独安装，见对应技能的安装说明。GitHub 提供统一的云端源码及版本记录。

## 云端仓库

- [GitHub 源码和版本记录](https://github.com/huhu946/skill-hub)
- [下载当前源码 ZIP](https://github.com/huhu946/skill-hub/archive/refs/heads/main.zip)
- [开源许可证](LICENSE)（MIT，仅针对仓库原创文件，外部模型及第三方依赖遵循其自身许可）

在另一台 Windows 电脑上运行：

```powershell
git clone https://github.com/huhu946/skill-hub.git
cd skill-hub
powershell -ExecutionPolicy Bypass -File .\install-skills.ps1
```

后续进入仓库执行 `git pull --ff-only` 即可更新源码。本地模型、运行环境和生成素材需依据各技能说明按需准备。

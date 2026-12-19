# Skill Hub | 个人技能集合

统一管理持续开发的 AI Agent 技能。

## 技能目录

| Skill | 用途 |
|---|---|
| [product-video-studio](product-video-studio/SKILL.md) | 商品识别、创意分镜、本地图生视频、质检与后期 |

## Windows 安装

在已安装 Git 和 Codex 的电脑上，将仓库克隆到任意长期保存的位置。打开 PowerShell，进入仓库根目录，运行：

```powershell
powershell -ExecutionPolicy Bypass -File .\install-skills.ps1
```

脚本将技能链接至当前用户的 Codex skills 目录。重启 Codex 或打开新会话即可发现技能；更新仓库后链接仍指向最新源码。若存在同名技能，脚本会保留原有目录并提示。

每个技能的本地运行环境需要单独安装，见对应技能的安装说明。GitHub 提供统一的云端源码及版本记录。

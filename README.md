# Skill Hub | 个人技能集合

统一管理持续开发的 AI Agent 技能。

## 技能目录

| Skill | 用途 |
|---|---|
| [product-video-studio](product-video-studio/SKILL.md) | 商品识别、创意分镜、LTX 图文生视频、SVD 备用生成、独立质检与后期 |
| [anti-ai-style](anti-ai-style/SKILL.md) | 日常表达、LaTeX 文档、多样化 PPT、简洁代码与自然视频 |
| [pptx](pptx/SKILL.md) | 可编辑 PPT、逐字标题构图、真实照片局部虚化、逐页叙事与实际视觉验收 |
| [miniprogram-development](miniprogram-development/SKILL.md) | 微信小程序功能开发、云部署、真机验证、发布检查 |
| [xianyu-shop-operator](xianyu-shop-operator/SKILL.md) | 闲鱼数字服务调研、上架、引流、订单履约与微信后台测试 |
| [ecommerce-ad-growth](ecommerce-ad-growth/SKILL.md) | 电商投流、单位经济、ROAS 回本线及预算复盘 |
| [social-media-operator](social-media-operator/SKILL.md) | 四平台原创账号调研、定位、排期、运营复盘 |
| [vlog-video-studio](vlog-video-studio/SKILL.md) | 生活 Vlog 实拍、调色、数字角色和多平台剪辑 |
| [wechat-miniprogram-release](wechat-miniprogram-release/SKILL.md) | 微信小程序原生功能迭代、云开发与发布验收 |

## Windows 一键安装与同步

<a href="install-or-sync.cmd" download="install-or-sync.cmd"><strong>⬇ 下载一键安装 / 同步工具（Windows）</strong></a>

1. 在新电脑安装并登录 Codex，下载上面的工具。
2. 双击 `install-or-sync.cmd`，等待显示安装成功，然后打开新的 Codex 对话。
3. 以后再次双击同一个工具，即可从 GitHub 下载最新技能并同步所有更新。

无需 Git 或管理员权限，技能源码保存在 `%LOCALAPPDATA%\SkillHub\source`，通过目录链接接入 Codex。已存在的其他同名技能会保留并提示；本地编辑冲突也会提示，以免覆盖。商品视频等技能所需的 GPU、模型及外部运行环境仍按各技能说明准备。

## 手动安装（开发者）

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

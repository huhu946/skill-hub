# 免费本地生成和工具选型

默认不消耗第三方平台生成额度。下面的商业平台仅供借鉴设计与公开资料研究；本地代码/模型在使用前检查许可证及商业用途条款。已核实参考日期 2026-12-19，不把功能文档当作本机已安装或实测成功。

## 商业平台的功能借鉴

- [即梦视频生成](https://jimeng.jianying.com/tools/ai-video-generator)：参考图定主体、文本决定具体动作、运镜与光线；先简单小样后迭代。迁移到本地图生视频节点、逐镜提示词及关键帧检查。
- [即梦 Agent](https://jimeng.jianying.com/tutorials/agent-guide)：脚本至分镜和素材、局部重做、配乐与拼接、字幕配音节奏。迁移为本 Skill 的阶段产物、可恢复时间轴、镜头 ID 与版本记录。
- [即梦画布 CLI](https://jimeng.jianying.com/tutorials/canvas-cli)、[导演和时间轴能力](https://jimeng.jianying.com/ai-tool/install?from_page=banner)：将参考素材管理、导演预演、批量生成、局部返修、粗剪、补帧等思想映射至 ComfyUI、生成队列和 FFmpeg。该 CLI 依赖平台资格，不作为默认执行器。
- [Runway 模型控制](https://docs.dev.runwayml.com/guides/models/)：参考帧及多模态控制、选择合适生成方式。映射成镜头逐个选 T2V、I2V、首尾帧、视频条件或真实拍摄。

- [可灵 3.0 官方说明](https://ir.kuaishou.com/zh-hant/node/11216/pdf)：学习首尾帧控制、镜头控制、多模态主体一致性及音画同步；在本地选首尾帧、动作条件、同一参考素材和后期音频对齐。
- [Google Veo/Gemini 视频提示词指南](https://docs.cloud.google.com/gemini/platform/models/video/video-gen-prompt-guide?hl=en) 与 [最佳实践](https://docs.cloud.google.com/gemini/platform/models/video/best-practice?hl=en)：学习景别、俯仰视角、镜头运动与清晰具体的指令；图生视频利用参考图已有信息，主要描述动作和环境变化。

## 可复用的 GitHub 开源技术

| 工具 | 本 Skill 中用途 |
|---|---|
| [ComfyUI](https://github.com/Comfy-Org/ComfyUI) / [官方工作流](https://github.com/Comfy-Org/workflows) / [官方模板库](https://github.com/Comfy-Org/workflow_templates) | 本地可追踪的图生视频、文生视频、参考控制、时间轴素材导出；启用离线模式，避免付费 API 节点 |
| [WanGP](https://github.com/deepbeepmeep/WanGP) | 低显存优化、量化、生成队列、多模型切换；适合尝试笔记本本地生成 |
| [Wan2.2](https://github.com/Wan-Video/Wan2.2) | 图生、文生视频与模型条件控制；原版全精度要求较高，优先量化或显存卸载 |
| [LTX-Video](https://github.com/Lightricks/ltx-video) | 图生视频、片段延长与条件控制，可结合 ComfyUI 工作流 |
| [FramePack](https://github.com/lllyasviel/FramePack) | 低显存逐段图生视频，可作为 WanGP/ComfyUI 的备选；下载及运行耗时需测 |
| [FFmpeg](https://github.com/FFmpeg/FFmpeg) | 本地剪辑、运镜数字效果、字幕、混音、编码及媒体检测 |
| [Whisper](https://github.com/openai/whisper) | 台词识别和字幕时间戳复核；检查识别出的品牌名、数字和商品术语 |

## 运行顺序

1. 检查当前机器的 `nvidia-smi`、剩余显存、系统 RAM 和磁盘，查看本地 ComfyUI/WanGP/FFmpeg 是否已经安装并可用。2026-12-19 本机检测到 RTX 5060 Laptop GPU，约 8 GB 总显存，当时空闲仅约 1.2 GB，系统 RAM 共 31.7 GB，空闲约 16.7 GB；每次重新检查，勿据此承诺模型速度或效果。优先使用已有的组件，先以短镜头、低分辨率、量化与卸载验证，串行生成释放显存；遵循 upstream RTX 50 系列的依赖与模型下载说明。不要自动结束用户进程。
2. 若无本地生成器，按 ComfyUI 或 WanGP 官方 Windows 安装指南设置，在 D 盘目录存放代码及模型（模型可很大，检查存储和许可）。优先选择符合当前显存和系统 RAM 的免费本地工作流，复用依赖并先用短小样实测；禁止启用付费节点。可用已连接本地服务时直接执行。
3. 从官方模型工作流获取与本机已安装节点一致的模板，确认真实商品参考、模型、图像尺寸、帧数及输出节点，导出 API 版本 JSON。使用 ComfyUI 原生 API `/prompt`、`/history/{prompt_id}` 与 `/view`（[API 路由说明](https://github.com/Comfy-Org/docs/blob/main/development/comfyui-server/comms_routes.mdx)）或对应正式 SDK 执行。可用 `scripts/comfy_render.py` 提交 API 图并保存生成媒体。保持每个镜头的 prompt_id、seed、模型、工作流和参考素材，检查任务结束时的状态；局部返修沿用未变参数。若先需要参考图预演，用用户实物照片或本地开源图像编辑工具制作，不调用收费平台。
4. 后期优先 FFmpeg/FFprobe。在系统没有 FFmpeg 时，可用 `uv run --with imageio-ffmpeg python -c "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())"` 获得本地免费 FFmpeg 可执行文件（FFprobe 另行检测）。本机现已检测到 Python 3.14 中的 imageio_ffmpeg 可运行（通过 `python -c "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())"` 查询）。若已有剪辑软件或开源工具，优先复用其真实编辑能力。需要配音优先实际录音或合法可用的本地语音模型，字幕可通过原稿时间轴与 Whisper 复核。
5. 模型无法运行时定位显存、依赖、许可或缺模型问题，尝试免费可用的量化路径。仍不可生成则交付准确分镜、关键帧和可实现的本地后期（已有素材可剪出动态展示），如实标注生成阶段缺口，避免消耗商业平台额度。


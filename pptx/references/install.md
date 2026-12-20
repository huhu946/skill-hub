# 安装与来源

上游为 https://github.com/anthropics/skills/tree/main/skills/pptx ，Apache 2.0，完整许可见 LICENSE.txt。本仓库在上游技能入口增加个人设计规则和环境适配，原有脚本及 schema 保留。

Windows 使用仓库根目录 install-skills.ps1 链接到 Codex。GitHub 同步后其他机器可克隆再执行相同安装命令。

技术实现优先使用宿主已提供的 PPT 生成及渲染能力。若使用上游脚本，请在本机配置 Node.js、Python、PptxGenJS、python-pptx、Pillow、lxml、defusedxml；运行方式见技能正文。进入技能目录执行 npm install --no-save --no-package-lock pptxgenjs，Python 依赖通过 python -m pip install python-pptx Pillow lxml defusedxml 安装。生成脚本位于其他工作目录时，可通过 require(技能目录绝对路径 + '/node_modules/pptxgenjs') 加载。渲染使用可用的 PowerPoint、LibreOffice 或宿主渲染工具；上游缩略图脚本另需 LibreOffice 和 Poppler 的 pdftoppm。实际执行前检测命令可用性，不假定云端沙箱预装依赖。

摄影背景处理可直接运行 scripts/photo_scene.py（Pillow）；逐字标题辅助为 scripts/title_glyphs.cjs（由 PptxGenJS 调用）。本地私有版式研究可选运行 scripts/extract_safe_layouts.py，需要 python-pptx、Pillow、lxml；横版 PDF 解析另需 PyMuPDF。真实摄影素材与用户原稿不随云端技能发布。

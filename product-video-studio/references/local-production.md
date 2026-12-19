# 本地生成、三维预演和独立复查

按 [安装说明](../SETUP.md) 配置后，在技能目录运行。换机后从系统读取显卡、显存和内存，并读取本次任务的 device.json。按机器实测逐级提高尺寸和帧数。先检查主体是否完整，图像比例与输出一致后再提交。使用 `.\.venv\Scripts\python.exe` 运行技能脚本。

1. 图片加动作指令用 `.\.venv\Scripts\python.exe scripts/ltx.py 商品.png --prompt "A gloved hand guides the nozzle along the seam. Fixed camera." --width 512 --height 288 --frames 25`。首轮通过再增加帧数和分辨率。尺寸是 32 的倍数，帧数为 8n+1。运行器启动独立离线 ComfyUI，结束后释放进程。每次在 outputs 下单独保存设备、工作流、日志和 MP4。逐镜确认手、软管、车门和桶身。若连续两次出现同一结构错误，回到实拍或受约束的三维场景。禁止把人头贴回去旋转、整片擦土或通过画面平移伪造操作。
2. 吸尘预演用 `scripts/intake.py references/intake-example.json cache/trace.json`。每个 lip 样本是帧号和 XYZ 毫米坐标，Z 轴向上。先依据实物尺寸、固定参照和逐帧吸口轨迹校准。模型包含重力、地面接触、局部吸引、阻尼和开口捕获。输出每帧粒子坐标及在场状态。示例采用估算尺寸、平地、轴对齐吸口，不能用于推定实际吸力、软垫变形或人物关节。没有可靠标定时只作动作预演，交付时标明未验证。实际拍摄或模拟结果中的粒子移动须另行核对。
3. 局部修改前复制 references/lock-example.json 按本次需求划定 allow，每项为起始帧、结束帧（不含）、左、上、宽、高。默认锁住其他区域和声音。执行 `scripts/lock.py 原片.mp4 候选.mp4 范围.json 审片.mkv`，输出 FFV1 无损审片母版。导出 MP4 后再次检查。允许区尽量贴合实际对象。
4. 独立执行 `scripts/review.py 原片.mp4 候选.mp4 范围.json 复核.json --lock-audio`。检查双片解码、音频、保护区 16×16 块差异及低运动帧。REWORK 逐条复核，不能通过放宽阈值来消除问题。低运动仅提示复看。VISUAL_REVIEW_REQUIRED 仍需按 qa-post.md 完成视觉审查，逐镜记录时间、帧号、证据及结论。由最终视频重新观测吸口与颗粒，不沿用生成器自己的合格判断。缺少依据或有穿帮时保留候选，禁止进入交付包。

首尾锚定可通过 --frames 73 --anchor-every 72 约束同一参考图；参考帧可能抑制动作，每次另查真实动作行程。如果自由生成产生结构偏离而锚定后运动不足，改用真实操作视频或不同姿态的关键帧。

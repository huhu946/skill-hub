# 开源参考与项目经验

## 参考仓库

- https://github.com/wechat-miniprogram/miniprogram-demo，MIT，学习时提交 5953806。云开发示例说明在 miniprogram/page/cloud/README.md，身份示例在 cloudfunctions/login/index.js。参考其环境初始化、集合权限区分、独立函数部署过程。
- https://github.com/wechat-miniprogram/wx-server-sdk，MIT，学习时提交 efdddc3。核对 getWXContext、动态环境和 SDK 类型接口，业务逻辑自行实现。复用源码应保留对应许可和版权声明。不要把开源克隆目录放进小程序包。

## 微信开发者工具

在 Windows 上可用官方 wechatide CLI，先查看帮助以核对版本。若当前 IDE 支持该 Skill 且已授权，可使用：

- wechatide -c Codex cloud_db_read_struct --appid APPID --env ENV --action listCollections
- wechatide -c Codex cloud_fn_deploy --appid APPID --env ENV --path FUNCTION_DIR --remote-npm-install
- wechatide -c Codex polling_task_result --task-id TASK_ID
- wechatide -c Codex upload --project PROJECT --upload-version VERSION --desc DESCRIPTION
- wechatide -c Codex create_preview_qrcode --project PROJECT --qr-format image --qr-output PREVIEW_PATH

认证、写操作确认和发布结果由工具实际状态决定。二维码工具可能返回很长的二进制数组，保存文件并只查看成功状态。设置类变更按用户授权处理。

## 上传、视频缓存与云部署实践

- 遇到源码包超出项目限额时，按实际展示尺寸优化 JPEG，重新上传并核对实际包体与返回状态。应以当期微信规则与上传响应为准，不将该限额泛化到所有项目与分包。
- 内嵌的共享视频使用 Base64 还原本地 MP4，首次播放写入 wx.env.USER_DATA_PATH。改变视频使用新文件名，防止旧缓存。原 MP4 因内嵌替代被排除是正常现象。需要验证文件字节与播放路径。共享工艺实拍选自 Wikimedia Commons 上的 CC0 视频，标明拍摄者及来源。
- 云函数单独上传，源码包排除提示与云部署状态分别核对。订单服务器执行价格验证、身份隔离、预约和定制状态更新；检查私有数据集合、优惠券核销和运营统计权限。真实支付需要具体商户能力与回调验签，不能由演示成功状态冒充。
- 用户侧和团队侧顺畅演示后再进行真机、审核、发布验收。版本上传成功不足以说明已正式上线。

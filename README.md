# 之计

给自己和伴侣用的计划与手帐应用，支持 Android 和 Windows。

计划、清单、习惯、日记、倒数本放在一处，本地可用；登录账号后可把数据加密同步到自建服务端，图片和附件只留在本机。

## 功能

- **计划**：日/周视图、重复任务、提醒、置顶、拖动排序、完成自动归档；无日期的计划留在备忘录区
- **清单**：备注、附件、条目日期；可自用，也可共享给 TA 或共同编辑
- **习惯**：打卡月历、热力图、每日提醒
- **日子**：日记、心情月历、倒数本（支持农历）
- **情侣**：扫码配对，共享密钥同步，留言板带已读回执
- **多设备**：设备管理、历史分页，换机可用恢复码取回数据
- **通知**：本地提醒；Android 后台连接尽量保持消息接收
- **智能体**：内置 MCP 接口，默认只读；写入和读取日记/留言需单独开启

## 数据怎么走

客户端在本地加密后上传到自建服务端，服务端只存密文。日记用恢复码派生的密钥加密；配对后的计划、清单、习惯、留言用双方协商的共享密钥加密。图片和附件文件不上传。

明文只有邮箱、昵称、头像、公钥、设备名和纪念日日期。详见 [隐私政策](PRIVACY.md)。

## 截图

| 计划 | 日子 |
|---|---|
| ![计划](docs/screenshot-plan.png) | ![日子](docs/screenshot-days.png) |

## 下载

| 平台 | 文件 | 大小 |
|---|---|---|
| Android 7.0+ | [zhiji-5.16.33.apk](https://github.com/hauxu/zhiji/releases/download/v5.16.33/zhiji-5.16.33.apk) | 约 64 MB |
| Windows 免安装 | [zhiji-v5.16.33-windows-portable.zip](https://github.com/hauxu/zhiji/releases/download/v5.16.33/zhiji-v5.16.33-windows-portable.zip) | 约 38 MB |
| Windows 安装版 | [zhiji-5.16.33-windows-setup.exe](https://github.com/hauxu/zhiji/releases/download/v5.16.33/zhiji-5.16.33-windows-setup.exe) | 约 35 MB |

国内下载：<https://www.huaxu.xin/zhiji/>。v5.16.28 起发布包附带 `SHA256SUMS.txt`。

## 从源码构建

需要 Flutter 3.47（Dart 3.13+）、Android SDK 36 + JDK 17；Windows 还需要 VS2022 的「使用 C++ 的桌面开发」。

```sh
flutter build apk --release \
  --dart-define=ZHIZI_SYNC_HOST=your.server.com \
  --dart-define=ZHIZI_SYNC_PORT=8443 \
  --dart-define=ZHIZI_SYNC_APPKEY=<服务端 GD_APP_KEY> \
  --dart-define=ZHIZI_SYNC_CERT=<证书 SHA-256 指纹>
```

不填构建参数也可以编译，只是同步、配对和更新检查不可用。证书指纹用 `openssl x509 -in sync.crt -noout -fingerprint -sha256` 获取。

Windows 构建：`flutter build windows --release`，产物在 `build/windows/x64/runner/Release/`。

## 自建服务端

`server/server.py` 只依赖 Python 标准库，数据存为目录里的 JSON 文件，备份和迁移直接复制目录。证书、systemd 和环境变量见 [server/README.md](server/README.md)。

## 隐私与安全

- 日记、计划、清单、习惯、留言加密后上传；服务器只存密文
- 日记图片与清单附件留在本机
- AI 识别默认关闭；配置接口地址和 Key 并点击识别后，输入文本才会发往该接口
- 天气需要位置：优先设备定位（需授权），否则用 IP 粗定位，再把经纬度发给 Open-Meteo
- 恢复码遗失后无法解密日记；请尽早离线保存
- 完整说明见 [隐私政策](PRIVACY.md)，漏洞报告见 [安全策略](SECURITY.md)

## 常见问题

**一定要自己搭服务器吗？**

不一定。不填同步参数时计划、清单、习惯、日记都在本机使用，只是不能同步、配对和检查更新。

**恢复码丢了怎么办？**

日记密钥由恢复码派生，丢失后无法解密。可以先用本机数据重建备份，再保存新的恢复码。

**怎么升级？**

应用内「检查更新」，或到 [Releases](https://github.com/hauxu/zhiji/releases) 下载新包覆盖安装，数据不会丢。

## 参与

- 问题反馈：[Issues](https://github.com/hauxu/zhiji/issues)
- 讨论：[Discussions](https://github.com/hauxu/zhiji/discussions)
- 安全漏洞请按 [安全策略](SECURITY.md) 私下报告

## 许可

客户端 GPL-3.0（[LICENSE](LICENSE)），服务端 AGPL-3.0（[server/LICENSE](server/LICENSE)）。第三方组件许可见应用内「开源许可」。

Copyright © 2026 HuaXu
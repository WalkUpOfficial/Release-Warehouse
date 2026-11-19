# WalkUp System32

<p align="center">
  <b>WalkUp Studios 自研底层工具库</b>
  <br>
  <sub>面向 Windows 平台的 Python 开发辅助套件</sub>
</p>

> 项目代号：WalkUp System32
> 仓库归属：WalkUpOfficial
> 开发平台：Windows 10 / Windows 11

---

## ⚠️ 重大变更说明：EdgeTTS 在线语音模块  <span style="color:#e64340">已彻底移除</span>

> 版本变更记录：移除 `edge-tts` 微软在线语音合成模块

### 移除原因

原模块依赖微软 Edge 在线语音 WebSocket 服务（`wss://speech.platform.bing.com`）。
微软会持续更新接口鉴权规则（`Sec-MS-GEC` 签名校验、Token 策略），旧版 edge-tts 库很快就会握手失败，抛出经典错误：

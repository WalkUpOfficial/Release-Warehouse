# System32.py

> 一个把 Windows 桌面自动化「打包成一行调用」的 Python 单文件工具库 —— 键盘、鼠标、窗口、托盘、文件、音量、录音转写、哈希、密码框，全部塞进 `System32.py` 这一个文件里。
>
> 作者：WalkUp Studios ｜ 许可证：MIT（**禁止滥用或用于攻击他人**，见文末[使用须知](#使用须知请务必先读)）

**特点：零结构、零配置、单文件。** 把 `System32.py` 丢进项目根目录，`import System32` 就能用；不需要建包、不需要写 `__init__.py`，也不需要自己封装 Win32 API。

---

## 目录

- [能做什么](#能做什么)
- [环境要求](#环境要求)
- [安装](#安装)
- [快速开始](#快速开始)
- [API 参考](#api-参考)
  - [System32.infomation：机器信息](#system32infomation机器信息)
  - [System32.keys：键盘](#system32keys键盘)
  - [System32.mouse：鼠标](#system32mouse鼠标)
  - [System32.window：窗口与对话框](#system32window窗口与对话框)
  - [System32.OnSystemTray：系统托盘](#system32onsystemtray系统托盘)
  - [System32.file：文件系统](#system32file文件系统)
  - [System32.mpv.mp3：音频](#system32mpvmp3音频)
  - [System32.vol：系统音量与语音](#system32vol系统音量与语音)
  - [System32.lock.Hash：哈希](#system32lockhash哈希)
  - [System32.Text：剪贴板](#system32text剪贴板)
  - [System32.date：时间](#system32date时间)
  - [System32.debug：调试辅助](#system32debug调试辅助)
  - [System32.voices：TTS 音色表](#system32voices-tts-音色表)
- [系统级函数](#系统级函数)
- [已知限制与注意事项](#已知限制与注意事项)
- [依赖清单](#依赖清单)
- [License 与使用须知](#license-与使用须知)

---

## 能做什么

| 分类 | 能力                                                                       |
| ---- | -------------------------------------------------------------------------- |
| 键盘 | 组合键、按住不放、长按、格式化输入（`format=True` 逐字打）、中英输入法切换 |
| 鼠标 | 贝塞尔缓动移动（带随机控制点，轨迹不机械）、左/右/中键点击、长按、滚轮     |
| 窗口 | 激活/最大化窗口、无边框提示窗、带哈希校验的密码输入框、自动提权            |
| 托盘 | 一行代码挂系统托盘，支持右键菜单、分隔线、左键行为自定义                   |
| 文件 | 递归列目录、全盘查找文件、复制/删除/启动、定位脚本自身路径                 |
| 音频 | 按百分比设置播放音量、静音录音（说话停 2 秒自动结束）、Vosk 离线转写       |
| 系统 | 主音量读/写/静音、SAPI 朗读、关机器、DPI 感知、机器信息采集                |
| 安全 | MD5 / SHA-256 / SHA-512 哈希、密码框输错 3 次自动退出                      |

---

## 环境要求

- **Windows 10 / 11**（大量使用 `win32gui`、`pycaw`、`SAPI`、`SendInput`，不支持其他系统）
- **Python 3.8+**
- 必须在**有桌面的交互式会话**中运行（远程纯命令行/服务里 COM 与 GUI 会失败）
- 部分能力（模拟输入、托盘、提权）建议**以管理员身份运行**

## 安装

1. 把 `System32.py` 复制到你的项目根目录。
2. 安装依赖：

```bat
pip install pywin32 psutil pygetwindow pyperclip pygame pycaw comtypes pystray Pillow numpy pyaudio vosk edge-tts playsound
```

3. 如需语音识别（`transcribe` / `keywords`），把 Vosk 中文模型解压到 `C:\Users\<你>\vosk`（即 `System32.model_path`）。

## 快速开始

```python
import System32

# 机器信息
print(System32.infomation["Memory"], System32.infomation["screen_w"])

# 打开记事本 → 打一行字 → 保存
System32.window.up("记事本")
System32.keys.key("ctrl-a")
System32.keys.key("hello, System32!", format=True)
System32.keys.key("ctrl-s")

# 鼠标移动到屏幕中心，左键点一下
System32.mouse.move()
System32.mouse.left()

# 主音量和朗读
print(System32.vol.get_vol())
System32.vol.set_vol(40)
System32.vol.say("部署完成")
```

> 所有类方法都是**类调用**（`System32.mouse.left()`），**不要实例化**：这些方法没有写 `self`，`System32.mouse().left()` 会报错。

---

## API 参考

### System32.infomation：机器信息

模块导入时自动采集一次，返回普通 `dict`：

```python
System32.infomation
# {
#   'CPU Infomation': '...',      # platform.processor()
#   'CPU num': 20,                # psutil 逻辑核心数
#   'System Infomation': 'Windows 10',
#   'Memory': '31.8 GB',
#   'screen_w': 2560, 'screen_h': 1600,
#   'DPI': {'System': 200, 'tkinter': 1}
# }
```

> 导入时会临时创建一个隐藏的 Tk 根窗口来读屏幕/DPI，用完即销毁，无窗口残留。

### System32.keys：键盘

| 方法                                             | 说明                                                                                               |
| ------------------------------------------------ | -------------------------------------------------------------------------------------------------- |
| `key(key_string, format=False, wait=0)`          | 按下并抬起。`"ctrl-a"` 是组合键；`format=True` 时把字符串当作**逐字输入**（大写/符号自动加 Shift） |
| `start(key_string, format=False, wait=0)`        | 按下不松（用于走位、加速）                                                                         |
| `stop(key_string=None)`                          | 松开 `start` 按下的键                                                                              |
| `hold(key_string, format=False, wait=0, long=0)` | 按住 `long` 秒后自动松开                                                                           |
| `release()`                                      | 释放所有挂起的修饰键与目标键                                                                       |
| `English()`                                      | 通过 `ctrl-space` 切换中英输入法                                                                   |

```python
System32.keys.key("ctrl-shift-esc")       # 组合键
System32.keys.key("Hello World!", format=True)  # 逐字输入，大写自动补 Shift

System32.keys.start("w")                  # 前进
System32.keys.release()                   # 松手

System32.keys.hold("shift-w", long=2)     # 冲刺 2 秒
```

支持的键名：`ctrl / alt / shift / win`，`esc enter tab space backspace delete up down left right f1~f12`，其余按字符自动解析（中文等非 ASCII 字符无法映射虚拟键）。

### System32.mouse：鼠标

| 方法                                       | 说明                                            |
| ------------------------------------------ | ----------------------------------------------- |
| `mouse(x=0, y=0)`                          | 相对位移（`SendInput`，需管理员）               |
| `move(x=屏宽//2, y=屏高//2, duration=0.5)` | 缓动移动：三次贝塞尔 + 随机控制点，轨迹接近真人 |
| `left(num=1, wait=0.1)`                    | 左键单击 `num` 次，间隔 `wait`                  |
| `right(num=1, wait=0.1)`                   | 右键单击                                        |
| `middle()`                                 | 中键单击                                        |
| `long(mouse='left', long=1)`               | 按住 `long` 秒（拖拽/蓄力）                     |
| `num(direction='down', lines=3, wait=0)`   | 滚轮，`up` 向上                                 |

```python
System32.mouse.move(1200, 700, duration=0.8)
System32.mouse.long("left", long=0.6)   # 拖拽
System32.mouse.num("up", lines=5)
```

### System32.window：窗口与对话框

| 方法                               | 说明                                                           |
| ---------------------------------- | -------------------------------------------------------------- |
| `up(Window='')`                    | 按标题激活窗口，最小化会自动还原，找不到抛 `SyntaxWarning`     |
| `groud(Window)`                    | 最大化窗口并置前                                               |
| `notwindow(title, text, do, x, y)` | 去掉标题栏的无边框提示窗，`do()` 执行后 0.5 秒自动关闭         |
| `password(...)`                    | 密码输入框，SHA-512 比对，输错 3 次直接退出，返回 `True/False` |

```python
System32.window.up("Visual Studio Code")
System32.window.groud("任务管理器")

ok = System32.window.password(
    password="mypassword",
    title="请输入密码",
    text="访问受限目录：",
    geometry="360x160",
)
print("通过" if ok else "拒绝")
```

`password()` 主要参数：`one`（置顶）、`bind`（确认键，默认 Enter）、`cnt`（已尝试次数）、`title / text / sure / show / font / width / geometry`、`yes / no / Error`（三组 `[标题, 正文]` 弹窗文案）、`password`（明文，内部自行哈希）。

### System32.OnSystemTray：系统托盘

```python
def on_open(icon, item): System32.window.up("我的程序")

flag = System32.OnSystemTray(
    title="我的程序",
    menus={"打开面板": on_open, "separator": "far", "检查更新": lambda i, it: print("检查中")},
    icon=r"icon.png",          # 省略则自动画一个蓝色圆点图标
    on_exit=lambda: print("已退出"),
    left_button="Auto",        # "Auto" / dict 自定义左键菜单 / callable 左键回调
)
```

- 返回一个 `threading.Event`，托盘退出时被 `set()`，可用于让主循环优雅结束。
- 菜单字典的键是显示文字，值是回调 `callback(icon, item)`；`"separator": "Auto" | "far" | "near"` 控制分隔线密度。
- 托盘本身跑在 daemon 线程里，主线程退出会自动带走。

### System32.file：文件系统

| 方法                                             | 说明                                                                                      |
| ------------------------------------------------ | ----------------------------------------------------------------------------------------- |
| `Self()` / `Self_dir()`                          | 当前脚本的绝对路径 / 所在目录（打包成 exe 也准）                                          |
| `listdir(path=r'C:\')`                           | 递归列出目录下所有**文件**的完整路径                                                      |
| `Find(filename, findpath=None, filesnumer=None)` | 全盘（或指定目录）查找文件/文件夹，找到返回路径，否则 `None`；`filesnumer` 限制遍历条目数 |
| `copy(file, dir)`                                | 复制（保留元数据）                                                                        |
| `delete(path)`                                   | 删除文件或整个目录（不存在会抛 `FileNotFoundError`）                                      |
| `deletes(paths=[])`                              | 批量删除                                                                                  |
| `startup(path)`                                  | 用默认程序打开                                                                            |
| `user()` / `temp()`                              | 用户目录 / 临时目录                                                                       |

```python
System32.file.startup(System32.file.Self_dir() + r"\日志.txt")
cfg = System32.file.Find("config.json", System32.file.Self_dir())
```

> `Find()` 默认会扫全部盘符，非常慢；正式项目建议传 `findpath` 和 `filesnumer`。

### System32.mpv.mp3：音频

| 方法                                                    | 说明                                                                   |
| ------------------------------------------------------- | ---------------------------------------------------------------------- |
| `sound_music(path, volume="30%")`                       | 后台线程播放，通过 WASAPI 会话把**本进程**音量设成指定百分比（0~200%） |
| `record(path, silence_threshold=0.02, record_time=2.0)` | 16 kHz 单声道录音，**静音超过 `record_time` 秒自动停止**并落盘         |
| `transcribe(wav_path)`                                  | Vosk 离线识别，返回文本（要求 16 kHz 单声道 WAV）                      |

```python
System32.mpv.mp3.sound_music(r"bgm.mp3", volume="25%")

System32.mpv.mp3.record(r"voice.wav")      # 说完停 2 秒自动结束
print(System32.mpv.mp3.transcribe(r"voice.wav"))
```

### System32.vol：系统音量与语音

| 方法                       | 说明                                                               |
| -------------------------- | ------------------------------------------------------------------ |
| `get_vol()`                | 主音量百分比（float）                                              |
| `set_vol(val)`             | 设置主音量，`0~100` 自动截断                                       |
| `mute(state, debug=False)` | `True` 静音 / `False` 取消；`debug=True` 打印实际生效值            |
| `keywords(key, ToDo)`      | 麦克风常听，命中 `key` 中任一关键词就执行 `ToDo()`（需 Vosk 模型） |
| `say(text)`                | 用 SAPI 朗读中文/英文                                              |

```python
System32.vol.mute(True)
System32.vol.say("已静音")

System32.vol.keywords(("打开代码", "写代码"), lambda: System32.window.up("Visual Studio Code"))
```

### System32.lock.Hash：哈希

```python
System32.lock.Hash.bit("text", mode=["32 bit"])   # md5
System32.lock.Hash.bit("text", mode=["64 bit"])   # sha256
System32.lock.Hash.bit("text", mode=["256 bit"])  # sha512（默认）
```

> 参数名沿用早期的「位宽」写法，实际算法是 MD5 / SHA-256 / SHA-512，以对应关系为准。

### System32.Text：剪贴板

```python
System32.Text.copy("复制这段文字")
print(System32.Text.get())
```

### System32.date：时间

```python
System32.date.now()      # '[16:44:02]'
System32.date.day()      # 12
System32.date.hour()     # 16
System32.date.minute()   # 44
System32.date.second()   # 2
```

### System32.debug：调试辅助

```python
System32.debug.direction()   # 等 3 秒，返回这 3 秒后鼠标停在哪 → [x, y]，用来标定坐标
```

### System32.voices：TTS 音色表

内置 33 个 `edge-tts` 中文音色（普通话 + 河南/辽宁/陕西/山东/四川方言），键是中文描述，值是 voice id：

```python
import edge_tts, asyncio

async def speak(text, name="女-温柔"):
    await edge_tts.Communicate(text, System32.voices[name]).save("out.mp3")

asyncio.run(speak("你好，我是小涵"))
```

模块只提供音色表，合成由 `edge-tts` 完成（联网调用微软接口）。

---

## 系统级函数

| 函数                                     | 说明                                                                               |
| ---------------------------------------- | ---------------------------------------------------------------------------------- |
| `shutdown()`                             | 1 秒后关机（`shutdown /s /t 1`），**无二次确认，慎用**                             |
| `Get_Administrtor_permissions()`         | 非管理员时以 UAC 提权重启自己（自动区分 `python.exe` / `pythonw.exe`），原进程退出 |
| `Adaptation_DPI_Hight()`                 | 开启 Per-Monitor V2 DPI 感知，高分屏下坐标不再偏移                                 |
| `Get_DPI_Power()` / `Get_DPI_Power_tk()` | 取 DPI 缩放（如 200 / 2.0）                                                        |

```python
System32.Adaptation_DPI_Hight()          # 必须在建窗口、算坐标之前调用
System32.Get_Administrtor_permissions()  # 需要模拟输入/托盘时先提权
```

---

## 已知限制与注意事项

- **只能类调用**：方法定义时没有 `self`，请不要实例化，统一写 `System32.keys.key(...)`。
- **内部自引用未全部对齐**：`keys.hold()`、`keys.stop()`、`window.groud()`、`file.deletes()` 里有若干处写成了 `System32.start` / `System32.keys.release` / `System32.up` / `System32.file.delete` 这种路径，和实际定义（`System32.keys.start` 等）不一致，直接用这几个方法会报 `AttributeError`，建议改成标准路径或先修一版。
- **文件名**：模块名为 `System32`，与 Windows 系统目录同名，容易被误认为系统组件；如果你项目里已有同名文件，导入会互相覆盖。
- **`endsWith` 类硬编码路径**：`model_path` 固定为 `~/vosk`，换机器需同步放模型。
- **管理员权限**：`mouse()` 用 `SendInput`，对提权窗口无效；`OnSystemTray`、全盘 `Find()` 也建议提权。
- **阻塞调用**：`vol.keywords()` 是死循环监听，请放在子线程里；`record()` 会一直录到静音为止。

## 依赖清单

```
pywin32  psutil  pygetwindow  pyperclip  pygame  pycaw  comtypes
pystray  Pillow  numpy  pyaudio  vosk  edge-tts  playsound
```

`tkinter` 为 Python 标准库自带；`vosk` 需额外下载中文模型。

---

## License 与使用须知

本项目基于 **MIT License** 开源。

```
MIT License

Copyright (c) 2026 WalkUp Studios

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

### <span style="color:#e64340">使用须知（请务必先读）</span>

这个库能模拟键鼠、申请管理员权限、录音并转写、全盘检索文件，**<span style="color:#ed7b2f">能力本身是中性的，</span><span style="color:#e64340">但用途不是</span>**。使用或分发本项目，即表示你同意：

- **<span style="color:#ed7b2f">只在自己拥有、或已获得明确授权的设备上使用</span>**；<span style="color:#e64340">未经允许操作他人电脑，无论技术上是否可行，都属于入侵。</span>
- **<span style="color:#e64340">不能攻击、骚扰、诈骗、人肉或任何伤害他人的行为</span>**：<span style="color:#e64340">不传播恶意程序、不窃取账号与隐私、不批量注册或刷量、不发送垃圾信息。</span>
- **<span style="color:#e64340">不破坏公平性</span>**：<span style="color:#e64340">不允许制作游戏外挂、挂机脚本、自动抢购/刷榜工具来损害其他玩家或消费者</span>。
- **<span style="color:#e64340">不绕过安全机制</span>**：<span style="color:#e64340">不用于规避他人软件、平台或系统的授权与防护。</span>
- <span style="color:#e64340">**涉及录音**、录屏、剪贴板、文件遍历的功能，</span><span style="color:#ed7b2f">请确保你已取得被记录方的知情同意，并遵守当地法律法规。</span>

<span style="color:#e64340">**滥用后果自负。**</span> <span style="color:#ed7b2f">因使用者违反上述约定而引发的任何纠纷、损失或法律责任，均由使用者本人承担，与作者无关；作者不为任何滥用行为提供支持。</span>

<span style="color:#2ea121">如果你只是想做自动化办公、个人效率工具、无障碍辅助，这个库就是为这些场景准备的 —— 请让它待在这一侧。</span>

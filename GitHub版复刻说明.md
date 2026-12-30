# GitHub 版复刻说明

这份说明给准备把项目交给别人、放进 GitHub，或者让另一台电脑复刻的人使用。

## 先说清楚一件事

一句提示词不能凭空生成这套作品。真正能复刻的最小单位是源码、共用素材、六个奖项的订单模板和本机工具环境。最稳的交付方式是 GitHub 仓库加这份 README，再附一段给 AI 或协作者的执行提示词。

当前项目已经发布在 [xiaobai66-web/friend-awards-template](https://github.com/xiaobai66-web/friend-awards-template)。下面的命令用于克隆后复刻，也适合 Agent 阅读。

## 仓库里要放什么

建议把 `母版库` 作为仓库根目录，至少保留这些内容。

```text
README.md
开拍-v02.py
新订单-v02.py
一键接单-v02.ps1
README.md
共用/v02/*.py
共用/v02/cup.dll
共用/v02/cup.cpp
共用/build.ps1
素材/crown.png
素材/gold.png
素材/主持人开场.wav
素材/头像.png
年度鸽王/订单-v02.json
年度恋爱脑/订单-v02.json
年度酒桌战神/订单-v02.json
年度熬夜王/订单-v02.json
年度赖床王/订单-v02.json
年度摸鱼大师/订单-v02.json
```

成片、客户头像、客户录音、`work`、`已锁定` 和运行缓存可以不进公开仓库。干饭王小羊 v08 要继续留在私有基准目录，不要上传到公开仓库。

## 别人的 Windows 电脑第一次怎么做

先安装 Python 3.14、FFmpeg，并让 `python` 和 `ffmpeg` 能在 PowerShell 里直接运行。仓库带有已经编译好的 `cup.dll`，只想出片时不用安装 C++ 编译器。需要改奖杯渲染代码时，再安装 MinGW 并运行 `共用/build.ps1`。

在仓库根目录打开 PowerShell，执行下面的命令。

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install Pillow==11.3.0 numpy==2.4.4 scipy==1.17.1 soundfile==0.14.0 opencv-python==5.0.0
python -X utf8 -B 开拍-v02.py 年度鸽王 试跑_v01
```

成功后，`年度鸽王/试跑_v01` 里会出现 `颁奖.mp4`、`聊天.gif`、订单快照、时间线和复核报告。六套默认模板可以这样一起试跑。

```powershell
python -X utf8 -B 开拍-v02.py 全部 试跑六套_v01
```

## 换成自己的头像和文字

头像使用透明底 PNG。运行新订单工具时，按提示在头像上点左眼、右眼和唇中，回车保存校准点。

```powershell
python -X utf8 -B 新订单-v02.py 年度鸽王 A001 D:\素材\朋友.png 阿梨 他回我了
```

然后打开 `接单/A001/订单.json`，核对三条聊天短句、专属道具文字和录音路径，再开始渲染。

```powershell
python -X utf8 -B 开拍-v02.py 接单/A001/订单.json A001_v01
```

输出目录是 `年度鸽王/A001_v01`。其他五个奖项重复同样流程即可。每次使用一个新的版本名，程序不会覆盖已有版本。

如果只想用一句命令完成建单和首轮渲染，可以使用仓库自带的 PowerShell 包装脚本。

```powershell
.\一键接单-v02.ps1 -奖项 年度鸽王 -订单号 A001 -头像 D:\素材\朋友.png -昵称 阿梨 -感言 他回我了
```

它仍然会要求在头像上点左眼、右眼和唇中。三点校准是为了让不同人的脸能正确进入动作，不建议删掉这一步。

如果要使用自己的主持人声音，可以追加配音参数。

```powershell
.\一键接单-v02.ps1 -奖项 年度鸽王 -订单号 A001 -头像 D:\素材\朋友.png -昵称 阿梨 -感言 他回我了 -配音 D:\素材\我的声音.mp3
```

脚本会把声音转成 48 kHz 双声道 WAV 并写入订单。配音内容需要和项目的主持人开场字幕节奏相符，换成不同台词时要同步调整字幕时间。

## 这套程序实际做了什么

程序读取订单，先生成舞台、观众、追光、镜头和鼓点，再进入对应奖项的动作分支。头像、手臂、手指和道具按照锚点、遮挡层和接触阴影逐帧绘制，之后叠加字幕、配乐、现场声和动作拟音。最后用 FFmpeg 输出 720×1280 的 MP4 和 240×240 的聊天 GIF，并保存订单快照和时间线。

## 发布到 GitHub 前的命令

确认已经移除客户头像、客户录音、真实订单和私人基准后，在仓库根目录执行。

```powershell
git init
git add .
git commit -m "建立损友颁奖可复刻母版引擎"
git branch -M main
git remote add origin https://github.com/你的账号/损友颁奖模板.git
git push -u origin main
```

如果只想交给一个人，可以直接压缩仓库，不必公开 GitHub。无论哪种方式，都要把 Python 依赖、FFmpeg 要求、头像格式和第一条试跑命令放在 README 顶部，别人才能真正复刻。

## 当前项目的事实边界

这套六奖母版已经在本机完成渲染和文件级复核。配音当前只接入本地定稿录音的开场部分，完整真人配音仍需另录。第二位真人头像和真人试听还没有验证。公开仓库时不要把内部测试头像写成客户案例，也不要把本机已经通过的复核写成别人的电脑已经成功运行。

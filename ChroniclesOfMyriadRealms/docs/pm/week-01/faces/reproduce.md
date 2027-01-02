# 采集与核验

## 查看现成结果

先看[对照页](Review.html)，无需安装依赖。只读复查可在项目目录下执行下方命令。脚本会检查母版、D61 源、模型、每轮 45 张 Blender 照片、展示中的 424 张实景图、同步视频和本地链接。文件版本混用时会报出具体路径。

```powershell
python docs/pm/week-01/faces/verify.py
```

## 重新采集

仅供制作人员使用。导出会更新工作副本及展示文件，建议先在项目副本中用新轮号操作。下例使用 r99，已归档轮次不能重复覆盖。运行环境为 Windows、Blender 5.3、.NET 10 SDK、Godot 4.8 .NET、Python 3.14，安装有 NumPy、Pillow、imageio-ffmpeg。近景用项目自有的编辑母版。实景复用白芦津的场地、材质、动作、世界数据和控制器。原工程本体不读写此预览的角色模型。

```powershell
$dir = 'docs/pm/week-01/faces'
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
$env:GODOT_HOME = 'D:\Software\Godot_v4.8-stable_mono_win64'
$godot = Join-Path $env:GODOT_HOME 'Godot_v4.8-stable_mono_win64_console.exe'
$env:DOTNET_CLI_HOME = "$PWD\.godot\sdk"
$env:NUGET_PACKAGES = "$PWD\.godot\packages"
$rev = 'r99'
& $blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python docs/art/d65/render.py -- $rev
Copy-Item assets/HumanWardrobe/D65.py "docs/art/d65/$rev/D65.py"
```

先看本轮正面、斜侧和侧面。确认没有误换发型、眉眼、身形和角度后继续。导出前请保留源母版。导出器读取头部形态并为每款生成独立的游戏网格，计算 H13 的显示几何，沿用同一副 74 骨骼。存档记录网格摘要、固定参数、源文件和 GLB 的 SHA-256。

```powershell
function Invoke-BailuCapture([string]$path, [int]$limit) {
    dotnet build "$path/Daqianlu.csproj" --nologo -v:q /p:UseSharedCompilation=false
    if ($LASTEXITCODE -ne 0) { throw '编译失败' }
    $arguments = @('--path',(Resolve-Path $path).Path,'--resolution','1440x840','--position','-4000,-4000','--disable-vsync','--fixed-fps','60','--quit-after',$limit,'--','--realtime','--realtime-capture')
    $proc = Start-Process -FilePath $godot -ArgumentList $arguments -WindowStyle Hidden -PassThru -Wait -RedirectStandardOutput "$path/out.log" -RedirectStandardError "$path/err.log"
    if ($proc.ExitCode -ne 0) { throw '实景采集失败' }
}
python "$dir/stage.py"
& $blender -b -t 4 --factory-startup --disable-autoexec --python-exit-code 1 --python "$dir/export.py"
if ($LASTEXITCODE -ne 0) { throw '导出失败' }
Invoke-BailuCapture .godot/testing/d65pm 2600
python "$dir/collect.py" $rev --show
if ($LASTEXITCODE -ne 0) { throw '静帧校验失败' }
python "$dir/stage.py" --motion
Invoke-BailuCapture .godot/testing/d65motion 9400
python "$dir/movie.py"
& $blender -b -t 6 --factory-startup --disable-autoexec --python-exit-code 1 --python docs/art/d65/orbit.py -- $rev --all
if ($LASTEXITCODE -ne 0) { throw '绕视采集失败' }
python "$dir/orbit.py"
```

静帧含每款 25 个机位或动作、2 张较大场景图，另有 4 张全屏原图。动态检查再取每款起始帧。视频以 5 列 3 行封装，按行放女 01–07、男 01–06、女 00、男 00。H.264 有压缩，检查单个像素请用 PNG。对照页按原本像素读取两个区域。按帧对比的差异范围包含男女旧版对照。

[采集日志](history)中的 summary.json 按单像素最大通道差之和排序，供排查整块画面的变化。[QA 记录](../../../qa/d65/README.md)按通道差达到 16 的像素数比较，另行检查框外差异。两种排序可能给出不同的最近组合。两者都不能代替目视。

最终的网页总览图在 1456 像素宽的 Edge 桌面视口中截取对照页的 `#board` 元素，分别切换到正面特写、正面全头、放大检查特写与白芦津近景。每次更新母版后需重新采集，网页图片和实景播放不得混用不同版本。

## 页面复测与动作补拍

绕视相机与正面对照相机使用相同俯角和焦点。每个角度直接在 Blender 求值渲染，按 5 × 3 排列为 3000 × 1800 的 H.264 文件。0–90 号帧对应相机方位 −90° 到 +90°，画面上人物的朝向与相机公转方向相反。第 45 帧的原始 PNG 与正面原图逐像素核对。网页使用两块画布显示同一帧的两格图像，原始角度之间不插帧。

页面检查需要 Edge 和能加载 playwright 的 Node.js。第一条命令会更新四张总览图。第二、三条是可选的完整屏幕复测。保留同轮未压缩的 PNG，在原生像素大小下抓取 3,128 对画面，按同帧 15 人脸部区域的 RGB 均方差核对人物，核对显示误差和选取区域。结果包含页面脚本哈希。临时输出位于 `.godot/testing/d65pm/display`。

```powershell
node "$dir/review-check.cjs"
node "$dir/screen-test.cjs"
python "$dir/screen-check.py"
```

如需复核长时间打开网页后的播放与换脸，可执行 `node "$dir/playback-check.cjs" 41`。每轮间隔一分钟，单轮默认约十秒。浏览器日志在 `.godot/testing/d65pm/playback-41.json`，时间戳按 UTC 记录。

挥砍与横劈补拍使用 4.4 倍，开启武器。动作名、朝向和帧号编码在目录名中。例如 `cut-7-25` 表示朝东南挥砍第 25 帧。原图位于 `.godot/testing/d65contact/.godot/testing/d65`。取景矩形为 1440 × 840 窗口中从 (480, 140) 起的 480 × 480 区域，检查头部附近的遮挡，不保证兵器末端始终在框内。

```powershell
python "$dir/stage.py" --contact
Invoke-BailuCapture .godot/testing/d65contact 19520
```

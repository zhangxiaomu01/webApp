# D67 · 白芦津居民独立验收

[首轮冻结版](r1/final/README.md)通过。衣冠组合、居民身份、街景中的走停和换种都核对到了实际场景。保留[首轮资产、发型及桥头问题](r1/README.md)作为修前证据。没有把多人合影或静态人像当作街景行为验收。

## 复测方法

从工程根目录用 PowerShell 运行，需已构建版本和对应实拍包。脚本将预览项目拷贝到同深度的新目录，隔离 APPDATA，仅读旧版模拟与美术文件。若已存在同名输出，请使用新的测试名。未使用 GUI。

~~~powershell
$test='tests/e2e/d67'
$name='recheck'
& "$test/run.ps1" -Run $name -Repeats 2
$q=".godot/testing/d67qa/$name"
$b='C:/Program Files/Blender Foundation/Blender 5.3/blender.exe'
$flags=@('-b','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','1')
$env:OPENBLAS_NUM_THREADS='1'
$gl="$q/assets/HumanCrowd/Human.glb"
& $b @flags -P "$test/catalog.py" -- "$q/catalog.json" "$q/rest.npz" --candidate assets/HumanWardrobe/Human-D67.blend
& $b @flags -P "$test/inspect_asset.py" -- $gl "$q/rest.npz" "$q/asset.json"
& $b @flags -P "$test/hair_profiles.py" -- $gl "$q/profiles.json"
~~~

- [母版检查](../../../tests/e2e/d67/catalog.py)读 D59、D61 与 D67。省略 --candidate 时独立重建原 D65 参考。核对关骨架变形后的形态键、三角拓扑、衣装与眼眉，保留临时坐标用于对照。
- [GLB 检查](../../../tests/e2e/d67/inspect_asset.py)按模型坐标系变换逐三角面角点比对，另取正、斜向视线检查额发，并测八向待机领口。与 D65 参考再比一次可区分哪几件被修改。[发型比较](../../../tests/e2e/d67/hair_profiles.py)对同一人物按 20 种发式比较 190 对几何轮廓。
- [隔离入口](../../../tests/e2e/d67/run.ps1)和[场景驱动](../../../tests/e2e/d67/residents.gd.txt)直接运行已构建的游戏。时刻和骨姿数列依次为该动作组人数、独立播放位置数、独立姿态哈希数。每次以开局身份审阅同一批 64 人。

## 独立模拟对照

[固定时刻](../../../tests/e2e/d67/stock.json)来自 R9 的 8E63FFCD 程序集。以下另以旧程序集只读重算五个时刻，需 PowerShell 7.6 和 .NET 10。若 R9 编译产物已不在本机，使用已归档的原版本程序集传给 -Reference。核对 PM 的图册时，使用与采集清单相同的构建目录。

~~~powershell
foreach ($minute in 680,699,745,851,1074) {
  & "$test/stock.ps1" -Minute $minute | Set-Content "$q/stock-$minute.json" -Encoding utf8NoBOM
}
python -B "$test/album.py" docs/pm/week-01/crowd $q $q "$q/album.json" --build .godot/testing/d67tech/live
~~~

[原模拟参考脚本](../../../tests/e2e/d67/stock.ps1)和[相册复核](../../../tests/e2e/d67/album.py)分别从未整合居民衣冠的旧模拟、真实游戏操作结果和实录包取数据。场景点位记录并不直接给出整个人物像素轮廓，因此另有人工实拍核对。

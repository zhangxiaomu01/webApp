# 白芦津独立验收

从项目根目录运行，先确认 .NET 10 SDK 和 Godot 4.8 .NET 的位置。下列入口按项目是否包含 `src/Region.cs` 自动选择版本。

```powershell
dotnet run --project tests/e2e/Acceptance.csproj -c Release
dotnet build Daqianlu.csproj
./tests/e2e/scene.ps1
```

区域版使用 [Check.cs](region/Check.cs) 和 [场景输入](region/scene.gd)。也可以用 [区域版验收记录](../../docs/qa/region.md) 中列出的显式命令。场景测试每次在 `tests/e2e/obj/` 下创建独立目录，验证存档路径后才发出游戏输入，不读取玩家存档。

本目录的 `Acceptance.cs` 和 `scene.gd` 保留首版规则。需要复现[首版结果](../../docs/qa/demo.md)时，请用首版归档内的同版程序和测试，避免将旧坐标和开局规则套在区域版上。

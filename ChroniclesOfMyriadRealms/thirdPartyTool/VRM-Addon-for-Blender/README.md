# 《大千录》VRM 工具

[会议纪要 D49](../../docs/pm/week-01/minutes.md#d49) · 2027-01-01 · 本机已配置并验证

| 项目 | 位置 |
| --- | --- |
| VRoid Studio | `G:\SteamLibrary\steamapps\common\VRoid Studio\VRoidStudio.exe`，已确认存在 |
| Blender 5.3.0 | `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe` |
| [VRM format 4.10.8](https://github.com/saturday06/VRM-Addon-for-Blender/releases/tag/v4.10.8) | 本目录的 `VRM_Addon_for_Blender-Extension-4_10_8.zip`，使用扩展版 |
| Blender 本地扩展仓库 | `Daqianlu` 指向本目录下的 `extensions`，从 `extensions\vrm` 加载 |
| 偏好备份 | `%APPDATA%\Blender Foundation\Blender\5.3\config\userpref.before-daqianlu-vrm-20270101-225016.blend` |

官方 ZIP 的 SHA-256 为 `46ed8b2aa6d1fadb7dc6e22b43959fef28561b97241cb822835558d8f4a93f3b`。本地已核对 ZIP 与解压后的插件文件。Git 保存说明和脚本，忽略第三方包、已安装扩展和缓存。Godot 跳过整个 thirdPartyTool 目录。

## 使用与复核

在 VRoid 中保留可编辑的 .vroid 源文件，并导出 .vrm。在 Blender 的文件菜单选择导入或导出 VRM。项目目录内的扩展对当前 Windows 用户的 Blender 5.3 全局生效，正常启动时会加载。保持该目录可信，避免手工混入其他扩展。如果移动项目，先在 Blender 偏好设置中将 Daqianlu 本地仓库指向新的 extensions 目录。要停用时，在偏好设置中禁用 VRM format 即可。

本机无需再次安装。其他机器复装时关闭 Blender，在项目根目录执行 [setup.ps1](setup.ps1)。脚本在缺少 ZIP 时下载指定的官方版本，检查校验值，保留已存在的解压目录。若文件不同会停止，不覆盖已有插件。首次启用时先备份偏好，再从独立后台进程保存配置。[enable.py](enable.py) 负责注册与检查路径。

```powershell
& '.\thirdPartyTool\VRM-Addon-for-Blender\setup.ps1'
```

[verify.py](verify.py) 在另一个新进程中用临时人形骨架、绑定方块与 MToon 材质完成 VRM 1.0 导出及回读。2027-01-01 两轮均通过。骨骼数 54，髋部映射、网格绑定、材质类型、模型名称与版本复核通过。原 Blender MCP 仍启用。测试文件自动清理，未改动白衣女修源工程。

下一步可用 VRoid 实际导出的角色复核发丝、眼睫毛透明度、手指、表情、衣装与动作复用。本次未测试真实 VRoid 角色、VRM 0.x 或 Godot 运行效果。

# 扶摇国战 · 多版本资源包

一套素材源（`tools/make_pack.py`）自动生成四份 Minecraft Java 资源包：

| 客户端版本 | 协议号 | 资源包格式 | 输出文件 |
|---|---:|---:|---|
| 1.21.11 | 774 | 75.0 | `packs/fuyao-nationwar-1.21.11.zip` |
| 26.1.2 | 775 | 84.0 | `packs/fuyao-nationwar-26.1.2.zip` |
| 26.3 | 777 | 97.1 | `packs/fuyao-nationwar-26.3.zip` |
| 26.4.1 | 779 | 104.0 | `packs/fuyao-nationwar-26.4.1.zip` |

推送 `main` 后由 GitHub Actions 自动构建并推送到 `dist` 分支；服务端按 ViaVersion 上报的客户端协议号下发对应资源包。素材包含手枪/步枪/坦克物品模型与像素图标、3D 坦克展示模型、枪响/步枪/开炮/换弹/引擎音效。

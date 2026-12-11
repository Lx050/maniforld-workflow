# 吧唧封面兼容性检查

把实物吧唧固件（[Akira-TL/xian-frim](https://github.com/Akira-TL/Xian-frim)）中**真实的**
`main/services/cover/cover_transfer.c`、`cover_jpeg.c` 与 LVGL 9.3.0 的 tjpgd 编译成主机程序 `harness`，
再让 Chromium 运行网页里真实的 `renderCoverJpeg` + `uploadCover`，把每个 BLE 写入包交给固件代码处理：

- 协议：开始 / 分片 / 状态核对 / 提交 / 恢复默认，`revision` 递增
- 固件端 CRC 与 JPEG 完整解码（360×360 基线）
- 输出固件解码后的 RGB565 屏幕像素（PPM），用于目视检查颜色与布局

```bash
./tools/badge-cover-check/run.sh            # 全部 PASS 退出码 0
OUT=/tmp/covers ./tools/badge-cover-check/run.sh
```

它不替代实物验收：蓝牙连接、圆屏显示和断电保留仍需在真实吧唧上确认。

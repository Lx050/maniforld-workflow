#!/usr/bin/env python3
"""生成烧录网页（/flash）用的固件清单 web/public/firmware/manifest.json。

更新固件时：把新文件放进 web/public/firmware/<目录>/，改下面 DEVICES 里的目录和版本，再运行本脚本。
地址来自各自构建产物（吧唧：xian-frim 烧录包的 flasher_args.json；记忆站：arduino-cli --export-binaries），不要猜。
"""

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "web" / "public" / "firmware"

DEVICES = {
    "badge": {
        "kind": "badge",
        "name": "电子吧唧",
        "chip": "ESP32-S3",
        "min_flash": "16MB",
        "version": "长安游迹 cover-v9",
        "dir": "badge-cover-v9",
        "source": "https://github.com/Akira-TL/xian-frim（MIT，见 LICENSE.txt）",
        "parts": [
            (0x0, "bootloader.bin"),
            (0x8000, "partition-table.bin"),
            (0xD000, "ota_data_initial.bin"),
            (0x10000, "srmodels.bin"),
            (0x100000, "xiaozhi.bin"),
        ],
    },
    "station_c3": {
        "kind": "station",
        "name": "NFC 记忆站",
        "chip": "ESP32-C3",
        "min_flash": "4MB",
        "version": "1.3.1",
        "dir": "station-1.3.1-esp32c3",
        "source": "firmware/memory_station（GitHub Actions 构建）",
        "parts": [
            (0x0, "memory_station.ino.bootloader.bin"),
            (0x8000, "memory_station.ino.partitions.bin"),
            (0xE000, "boot_app0.bin"),
            (0x10000, "memory_station.ino.bin"),
        ],
    },
    # 经典 ESP32 的引导程序在 0x1000（C3/S3 在 0x0）
    "station_esp32": {
        "kind": "station",
        "name": "NFC 记忆站",
        "chip": "ESP32",
        "min_flash": "4MB",
        "version": "1.3.1",
        "dir": "station-1.3.1-esp32",
        "source": "firmware/memory_station（GitHub Actions 构建）",
        "parts": [
            (0x1000, "memory_station.ino.bootloader.bin"),
            (0x8000, "memory_station.ino.partitions.bin"),
            (0xE000, "boot_app0.bin"),
            (0x10000, "memory_station.ino.bin"),
        ],
    },
}


def main() -> None:
    out = {}
    for key, d in DEVICES.items():
        parts = []
        for address, name in d["parts"]:
            data = (ROOT / d["dir"] / name).read_bytes()
            parts.append({"address": address, "path": f"{d['dir']}/{name}", "size": len(data),
                          "sha256": hashlib.sha256(data).hexdigest()})
        out[key] = {k: v for k, v in d.items() if k not in ("parts", "dir")} | {"parts": parts}
    (ROOT / "manifest.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

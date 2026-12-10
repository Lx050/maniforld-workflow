# scripts

《陈到功成》日记页与背面页用到的脚本。都是当时会话里实际运行过的版本，路径按当时的环境写死，换环境时改文件开头的路径即可。

| 文件 | 作用 | 怎么用 |
|---|---|---|
| `build.py` | 生成 `chen-chengfeng/diary/index.html` 和 `diary/back/index.html`；给 `diary.css`、`leaf.js` 生成内容哈希副本 | 改页面文字只改这里的数据（`leaf(...)`、`bleaf(...)`、`PHOTO`），然后 `python3 build.py` |
| `art.py` | 生成所有 SVG：写意花枝、小花、题图、印章、页边小画、页角、纸张滤镜、“正”字计数 | 被 `build.py` 引用；主页的花枝也由它生成后替换进 `chen-chengfeng/index.html` |
| `album.py` | 从 Google 相册共享链接解析照片、拼总览图、处理挑中的照片 | `python3 -I album.py list <链接> <工作目录>`，再 `python3 -I album.py pick <工作目录> <输出目录> 9=p-0703 ...` |
| `album/meta.json` | 12 张照片的尺寸，`build.py` 写 `<img width height>` 时用 | 由 `album.py pick` 生成 |
| `check_pages.js` | Playwright 截图与检查：桌面 / 手机、浅色 / 深色，点页角、拖页角、切人称、点“何止” | `node check_pages.js`，截图写到脚本里的 `S` 目录 |

注意：

- `build.py` 里 `ROOT = "/home/user/biographies/chen-chengfeng"`，`check_pages.js` 里的 `R`、`S` 也是绝对路径。
- `build.py` 会删除旧的哈希文件再写新的，所以哈希文件不要手改。
- `build.py` 的文案是第 5 轮改写后的版本；第 5 轮时它先读入 `leaves_new.py`、`back_new.py` 再替换，这里保存的是替换完成后的结果，不再需要那两个文件。

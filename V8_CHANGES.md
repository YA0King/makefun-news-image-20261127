# 11-27 新闻图 v8 — 换图记录

v8 = v7 只换 3 张中卡图，其余一律不动。逐像素 diff 验证：
entry_v7.png → entry_v8.png，变化只发生在 3 个中卡场景框内，
框外变化像素为 0（全部文字、版式、字号、颜色、地图、数字条、
UTC 条、ALSO、DATE CHECK 与 v7 完全一致）。

## 换了哪 3 张（为什么换）

用户 2026-11-28 21:39 反馈：部分插画辨识度偏低、图文对应弱。
三张旧图的问题与新图：

1. **#6 "Erdogan signs Mecca defence pact into law"**
   - 旧：`media-generation-mid-document-pact-0-cf02c93d-7802-46e7-987c-015531fd2aca.png`
     纸张/书本场景，与"签署防务协议"主题关联弱。
   - 新：`media-generation-mid-handshake-pact-0-bb947777-5b98-402a-ad01-c4c4626d3b99.png`
     两位官员在大厅握手签约，身后三面国旗，桌上有签署文件与印章。
     握手与国旗完整可见，主题一眼可辨。
   - 小瑕疵（已核实、可接受）：卡片槽 192×66（约 2.9:1）中心裁剪后，
     两人头顶在额前处被裁去少许；握手主体、国旗、大厅均完整，
     缩略图下仍清晰可读为"签约握手"。如要改善需改裁剪偏移，
     本次按任务要求沿用 v7 同款 cover_paste 中心裁剪，未改。

2. **#9 "155 drones hit Ukraine overnight"**
   - 旧：`media-generation-mid-drones-flat-0-b275ffc2-d857-4eb6-b941-87fa1d4db1e4.png`
     夜景图，缩小后不易一眼对应无人机袭击。
   - 新：`media-generation-mid-drones-city-0-b72670a4-bb5f-4f6a-9908-37834f2c995c.png`
     深蓝夜空下数十架无人机剪影飞越城市天际线，多道黄色探照灯光束、
     右上角防空火光。无人机群在卡片尺寸下仍可辨认，主题明确。

3. **#12 "Gunmen kill 17 villagers in Plateau state"**
   - 旧：`media-generation-mid-explosion-flat-0-c758416f-20d8-410d-94cf-16c720ff3ac6.png`
     爆炸图，缩小后不易对应村庄遇袭。
   - 新：`media-generation-mid-village-attack-0-cd480e17-b329-4095-a05e-96c386eb577f.png`
     黄昏橙红天空下茅草村庄，一间茅屋燃起高大橘色火焰、浓烟，
     金合欢树剪影。火焰与村庄主体完整，主题一眼可辨。
   - 小瑕疵（已核实、可接受）：原图底部的村民逃离剪影在中心裁剪后
     被裁出框外；燃烧的村庄本身已足够表达"村庄遇袭"，无歧义。

## 拼贴方式

与 v7 完全相同：`cover_paste` 中心裁剪 cover-fit + LANCZOS，
不拉伸。其余 10 张图、全部文字、版式、字号、颜色、地图一律未动。
渲染脚本 `render_v8.py` 由 `render_v7.py` 复制，仅改 3 个文件名、
默认输出名与版本注释。

## 验证结果

- 尺寸 1024×1024，610,864 字节（≤1MiB）。
- 两次渲染 SHA 一致：
  `56c2b54951ec167959f865949a95677219f857d7f61e162c60e72a954f6a39d2`
- 隔离复演两次 exit 0（`unshare --net --mount --pid --fork --mount-proc`，
  仓库只读挂载于 /bot、输出 /output、1 CPU、ulimit -v 524288、
  timeout 60；网内连 1.1.1.1:443 报 OSError 101，touch /bot 报只读；
  两次产物 SHA 均与 entry_v8.png 一致）。
- 亲眼看过全图与 3 张卡片放大裁剪：风格仍统一扁平插画，
  无文字错乱、无裁切事故（除上述两处已注明的小裁剪外）。

## 状态

停在 GitHub 上传前。未打 bundle，未跑 kit check/submit（父代理做）。

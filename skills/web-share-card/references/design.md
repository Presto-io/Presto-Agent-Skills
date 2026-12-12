# 网页分享卡片设计

Arc 的 5-Second Previews 对应悬停时快速获取链接上下文。Peek 是点击链接打开的小窗口。Presto 版采用宽 912 像素、高度随内容变化的浅色竖卡。顶部居中完整展示网页分享图，正文以加粗的一句话总结开场，中部是带线性图标的要点，页脚左侧显示主域名，右侧固定显示 **Mrered Cio**。原链接随图片发送。

资料：[Arc macOS 发布记录](https://resources.arc.net/hc/en-us/articles/20498293324823-Arc-for-macOS-2024-2026-Release-Notes) · [Arc 关于 5-Second Previews 的说明](https://resources.arc.net/hc/en-us/articles/44413577819159-Arc-Sunset-Frequently-Asked-Questions)

`highlights` 是最多四个对象的数组，每项填写 `icon`、`label` 和 `text`。图标可选 `document`（内容）、`tool`（工具）、`people`（参与）或 `check`（条件或许可）。标签随内容变化。每条集中写一个有来源的事实，优先使用短句。临时头图必须是实际页面素材，渲染器仅内嵌本地 PNG/JPEG，最大 5 MB。

每条要点在同一文本区域排版，粗体标签后直接接全角冒号和常规字重说明。正文与分割线共用右边界，图标优先按标签和正文的语义类别自动选择。GitHub 等网站提供分享图时优先使用原图。

## 固定尺寸与动态高度

- 画布宽 912 px。头图区域在 (6, 6)，宽 900 px、高 473 px、圆角 20 px，原图居中等比完整显示。缺图时收起图片区。
- 正文首行用简短定位短语，概括网页用途。总结、要点标签与说明均为 38 px，总结与标签加粗。总结左边距 51 px，图标中心横坐标 68 px，要点从 123 px 排到 861 px。
- 有头图时总结首行基线为 564 px。相邻条目基线差 72 px，段内续行增加 56 px。长文换行撑高卡片，字号和头图尺寸固定。
- 最后一行基线下方 62 px 起为浅紫色页脚，虚线分隔，页脚高 146 px，主域名和署名为 34 px。

## 最小输入示例

```json
{"url":"https://example.org/guide","domain":"example.org","description":"课程讲义制作指南","highlights":[{"label":"教学材料","text":"整理课程知识点"}]}
```

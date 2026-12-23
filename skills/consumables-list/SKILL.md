---
name: consumables-list
description: 根据课程名称、历史申报表及实际用量，按六列课程实习耗材模板生成可编辑 XLSX。当用户要求报课程耗材、更新历史耗材表或按人均/班级测算课程备料时使用；不用于系部库存核签或采购审批。
metadata:
  portability: canonical
  supported-runtimes: [Codex, Claude Code, Gemini CLI, OpenCode, OpenClaw, Hermes Agent, DeepSeek Harness]
---

# 课程实习耗材表

1. 读取用户给的本期课程信息及历史参考表，逐项核对材料名称、规格、单位、历史数量与口径。新材料、改变规格、停用条目要有依据；历史班级总量不是本期总量，也不是人均量。
2. 先按用户指定口径；如果未指定，而参考口径与本期人数也不能确定，优先询问数量是人均还是班级总量。按班级测算时区分人数、组数、课次、共用材料、包装换算及是否已含损耗。不得把组用或班级共用量直接乘人数。无依据的规格或数量留空并在备注说明；估算在备注标注依据，不虚构课程代码和阶段。
3. 将已核实数据写成 UTF-8 JSON，执行 `python3 scripts/render.py input.json output.xlsx`（路径相对于技能目录；Python 3.9+，无第三方依赖）。内部 JSON 不作为附件。课程代码或阶段缺失显示“待确认”。
4. 用可写的临时位置生成候选文件，回读 XLSX：三张工作表及顺序、Sheet1 两处合并、六列表头、原列宽和打印设置、序号与明细、数量的数值类型及备用空行；原稿只读、不覆盖已有输出。只输出本次课程，不沿用模板示例数据。通过回读后，按工作区交付约定发布正式 XLSX。

## 输入约定

```json
{
  "course": "示例实训",
  "course_code": null,
  "stage": null,
  "quantity_basis": "人均",
  "items": [
    {"name": "样品材料", "spec": "10 mm", "unit": "片", "quantity": 2, "note": "每人2片，参照上期实训"}
  ]
}
```

`quantity_basis` 直接写实际口径，例如“人均”或“班级合计（40人）”，显示在原第二行，不改变“数量”列表头。数量只接受非负数或 `null`；不同规格分行，数量未知时备注说明。每册保留 20 个明细行。超过 20 项时与用户确认分册或另行扩展，不漏项或擅改版式。

## Runtime Adapter Notes

| 运行时 | 使用方式 |
| --- | --- |
| Codex、Claude Code、Gemini CLI、OpenCode | 从已配置的技能根加载完整目录。在可写工作区用终端调用 Python 3.9+，回读后交付 XLSX。 |
| OpenClaw | 从已启用的技能根加载完整目录，在沙箱允许的路径运行 Python 并交付 XLSX。 |
| Hermes Agent | 从已启用的 Presto 技能分组加载。正式工作资料按已配置的 UWS 约定定位和登记，回读后用当前会话原生附件交付。 |
| DeepSeek Harness（DSH） | 将整目录放入已配置的技能根。先确认终端有 Python 3.9+ 且对工作目录有写权限。沙箱文件按当前工作区允许的方式交付。 |
| HarmonyOS（DSHM） | 沿用 DSH 发现方式。先验证终端 Python 3、模板读取和工作区写权限，回退到沙箱时用平台提供的发布入口交付 XLSX。当前未实机验证。 |

模板仅包含通用版式和字段。仅使用用户授权的参考文件，不覆盖原始工作簿，不将原件、成品、私有路径或台账写入技能仓库。

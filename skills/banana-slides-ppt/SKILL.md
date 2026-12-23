---
name: banana-slides-ppt
description: 使用 6800 上的 Banana Slides 服务创建、编辑、生成、监控和导出演示文稿；需要直接调用 banana-cli 时使用本技能。
metadata:
  short-description: 通过 banana-cli 控制 6800 Banana Slides
  version: "0.2.0"
  portability: canonical
  supported-runtimes:
    - Codex
    - Claude Code
    - Gemini CLI
    - OpenCode
    - OpenClaw
    - Hermes Agent
    - DeepSeek Harness
---

# Banana Slides PPT

Banana Slides is the presentation service running in the 6800 Docker stack.
The official CLI follows the command reference at
`https://docs.bananaslides.online/zh/cli`.

## 使用条件

- 用户要求在 6800 的 Banana Slides 中创建、修改、生成、查询任务或导出 PPTX/PDF
- 任务需要保留项目 ID、任务状态和可恢复的导出结果
- 用户已授权访问后端、上传材料或消耗模型/图片配额

## Runtime entry points

Codex and other local runtimes use:

```bash
scripts/banana-cli-6800 --help
```

运行时提供的 `scripts/banana-cli-6800` wrapper 默认指向
`http://192.168.31.204:5000`。如果该 wrapper 不存在，使用已安装的
`banana-cli`，并显式设置 `BANANA_CLI_BASE_URL`。写入或生成前先检查服务：

```bash
BANANA_CLI_BASE_URL=http://192.168.31.204:5000
curl -fsS "$BANANA_CLI_BASE_URL/health"
scripts/banana-cli-6800 --json projects list --limit 10 --offset 0
```

6800 上的 Hermes 使用：

```bash
/opt/data/bin/banana-cli
```

Hermes 使用 host networking，`http://127.0.0.1:5000` 指向同一后端。

## 流程

1. 整目录加载本技能，核对 CLI 入口、后端地址、访问码来源和授权输出目录
2. 先执行 health 检查和只读项目列表，确认连接与权限
3. 每位选手或项目独立创建、记录项目 ID，按需运行 workflow、查询任务并恢复中断任务
4. 在独立临时目录导出 PPTX、可编辑 PPTX、PDF 或图片归档，核对文件可读、页数、标题和归属后再交付
5. 把失败响应、任务 ID 和剩余状态如实记录，不以 CLI 返回成功替代导出文件核验

## Command groups

Use `--json` for machine-readable output and unique short ID prefixes where
the CLI supports them.

- `projects` manages projects and the working project context
- `workflows` runs outline, descriptions, images, and full generation
- `pages` edits outlines, descriptions, images, versions, and ordering
- `materials`, `refs`, and `templates` manage project inputs
- `tasks` reads status and waits for resumable background work
- `exports` produces PPTX, editable PPTX, PDF, or image archives
- `renovation`, `styles`, `settings`, `files`, and `run` cover the remaining API

Generation, image creation, renovation, and export can consume model or image
quota. Run them only when requested. Use absolute paths for file arguments and
write outputs to the authorized task directory.

## 验证

- `banana-cli --help` 或 wrapper `--help` 能返回命令帮助
- health 检查成功，且 `--json projects list` 返回合法 JSON
- 生成后任务状态达到完成，导出文件存在、非空并可被对应查看器读取
- 失败或中断时能用项目 ID、任务 ID 查询现状，不重复创建同一项目

## 安全

- 只读取用户授权的源文件和材料，只向用户授权的交付目录写入导出物
- 访问码只从已有环境变量或 CLI 配置读取，不在提示词、日志或提交中输出
- 不自动安装 CLI、修改 6800 Docker、重启服务、改变 Hermes 配置或上传未授权材料
- 生成、图片、翻新和导出可能消耗配额，只有用户明确要求时执行
- URL、输出路径和文件参数使用绝对路径或明确的已授权地址，拒绝把不明路径当作交付目录

## Runtime Adapter Notes

| Runtime | Entry point | Verification |
| --- | --- | --- |
| Codex | `scripts/banana-cli-6800` | `curl -fsS http://192.168.31.204:5000/health` then `--json projects list` |
| Hermes Agent | `/opt/data/bin/banana-cli` | `curl -fsS http://127.0.0.1:5000/health` inside `hermes-latest` |
| Claude Code | 使用已安装的 `banana-cli` 或运行时提供的 wrapper | 显式检查 PATH、后端 health 和授权输出目录 |
| Gemini CLI | 使用项目上下文登记的完整技能目录和 `banana-cli` | 核对沙箱允许网络、输入读取和输出写入 |
| OpenCode | 使用已核验的 CLI 入口，发现失败时显式调用 | 核对命令白名单、后端 health 和输出文件 |
| OpenClaw | 安装期核对完整技能目录、CLI、网络和 allowlist | 未实测自动发现时只用显式 CLI fallback |
| DeepSeek Harness | 整目录放入 `.dsh/skills`、`.agents/skills` 或 `customSkillDirs` 直属层 | 核对工具插件、网络、输入读取和授权输出写入 |

自动发现、wrapper 挂载、访问码配置和后端连通性都必须在目标 runtime 安装期实测，不能仅凭本文件推断。

HarmonyOS（DSHM）沿用 DSH 发现方式。先核对沙箱能调用 CLI 或受支持的服务入口、访问后端、读取授权素材并写入导出位置。当前未实机验证。

## 沿用原稿样式与混编

改版、学校汇报或需要混合 Banana 与可编辑页面时，先按[原稿改版与混编验收](references/deck-workflows.md)整理逐页任务、提取空白样式和分配页面职责。项目 ID、任务等待和 CLI 导出沿用本技能前述入口。Hermes 正式业务资料如已启用 UWS，按本机私有工作区契约定位来源、续接任务和登记成品。

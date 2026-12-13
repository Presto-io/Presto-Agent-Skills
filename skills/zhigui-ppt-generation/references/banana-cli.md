# Banana CLI 适配

以 [官方中文 CLI 文档](https://docs.bananaslides.online/zh/cli)、`banana-slides-ppt/SKILL.md` 和当前安装版本的 `--help` 为准。6800 运行时的入口、后端地址、访问码和输出权限由 `banana-slides-ppt` 技能负责。用户已配置的连接按 CLI 自身优先级读取，命令行参数 > `BANANA_CLI_*` > `~/.config/banana-slides/cli.toml` > 默认值。访问码使用现有环境变量或配置传递。

不要在本技能内复制 Banana CLI wrapper，也不要假设当前 6800 的网页容器或其他 PDF 容器提供相同 API。依赖技能缺失、后端不可达或 CLI 未安装时，保留提示词并报告实际状态。

## 检测

1. 先找 PATH 中的 `banana-cli`，再检查已知官方项目工作树是否可用 `uv run banana-cli`，或是否存在用户配置的 Banana 工具入口。项目内调用以已安装环境为先，避免探测时触发安装。明确已配置的远程入口按现有方式调用。
2. 以 `banana-cli --help` 核对入口，以 `banana-cli --json --request-timeout 8 projects list --limit 1 --offset 0` 验证后端与权限。仅记录成功、连接失败、鉴权失败或命令差异，避免输出已有项目详情和访问码。命令缺失且没有已配置后端时交付提示词。后端可用且只有 CLI 缺失时，可用用户授权范围内的官方入口，官方仓库的安装方式为 `uv sync`、`uv run banana-cli --help`。

## 单人项目

每位选手使用自己的提示词路径和项目 ID。下方命令为本地入口示例。项目内入口在官方仓库用 `uv run banana-cli` 替换。当前版本支持的全局选项放在命令组前。

```bash
banana-cli --json projects create --creation-type idea --idea-prompt "$(cat "$prompt_path")"
banana-cli --json workflows full --project-id "$project_id" --language zh --pages "$page_count"
banana-cli --json exports pptx --project-id "$project_id" --output "$output_path"
```

从创建响应 `.data.project_id` 读取并保存 ID 后再继续。每步失败即检查该人的实际状态。多行 Markdown 经引号作为一个参数传入。若版本支持文件输入，按其帮助使用。若需要保留参考图片，查 `materials upload --help` 及工作流实际引用方式。需可编辑时用 `exports editable-pptx --project-id "$project_id" --output "$output_path"`，按实际产物核对可编辑性。 `--pages` 是模型提示，导出后核对实际页数。导出到独立临时目标，核验后放入选手目录。

## 批量与恢复

批量可按人运行上述命令，也可按官方 JSONL 模式让每行仅包含一个选手的独立完整提示词与唯一 job ID。使用程序序列化 UTF-8 JSON，保留 Markdown 换行。只在确需批量执行时创建清单。

```json
{"job_id":"unique-candidate-version","job_type":"full_generation","creation_type":"idea","idea_prompt":"这一位选手的完整提示词","language":"zh","export":{"formats":["pptx"]}}
```

```bash
banana-cli run jobs --file jobs.jsonl --report report.json --continue-on-error --timeout-sec 3600 --state-file state.json --done-marker-file done.json
banana-cli run monitor --state-file state.json
banana-cli tasks status --project-id "$project_id" --task-id "$task_id"
```

根据任务报告及项目 ID 下载每份导出文件，并检查输出和该人对应。超时或中断时先查任务和已存在的导出再恢复。完成标记随本次批次保存。文档中的 `reference_files` 和 `material_files` 批量字段接收绝对路径，个人佐证只随对应任务传入。

# HarmonyOS PC 仓库开发工作流

在 DSHM 的 HarmonyOS PC 会话里，用**原生 Git 管本地工作树、暂存区和提交，Dulwich 只管 GitHub HTTPS 传输**。仍是同一个标准 `.git` 仓库；没有镜像、远程中继、自制提交 API 或长期后台服务。Linux/macOS 或修复了原生 Git 的鸿蒙环境可继续用原生 `git fetch` 和 `git push`，无需转换仓库。

适用条件：当前仓库的 `origin` 是 `https://github.com/Presto-io/Presto-Agent-Skills.git`，终端能运行 `git`、`python3` 和 `gh`。不适用于 DSH 内嵌 `python` 工具，也不代表手机或平板端已验证。这个入口不替换 `presto-toolchain-and-upgrade` 的跨设备安装同步引擎。

## 一次准备

在已签入 `gh` 的终端中从仓库根执行：

```bash
gh auth status --hostname github.com
# 未登录才执行：gh auth login --web --hostname github.com --git-protocol https
python3 -m pip install --only-binary=:all: --target "$HOME/.local/share/presto-git/dulwich-1.2.22" \
  -r scripts/harmonyos-git-requirements.txt
git config --local maintenance.auto false
python3 scripts/harmonyos-git.py remote-tip main
```

已安装且能通过检查时不必重复 `pip install`。凭据只由 `gh` 管理，不复制到 Git URL、配置变量、命令行参数或仓库。无系统钥匙串的环境里 `gh` 可能以明文保存凭据，勿导出其配置目录或共享应用数据。HTTPS 使用 certifi 的 CA 根证书和主机验证；下载失败先检查网络与证书，不关闭验证。原生 Git 的 `maintenance.auto=false` 仅限本仓库；已确认本机 Git 创建子进程时可能触发 `run-command.c:525`。

## 每次开发

1. `git status --short` 检查工作树，不在已有未提交工作上直接切换、重置或快进。运行 `python3 scripts/harmonyos-git.py fetch main` 获取 `refs/remotes/origin/main`。此命令只写 Git 对象和对应跟踪引用，不更新本地分支、工作树或暂存区。
2. 工作树干净时，使用 `git switch -c feat/<主题> origin/main` 从最新主线开分支。更新已存在且只落后的分支时，在该分支、工作树干净的情况下运行 `git merge --ff-only origin/main`（同步主题分支则先抓取对应主题分支，再合并 `origin/<分支>`）。出现分歧就停止，检查 `git log --left-right --oneline HEAD...origin/main`，不要强推掩盖冲突。已有未提交修改时先在原分支审阅和保存，不要贸然套用开分支步骤。
3. 按仓库规则运行适用的检查，显式 `git add -- <审阅过的路径>`，用 `git diff --cached` 审查内容并提交。仓库公开，严禁包含真实学生资料、照片、凭据、私有路径及成品；参考[简历发布规则](../skills/graduate-resume/references/repository-publication.md)。
4. 推送前用 `git log origin/main..HEAD`、`git diff origin/main...HEAD` 审查整段待发变更（已有远端主题分支时也检查该分支与 HEAD 的差异）。确认本地 HEAD 在要发布的主题分支上，且用户已批准公开这些提交，再执行：

   ```bash
   git rev-parse HEAD  # 记录实际审阅的完整 SHA
   python3 scripts/harmonyos-git.py push feat/<主题> --reviewed-sha <完整SHA>
   ```

   入口只推同名分支、检查提交 SHA、拒绝非快进和 `main`/`master`，无强推、删除或自动发布模式。远端确认后可在 GitHub 网页开 PR。若推送结果不明确，先用 `remote-tip feat/<主题>` 查询，不盲重试。`--reviewed-sha` 不是内容安全扫描，也不代替发布授权。

## 自检与维护

- `python3 scripts/test-harmonyos-git.py -v`：在本机临时仓库跑原生提交、Smart HTTP 推送、抓取、快进、主分支/错误 SHA/非快进拒绝；不写 GitHub。
- `python3 scripts/harmonyos-git.py remote-tip main`：在真实 origin 验证登录和 TLS；`fetch main` 进一步验证对象下载。真实远端写入应使用已审核主题分支，不应为了自检写入真实仓库。
- 依赖升级时，将三个纯 Python wheel 的版本当作一组更新；使用新的应用私有安装目录并同步修改入口的 `DEPS`，跑完本地回归、真实远端只读检查再切换。原生 Git 修复后优先恢复原生命令。
- 若日常分支整合需要 DSHM 还未验证的命令（如复杂 rebase 或合并驱动），保持现有工作树和分支，转到支持标准 Git 的环境处理；本工具不重新实现这些命令。

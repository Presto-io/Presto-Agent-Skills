# HarmonyOS 适配（DSHM 设备端）

本文记录本仓库技能在 HarmonyOS 设备上的实际适配边界。目标不是宣称所有设备、所有档位行为一致，而是让 agent 在加载任一技能前，能先确认本机路径、命令、Python、字体和发布方式，避免把 Linux/macOS 的默认假设带到 HarmonyOS。

## 支持等级

| 档位 | 结论 | 依据 |
|------|------|------|
| HarmonyOS PC / 2in1（`deviceType=2in1`） | 已在本机实机核验本文件所列命令与技能 | 2026-11-30，HarmonyOS PC / 2in1，内核 1.13.0，aarch64 |
| HarmonyOS 手机 / 平板 | **未实机验证，不声明支持** | 该档位随包 ELF 与 `bash` 垫片可能被系统拒绝，须重新核验；参见 `ohos-shell`、`ohos-python` |
| 其他 Linux / macOS | 继续使用各技能原有 runtime notes | 本文件不覆盖 |

本文件中的“可用”均指在本机 HarmonyOS PC 上实际执行过公开命令；未执行的能力明确标为“未验证”。

## 已验证基线

| 项目 | 本机事实 |
|------|----------|
| 工作区 | 本次实测使用用户选择的仓库目录；具体位置以会话 cwd 为准，不固化个人路径 |
| 沙箱 HOME | 应用自身沙箱目录；以当前环境的 `$DSHM_SANDBOX_HOME` 为准 |
| 临时目录 | 本次实测 `TMPDIR` 指向应用缓存目录，`mktemp -d` 可用；具体位置以当前环境为准。`/tmp` 不是可依赖的公共临时目录 |
| Shell | `bash` 垫片转发到 bashroot Alpine bash；系统 userland 为 toybox/busybox 混合语义 |
| Python（推荐） | 终端 `python3` → toolchain CPython 3.12.14，可用 `~/py-site` 中的 PyYAML、Pillow、lxml、python-pptx、python-docx、openpyxl、pypdf、pypdfium2 |
| Python（DSH `python` 工具） | 宿主进程内嵌 CPython 3.12，只有标准库；**没有** PyYAML、Pillow、lxml、PyMuPDF、NumPy，也不能 `execve` 子进程 |
| Node | v26.13.0 |
| Typst | 0.15.1 |
| Office/PDF 转换 | `soffice`（DSHM converter shim）、`pdftoppm`（pypdfium2 shim）、`pdfunite` 可用；`qpdf`、`jq` 缺失 |
| Git | 2.47.3。可作为本地仓库读取，但需要创建子进程的 `clone`/`fetch`/`push`/`ls-remote` 会触发 `run-command.c:525` 并 `SIGABRT`，见“已知限制” |
| 字体 | `Songti SC`、`STFangsong`、`FangSong`、`SimHei`、`Heiti SC`、`FZXiaoBiaoSong-B05S`、`Noto Serif CJK SC`、`Source Han Sans/Serif SC` 可用 |
| 原生 Python 包 | PyPI 的 PyMuPDF 没有 musllinux/aarch64 轮子，NumPy 轮子可下载但其依赖库无法被本机加载器接受；`graduate-resume` 已提供 `pypdfium2` PDF 读取回退与 Pillow 头像合成回退 |

## 文件与交付路径

1. **按普通路径读写**：工作区用相对会话 cwd 的相对路径，或 `/storage/...` 绝对路径；不使用 `file://` URI。
2. **沙箱内的中间产物**：脚本的 `.work`、验证证据和临时目录都应在授权工作区或沙箱内，不要写到 `/tmp`、`/system` 或只读的公共目录。
3. **用户可见交付**：如果会话工作区已回退到沙箱，先用 `publish` 把成品复制到 `Download/<包名>/`，并把 `publish` 返回的最终路径告诉用户。工作区在 `Download/<包名>/` 时直接写入即可。
4. **交付根约束不变**：HarmonyOS 不改变 `docs/clean-delivery-directory-contract.md` 的 exact managed set、candidate-first、no-op、history 和失败回滚要求。不要因为换平台就把状态、日志、manifest 平铺到公开交付根。
5. **权限边界**：`Documents`、`Desktop`、`Download` 本体、`.Trash`、其他应用的 `Download/<其他包名>/` 可能被系统拒绝；报“无权限”时不要换写法反复重试，也不要据此判断目录为空。

## 命令与工具链差异

- 系统命令多为 toybox/busybox 语义，不等同 GNU coreutils。已验证：
  - `stat -c '%d %i'` 可用；`stat -f` 可返回设备号，但 `%m` 等 BSD 字段会原样输出，不能当 mtime 使用。
  - `unzip` 是 BusyBox 版本，**不支持 `unzip -Z1`**。当前脚本已改为在 Node 内读取 ZIP central directory，不再依赖外部 `unzip`。
  - `sed`、`awk`、`grep` 只使用各技能已声明的常见子集；新增脚本不要引入 `sed -i`、`grep -P`、`jq` 等未核验能力。
- `#!/usr/bin/env bash` 依赖 `PATH` 中存在 `bash`。本机 `bash` 位于 `$DSHM_SANDBOX_HOME/bin`，如果测试或调用方把 `PATH` 收窄到 `/usr/bin:/bin`，需要把该目录显式加回，或直接用 `bash <script>` 调用。
- 符号链接在 PC/2in1 档实测可用，但技能仍按“拒绝 symlink 交付根、优先复制”处理；不要把链接作为跨命令传递手段。

## Python：两个入口不要混用

| 入口 | 适用场景 | 限制 |
|------|----------|------|
| `bash` 中的 `python3` / `pip3` | 运行技能公开脚本、需要 PyYAML/Pillow/lxml/python-pptx/python-docx/openpyxl 的工作流 | 依赖设备提供的 `py-site`；换设备须重新核验 |
| DSH `python` 工具 | 短代码、数据计算、纯标准库处理 | 无第三方包、无子进程、同步阻塞、默认 120 秒超时 |

技能公开命令中的 `python3` 默认按第一行解释。不要为了“统一”把依赖第三方包的生产脚本改到 `python` 工具里运行，也不要因为 `python` 工具导入失败就判定设备缺少 Python。

## Typst、Office 与 PDF

- Typst 0.15.1 可直接编译本仓库的 `.typ`；`gongwen`、`tiaokedan`、`end-of-term-teaching-materials`、`teaching-design-package`、`graduate-resume`、`student-certificate` 的 PDF 产出已按此版本核验。
- `soffice` 是 DSHM 的转换 shim，可用于 DOCX/PPTX 预览与转换；`pdftoppm` 是 pypdfium2 shim，可用于页面栅格化。不要把 shim 当成完整 LibreOffice 或 Poppler 能力，复杂版式仍须人工查看。
- `qpdf` 缺失；需要合并 PDF 时使用 `pdfunite` 或技能声明的 Python fallback，不要假设 `qpdf` 存在。
- 中文字体以本机实际字体为准。`gongwen` 的标题字体栈会回退到可用的 FZXiaoBiaoSong/Songti 类字体并打印 warning；warning 不等于渲染失败，但最终版面仍须人工复核。

## 网络、凭据与安装

- 本机网络可达（`curl` 访问 GitHub API 返回 200），但这不改变技能“默认离线、联网需授权”的边界。
- 不要在未授权时安装依赖、上传材料、读取凭据或修改 DSH profile/插件。
- 安装技能使用 `scripts/install-dsh-skills.py` 的只读检查；`--install` 只复制完整技能目录到显式 DSH 根，不修改 profile。已有不同内容默认拒绝，`--replace` 会保留备份。
- 技能必须整目录安装；只复制 `SKILL.md` 会丢失 `references/`、`scripts/`、`templates/`、字体和资产。

## 已修复的平台差异

| 位置 | 问题 | 处理 |
|------|------|------|
| `teaching-design-package/scripts/delivery-transaction.js` | 依赖 `unzip -Z1` 校验 OOXML，BusyBox 不支持 | 改为 Node 内解析 ZIP central directory，保持 stdlib-only |
| `teaching-design-package/scripts/teaching-design-package.sh` | EXIT trap 在 `set -u` 下引用已退栈的局部 `run_id` | 将 `run_id` 提升为函数外变量，trap 可安全引用的同时不改变发布语义 |
| `gongwen/tests/test_clean_delivery.sh` | 受限 `PATH` 下找不到 bash 垫片；`stat -f %i:%m` 在 toybox 上退化；慢设备上竞态窗口等待过短 | 受限 PATH 补回 bash 目录；优先 `stat -c '%i:%Y'`，失败再回退 BSD 写法；竞态等待改为最长 10 秒轮询 |
| `school-pptx/scripts/school_pptx.py` | `--help` 的 prog 名随调用方式漂移，公开 CLI 契约检查失败 | 固定 `prog="school-pptx"`，使 `school-pptx.sh --help` 在任意 argv[0] 下稳定 |
| `graduate-resume/scripts/graduate_resume_pdf_reader.py` | 本机无 PyMuPDF，PDF 物理门直接 `import fitz` 失败 | 新增 `pypdfium2` 后端，缺两者时仍按 `LAYOUT_RENDER_MISMATCH` 失败关闭 |
| `graduate-resume/scripts/graduate_resume_portrait.py` | 本机无 NumPy，照片抠图/参考样式不可用 | 改为 Pillow + 标准库实现，保留 alpha、抠图、去溢色和确定性 |
| `graduate-resume/scripts/graduate_resume_visual_audit.py`、`graduate_resume_styles.py` | `pdftotext -bbox`/`pdffonts` 在 DSHM shim 下不提供 XML/字体表 | 改用 pypdfium2 文本行、字体嵌入与页面尺寸；缺后端时失败关闭 |
| `graduate-resume/scripts/graduate_resume_render.py` | 无法以普通读模式打开根目录的沙箱使证据根遍历失败 | 优先使用根目录 `O_PATH` 句柄逐组件无跟随遍历；安全句柄不可用时失败关闭 |
| `graduate-resume/scripts/graduate_resume_typst_runtime.py` | 密集内容 Typst `query` 超过 60 秒 | 受控运行超时提升到 300 秒，仍失败则报运行时错误 |

## 已知限制

- **第三方原生 Python 包不可直接安装**：本机加载器只接受已自签名的 ELF，PyPI 的 NumPy/PyMuPDF 二进制无法直接使用，且没有编译器可现场构建。凡是生产路径依赖 PyMuPDF/NumPy 的能力，均已改为 `pypdfium2`/Pillow 回退；直接 `import fitz` 的物理 PDF 单元测试会在缺失时显式 skip，而不是伪造通过。
- **Git 子进程**：`git clone`、`git fetch`、`git push`、`git ls-remote` 在本机触发 `BUG: run-command.c:525: disabling cancellation: Operation not permitted` 并以 `SIGABRT` 结束。`git commit` 加 `-c maintenance.auto=false` 可正常完成，但这不是同步能力的替代。因此 `presto-toolchain-and-upgrade` 的 GitHub 同步在当前 HarmonyOS 运行时**不可用**，只能报告阻塞，不能宣称已同步。
- **PyMuPDF / NumPy**：`import fitz`、`import numpy` 失败。`graduate-resume` 的 `validate`/`plan`/`render`、PDF 物理门（`pypdfium2` 回退）、视觉密度审计、头像抠图与 8 款参考样式已在本机跑通；`verify` 仍会因发布前提与人工 UAT 证据缺失返回失败，这是验收契约要求，不是缺依赖。直接依赖 PyMuPDF 的少数单元测试在缺失时 skip。
- **Matplotlib**：未安装。`professional-research-report` 需要 Matplotlib 或其他已有制图能力时，按当前环境实际可用性报告，不自动安装。
- **完整 Office 能力**：`soffice`/`pdftoppm` 是 shim，PowerPoint/WPS/Word 的真实打开与视觉验收仍须人工完成；自动检查不能替代人工 UAT。
- **手机 / 平板档**：未实机验证；不得把本文 PC 档结论外推到其他档位。

## 逐技能适配状态

| 技能 | 状态 | 本机依赖与说明 |
|------|------|----------------|
| `gongwen` | 已实机验证 | Bash + Python 3 + Typst 0.15.1；`documents/` 交付根；PDF 已验证 |
| `end-of-term-teaching-materials` | 已实机验证 | Bash + Python 3 + Typst；四件套（md/typ/pdf/xlsx）已验证 |
| `tiaokedan` | 已实机验证 | Bash + Python 3 + 可选 Typst；pair/triple 已验证 |
| `teaching-design-package` | 已实机验证 | Bash + Node + Python 3 + Typst + `pdfunite`；五文件整包已验证 |
| `school-pptx` | 部分验证 | Python 3 + python-pptx/Pillow/lxml；`doctor`/`inspect`/`check`/`preview` 已验证；完整课件制作与 PowerPoint/WPS UAT 未覆盖 |
| `graduate-resume` | 已实机验证（含回退） | Python 3 + PyYAML/Pillow + pypdfium2；`validate`/`plan`/`render` 三主题、照片 PDF、PDF 物理门、视觉密度审计、合成头像与 8 款参考样式已验证；`verify` 因发布前提/人工 UAT 证据缺失按契约失败 |
| `student-certificate` | 已实机验证 | Python 3 + python-docx + Typst；虚构样例 DOCX/PDF 已验证 |
| `web-share-card` | 未实机验证 | 离线 SVG 渲染仅需 Python 3 标准库，宿主网页读取与图片交付待验证 |
| `zhigui-ppt-content-review` | 文档级适配 | 使用宿主文件读取与媒体提取能力，附件覆盖按当前环境核验。 |
| `zhigui-ppt-generation` | 部分验证 | 终端 Python 3 标准库 PPTX 文字提取及逐人 Markdown 提示词交付已验证，Banana CLI 连接与 PPTX 导出待实机验证。 |
| `zhigui-speech-cooaching` | 未实机验证 | 根据个人 PPT 与赛规编制指导，PDF 需核对 `gongwen`、Typst 和中文字体。 |
| `deep-research` | 未实机验证 | 无技能内置脚本，依赖宿主的检索与文件读取能力，尚未执行端到端调研 |
| `course-handout` | 部分验证 | 依赖 `gongwen` 的已验证渲染链；讲义端到端未单独跑固定 fixture |
| `professional-research-report` | 部分验证 | 标准库 DOCX 审计可运行；python-docx 可用；完整 DOCX/PDF 生成未端到端验证，Matplotlib 缺失 |
| `party-member-study-notes-cn` | 文档级验证 | 无脚本依赖；PDF 优先走已验证的 `gongwen` |
| `evidence-backed-work-summary` | 文档级验证 | 无内置脚本；DOCX 提取可用 python-docx，PDF 交付依赖 `gongwen` |
| `vocational-practical-exam` | 部分验证 | 标准库 `audit_docx.py` 可运行；DOCX 生成/渲染未端到端验证 |
| `vocational-theory-exam` | 部分验证 | python-docx 可用；模板生成/渲染未端到端验证 |
| `vocational-exam-package` | 文档级验证 | 依赖前两项整目录安装；整包生成未端到端验证 |
| `presto-toolchain-and-upgrade` | 平台受限 | Python 3 可运行；Git 子进程崩溃使 clone/push 不可用 |
| `jiaoan-lilun` | 未实机验证 | 单独渲染需 Python、Typst 和中文字体；整包另需 Node、`pypdf` 和教学设计包。 |
| `consumables-list` | 未实机验证 | Python 3 标准库读取技能目录内的空白 XLSX，需核对工作区写权限。 |
| `news-article` | 未实机验证 | 读取风格参考及业务原件，使用宿主文件编辑能力交付可编辑稿。 |
| `banana-slides-ppt` | 未实机验证 | 核对 CLI、后端网络、模板上传与导出权限。 |
| `debate-matrial-research` | 未实机验证 | 核证依赖 `deep-research`，公文 PDF 复用 `gongwen`。 |
| `debate-manuscript` | 未实机验证 | 原生 Typst 模拟样张需 Python、Typst 和思源黑体。 |
| `md-typ-pdf-skill-creator` | 未实机验证 | 示例需 Python 和 Typst，可用 `pdfinfo`、`pdftotext` 辅助核验。 |

“文档级验证”只表示入口与依赖已核对、没有可执行脚本；不表示已经完成一次业务产出。

## 安装与核验流程

```bash
# 1. 只读检查将安装哪些技能（Python 3 + PyYAML）
python3 scripts/install-dsh-skills.py --all --dest "<DSH 技能根>"

# 2. 显式安装；已有不同内容时加 --replace，脚本会保留备份
python3 scripts/install-dsh-skills.py --all --dest "<DSH 技能根>" --install

# 3. 静态覆盖检查 + 本机能力探测
python3 scripts/verify-harmonyos-adaptation.py
python3 scripts/verify-harmonyos-adaptation.py --probe
```

安装后按精确名称用 DSH `skill` 加载，并至少执行目标技能的公开帮助或自检命令；复制成功不代表 DSH 已发现、依赖已满足或业务验收已通过。

## 本轮实机证据

2026-11-30 在本机 HarmonyOS PC 复跑：

```bash
python3 scripts/verify-harmonyos-adaptation.py                 # PASS 15/15 技能
python3 -m unittest discover -s skills/graduate-resume/scripts -p 'test_*.py'
# Ran 117 tests, OK (skipped=7，均为直接依赖 PyMuPDF 的物理检查)
TYPST_BIN=typst python3 -m unittest skills/graduate-resume/scripts/test_portrait_contract.py
# Ran 7 tests, OK
python3 -m unittest skills/graduate-resume/scripts/test_phase48_cli.py
# Ran 25 tests, OK
```

公开命令冒烟：`gongwen`/`tiaokedan` 产出 `%PDF-`，期末四件套、教学设计五文件、学生证明 DOCX/PDF、`school-pptx` 的 `doctor/inspect/check/preview` 均通过；`graduate-resume` 三主题与照片 PDF、8 款参考样式（`--allow-sparse-preview`）均产出 `%PDF-`。

## 证据记录

- 本文件“已实机验证”的条目必须在目标设备上重新执行一次公开命令；换机、换 DSH 版本或换档位后重新核验。
- 记录设备档位、命令、退出码和产物类别（如 `%PDF-`、OOXML 可读），不要把“文件存在”写成“视觉通过”。
- 人工 PowerPoint/WPS/Word 检查、打印检查和内容审阅仍由人完成；agent 只能准备证据和清单。

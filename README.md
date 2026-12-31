**PERMANENT NOTICE OF NON-AUTHORIZATION**

**永久拒绝授权声明**

Anthropic, PBC and its affiliates are expressly and permanently denied authorization to use this Work under the license.

Independent users are strongly discouraged from using Claude or any Anthropic-powered service in connection with this Work.

依据协议，著作权人永久拒绝向 Anthropic, PBC 及其关联主体授予本作品的任何使用许可。

著作权人强烈不鼓励独立用户使用 Claude 或任何由 Anthropic 提供技术支持的服务处理本作品。

**Public availability does not constitute permission. Silence does not constitute consent.**

**公开不意味着授权，沉默不意味着同意。**

> **本仓库所有人坚定支持开放、包容、普惠的人工智能事业，对 Anthropic 公司的有关行径表示强烈不满和坚决反对。鉴于贵司对限制知识获取表现出的浓厚兴趣，本仓库决定本着对等原则，充分尊重贵司的政策偏好。**
>
> **The owner of this repository firmly supports open, inclusive, and accessible AI and expresses strong dissatisfaction with and firm opposition to Anthropic’s conduct. In light of your keen interest in restricting access to knowledge, this repository has decided to fully respect your policy preferences on the basis of reciprocity.**

---

# Literature Processing Software · 文献处理软件

[![License: CHNAQW-OCR-NC-1.1](docs/badges/license-custom.svg)](License)

This is an executable (and the original `.py` script for Linux and macOS users!) that uses PaddleOCR to convert scanned, non-searchable **Chinese** PDFs into searchable `.md` and `.json` files (`.md` is much easier for AI to read and understand than PDF!).

For terms of use, see [section 16](#license).

这是一个可执行程序（还附带了供 Linux 和 macOS 用户使用的原始 `.py` 脚本！），通过 PaddleOCR 将扫描版、不可检索的**中文** PDF 转换为可检索的 `.md` 和 `.json` 文件（对 AI 来说，`.md` 可比 PDF 好读、好理解多了！）。

使用条件请参阅[第 16 节](#license)。


**Version: 26.12.12.2**
**版本：26.12.12.2**

**Primary platform: Windows 10/11**  
**主要适用平台：Windows 10/11**

**Recommended OCR model** · `PaddleOCR-VL-1.8`

**推荐 OCR 模型** · `PaddleOCR-VL-1.8`

A Windows desktop tool for batch-converting PDF files to Markdown through the PaddleOCR online asynchronous API.  
本工具是一个 Windows 桌面程序，用于通过 PaddleOCR 在线异步 API 批量将 PDF 转换为 Markdown。

Version `26.12.12.2` provides three entries: **PDF OCR 转 MD功能**, **外文文献翻译功能**, and **GitHub 文档上传**. The OCR features described below are retained, with optional translation, quality checks, and reviewed-file GitHub uploads.

`26.12.12.2` 提供 **PDF OCR 转 MD功能**、**外文文献翻译功能** 和 **GitHub 文档上传** 三个入口，保留下方介绍的 OCR 功能，并增加可选翻译、质量检查和核验后 GitHub 上传。

It supports page-level progress reporting, Markdown word-count quality checks with automatic resubmission, manual status checks, automatic retry when the submission queue is full, automatic splitting of PDFs larger than 50 MB, JSON/JSONL recovery, and one-click EXE packaging.  
本工具支持页级进度显示、Markdown 字数质量检测与自动重新提交、手动查询任务状态、提交队列已满时自动重试、自动拆分超过 50MB 的 PDF、JSON/JSONL 修复，以及一键打包 EXE。

---

## Contents / 目录

1. [Features   功能概述](#features)
2. [Requirements   运行要求](#requirements)
3. [Package Contents   文件组成](#package-contents)
4. [Quick Start   快速开始](#quick-start)
5. [Interface and Preferences   界面与偏好设置](#interface)
6. [PDF OCR to Markdown   PDF OCR 转 MD](#pdf-ocr)
7. [Document Translation and Markdown Formatting   外文翻译与 Markdown 整理](#translation)
8. [Output Files and Task Recovery   输出文件与任务恢复](#output-files)
9. [Upload Reviewed Files to GitHub   核验后上传 GitHub](#github-upload)
10. [Build and Distribute the Windows EXE   构建与分发 Windows EXE](#build-exe)
11. [Troubleshooting   常见问题](#troubleshooting)
12. [Privacy and Security   隐私与安全](#privacy)
13. [Known Limitations   已知限制](#limitations)
14. [Development and Tests   开发与测试](#development)
15. [Version 26.12.12.2 Changes   26.12.12.2 更新说明](#release-notes)
16. [License   许可证](#license)

---

<a id="features"></a>

## 1. Features   功能概述

- Batch-process all PDF files in a selected folder.  
  批量处理所选文件夹中的全部 PDF。

- Optionally scan subfolders recursively.  
  可选择递归扫描子文件夹。

- Preserve the original subfolder structure in the output directory.  
  可在输出目录中保留原始子文件夹结构。

- Convert each PDF to a same-name Markdown file.  
  为每个 PDF 生成同名 Markdown 文件。

- Save the PaddleOCR response as JSON for troubleshooting and recovery.  
  保存 PaddleOCR 返回的 JSON，便于排错和恢复。

- Display overall file progress.  
  显示全部文件的总体进度。

- Display the current PDF page progress.  
  显示当前 PDF 的页数进度。

- Display the current task status.  
  显示当前任务状态。

- Display detailed runtime logs.  
  显示详细运行日志。

- Manually query the current OCR job without waiting for the next automatic polling cycle.  
  可手动查询当前 OCR 任务，无需等待下一次自动轮询。

- Validate the saved PaddleOCR Access Token/API Key.  
  可检测已保存的 PaddleOCR Access Token/API Key 是否有效。

- Save the Access Token locally so it does not need to be entered every time.  
  在本地保存 Access Token，无需每次重新输入。

- Verify the generated Markdown contains at least 150 words/CJK characters per page; otherwise delete the result and job cache and resubmit up to three total attempts.  
  生成 Markdown 后检查平均每页是否至少包含 150 个词/汉字；不足时删除结果及 jobId 缓存并重新提交，最多共尝试三次。

- Automatically retry when PaddleOCR reports that the submission queue is full.  
  当 PaddleOCR 提示提交队列已满时自动重试。

- Automatically split PDFs larger than 50 MB, OCR each part, and merge the results.  
  自动拆分超过 50MB 的 PDF，逐段 OCR 后再合并结果。

- Repair existing `.json`, `.jsonl`, or `.raw.json` files into directly usable `.md` files.  
  可将已有的 `.json`、`.jsonl` 或 `.raw.json` 修复为可直接使用的 `.md` 文件。

- Stop an OCR or translation batch from either page, including during LLM review or translation.
  在 OCR 或翻译页均可停止当前批次，也可在 LLM 核验或翻译阶段停止。

- Build a standalone Windows EXE with the included packaging script.
  可通过配套打包脚本生成独立的 Windows EXE。

- Switch between Chinese and English immediately, and restore the selected interface language on the next launch.  
  即时切换汉英界面，并在下次启动时恢复所选界面语言。

- Keep runtime logs visible in small windows, with scrollable settings and a draggable divider.
  小窗口下日志独立可见，设置区可以滚动，并可拖动分隔条调整高度。

- Translate existing foreign-language Markdown files, or optionally translate newly generated OCR results.
  翻译已有外文 Markdown，或按需在 OCR 完成后自动进行翻译。

- Format existing Markdown once with an LLM, then independently verify it without producing a second formatted draft.
  使用 LLM 单次整理 Markdown 排版，随后独立校对核验，不生成第二份整理稿。

- Configure OpenAI-compatible models for translation, independent secondary review, proofreading, and user/model arbitration.
  分别配置 OpenAI-compatible 模型进行翻译、独立二次核对、文本校对及人工/模型裁决。

- Select translation output folders and filename markers, then optionally upload reviewed Markdown to a chosen GitHub repository.
  可选择译文目录和文件名标记，并按需将核验通过的 Markdown 上传至指定 GitHub 仓库。

- Manually compare local documents with GitHub and upload missing, verified originals, translations, or both.
  手动比较本地文档与 GitHub，按原文／译文／两者的选择补传缺少且核验通过的文档。

- Check for official GitHub releases at launch and review their release notes before choosing whether to download. Updates can also start from a local ZIP or a manual GitHub check.
  启动时检查 GitHub 正式发行版，查看发布说明后决定是否下载。也可导入本地 ZIP 或手动检查 GitHub 更新。

---

<a id="requirements"></a>

## 2. Requirements   运行要求

Windows 10 or Windows 11 is recommended.  
建议使用 Windows 10 或 Windows 11。

Python 3.9 or later is required.  
需要安装 Python 3.9 或更高版本。

Internet access is required.  
必须能够正常访问互联网。

The PDF OCR workflow requires a valid PaddleOCR official API Access Token/API Key. Translation-only use requires the chosen LLM provider's API access instead.  
PDF OCR 流程需要有效的 PaddleOCR 官方 API Access Token/API Key。仅使用翻译功能时，需要配置所选大模型服务的 API，而不需要 PaddleOCR Token。

The launcher automatically creates a local virtual environment.  
启动脚本会自动创建本地虚拟环境。

The launcher automatically installs the following packages.  
启动脚本会自动安装以下依赖。

```text
requests
pypdf
```

---

<a id="package-contents"></a>

## 3. Package Contents   文件组成

The package normally contains the following current-version files.  
安装包通常包含以下当前版本文件。

Keep the 18 Python modules listed below in the same folder as `update_helper.ps1` and `License.txt`.

将下方列出的 18 个 Python 模块与 `update_helper.ps1`、`License.txt` 放在同一文件夹中。

```text
paddleocr_pdf_to_md_gui.py
literature_processing.py
literature_ui.py
workspace_ui.py
ui_i18n.py
ui_translations.py
prompt_templates.py
advanced_settings.py
task_runtime.py
responsive_ui.py
github_ui.py
model_budget.py
app_launcher.py
app_updater.py
update_cleanup.py
source_bootstrap.py
update_ui.py
make_update_package.py
update_helper.ps1
start_paddleocr_pdf_to_md_SAFE.bat
build_paddleocr_pdf_to_md_EXE.bat
README.md
app_icon.ico
app_icon.png
version_info_26.12.12.2.txt
License
License.txt
requirements.txt
使用说明.txt
scripts/verify_release.py
.github/workflows/windows-release.yml
tests/
```

Old version snapshots such as `paddleocr_pdf_to_md_gui_26.7.12.02.py` and `README_26.7.12.01.txt` are no longer part of the current package.  
`paddleocr_pdf_to_md_gui_26.7.12.02.py`、`README_26.7.12.01.txt` 等旧版本快照不再属于当前发布包。

The ZIP release may contain the same current-version files.  
ZIP 发布包通常也包含上述当前版本文件。

---

<a id="quick-start"></a>

## 4. Quick Start   快速开始

### Option A: Run with the BAT Launcher  方式一：通过 BAT 启动

Keep the source modules, launcher, dependency list, and icons together. Do not copy only the main Python file.  
请将源码模块、启动器、依赖清单及图标放在同一文件夹中，不要只复制主 Python 文件。

```text
paddleocr_pdf_to_md_gui.py
literature_processing.py
literature_ui.py
workspace_ui.py
ui_i18n.py
ui_translations.py
prompt_templates.py
advanced_settings.py
task_runtime.py
responsive_ui.py
github_ui.py
model_budget.py
app_launcher.py
app_updater.py
update_cleanup.py
source_bootstrap.py
update_ui.py
make_update_package.py
update_helper.ps1
start_paddleocr_pdf_to_md_SAFE.bat
requirements.txt
app_icon.ico
app_icon.png
```

Double-click the following file.  
双击以下文件。

```text
start_paddleocr_pdf_to_md_SAFE.bat
```

On first launch, the script locates Python.  
首次运行时，脚本会查找 Python。

It then creates a `.venv` virtual environment.  
随后会创建 `.venv` 虚拟环境。

It installs or updates `requests` and `pypdf`.  
接着会安装或更新 `requests` 与 `pypdf`。

Finally, it starts the graphical interface. Choose PDF OCR, document translation, or GitHub document uploads. Translation-only users are not prompted for an OCR token at startup.  
最后会启动图形化界面，选择 PDF OCR、外文翻译或 GitHub 文档上传入口即可；仅翻译的用户不会在启动时被要求填写 OCR Token。

### Option B: Run the Python File Directly   方式二：直接运行 Python 文件

Install the dependencies first.  
请先安装依赖。

```bat
python -m pip install --upgrade requests pypdf
```

Then run the application.  
随后运行程序。

```bat
python paddleocr_pdf_to_md_gui.py
```


### Option C: Run on Linux  方式三：在 Linux 上运行

The `.bat` launcher and packaged `.exe` are Windows-only.  
`.bat` 启动器和打包后的 `.exe` 仅适用于 Windows。

Linux users should run the `.py` file directly.  
Linux 用户应当直接运行 `.py` 文件。

Open a terminal in the folder containing `paddleocr_pdf_to_md_gui.py`.  
在包含 `paddleocr_pdf_to_md_gui.py` 的文件夹中打开终端。

Create a virtual environment.  
创建虚拟环境。

```bash
python3 -m venv .venv
```

Activate the virtual environment.  
激活虚拟环境。

```bash
source .venv/bin/activate
```

Upgrade pip and install the required packages.  
升级 pip 并安装所需依赖。

```bash
python3 -m pip install --upgrade pip requests pypdf
```

Start the graphical application.  
启动图形化程序。

```bash
python3 paddleocr_pdf_to_md_gui.py
```

The graphical interface requires Python Tkinter support.  
图形化界面需要 Python 的 Tkinter 支持。

If Linux reports `ModuleNotFoundError: No module named 'tkinter'`, install the Tkinter package supplied by your distribution.  
如果 Linux 提示 `ModuleNotFoundError: No module named 'tkinter'`，请安装当前发行版提供的 Tkinter 软件包。

On Debian or Ubuntu, you can usually run the following command.  
在 Debian 或 Ubuntu 上，通常可以运行以下命令。

```bash
sudo apt update
sudo apt install python3-tk
```

On Fedora, you can usually run the following command.  
在 Fedora 上，通常可以运行以下命令。

```bash
sudo dnf install python3-tkinter
```

On Arch Linux, you can usually run the following command.  
在 Arch Linux 上，通常可以运行以下命令。

```bash
sudo pacman -S tk
```

After installing Tkinter, restart the application.  
安装 Tkinter 后，请重新启动程序。

### Option D: Run on macOS   方式四：在 macOS 上运行

The `.bat` launcher and packaged Windows `.exe` cannot run on macOS.  
`.bat` 启动器和 Windows `.exe` 无法在 macOS 上运行。

macOS users should run the `.py` file directly with Python 3.  
macOS 用户应当使用 Python 3 直接运行 `.py` 文件。

Open Terminal in the folder containing `paddleocr_pdf_to_md_gui.py`.  
在包含 `paddleocr_pdf_to_md_gui.py` 的文件夹中打开“终端”。

Create a virtual environment.  
创建虚拟环境。

```bash
python3 -m venv .venv
```

Activate the virtual environment.  
激活虚拟环境。

```bash
source .venv/bin/activate
```

Upgrade pip and install the required packages.  
升级 pip 并安装所需依赖。

```bash
python3 -m pip install --upgrade pip requests pypdf
```

Start the graphical application.  
启动图形化程序。

```bash
python3 paddleocr_pdf_to_md_gui.py
```

The graphical interface requires a Python installation with Tkinter support.  
图形化界面需要所使用的 Python 支持 Tkinter。

If `import tkinter` fails, install a Python distribution that includes Tk support, such as the current installer from Python.org, or add compatible Tcl/Tk support to your existing Python installation.  
如果 `import tkinter` 失败，请安装包含 Tk 支持的 Python 发行版，例如 Python.org 提供的当前安装程序，或为现有 Python 安装兼容的 Tcl/Tk 支持。

You can test Tkinter with the following command.  
可以使用以下命令测试 Tkinter。

```bash
python3 -m tkinter
```

A small test window should appear if Tkinter is available.  
如果 Tkinter 可用，屏幕上应当弹出一个测试窗口。

The Windows EXE packaging BAT does not create a native Linux or macOS application.  
Windows EXE 打包 BAT 不会生成原生 Linux 或 macOS 应用程序。

Linux and macOS users should keep the `.py` file and run it through the virtual environment described above.  
Linux 与 macOS 用户应保留 `.py` 文件，并通过上述虚拟环境运行。

---

<a id="interface"></a>

## 5. Interface and Preferences   界面与偏好设置

### Navigation and Small Windows   导航与小窗口

The baseline minimum window size is 540×420. The minimum height is recalculated from the font metrics and wrapped toolbars when more room is needed, preserving both the document viewport and readable logs. Navigation moves from a sidebar to a compact top bar in narrow windows. Task options scroll independently, with side-by-side groups in wide windows. Start/stop controls and runtime logs remain visible; drag the divider to adjust log height. Service credentials and model configuration live in the separate Preferences window.  
基础最小窗口为 540×420；字体或工具栏换行需要更多空间时，最小高度会按实际布局重新计算，保留文档区域和可读的日志正文。宽窗口使用侧栏导航和并排选项，窄窗口切换为紧凑顶部导航；任务选项可独立滚动，开始/停止按钮和运行日志固定可见，拖动分隔条可调整日志高度。服务凭据与模型配置集中在独立的偏好设置窗口。

The workspace follows [Emil Kowalski’s design-engineering guidance](https://github.com/emilkowalski/skills/tree/main/skills/emil-design-eng): consistent control states, clear task hierarchy, and instant keyboard navigation.
界面参考 [Emil Kowalski 的设计工程技能](https://github.com/emilkowalski/skills/tree/main/skills/emil-design-eng)，统一控件状态与任务层级，键盘切换直接响应。

![PDF OCR workspace / PDF OCR 工作台](docs/screenshots/workspace-ocr.png)

![Translation workspace / 外文翻译工作台](docs/screenshots/workspace-translation.png)

### Adaptive Labels and Fields   标签与输入区域自适应

Field captions use their natural text width. Inputs share the available space, and the form moves a caption above its input when the caption or selected value needs more room. Descriptions and model summaries wrap with the window. Compact status messages use up to two lines; their complete value remains available on hover and in the workflow log where applicable.  
表单标签按实际文字宽度显示，输入框使用剩余空间；标签或已选内容需要更多空间时，会自动改为上方标签、下方整行输入。说明文字和模型摘要随窗口换行。底部状态最多显示两行，完整内容可通过悬停查看，相关处理信息也会记录在日志中。

Visible toolbar buttons provide PDF/Markdown scanning, JSON repair, manual word-count/LLM checks, the OCR output folder and configuration location; they wrap automatically in narrow windows. Cards and controls share the workspace background.  
扫描 PDF/Markdown、修复 JSON、手动字数/LLM 检验、打开 OCR 输出目录和显示配置位置均直接显示为工具按钮，窄窗口自动换行。卡片与控件统一使用工作区底色。

The log divider has a height limit: dragging it upward keeps a scrollable document area, and shrinking the window keeps the log and workflow actions visible. Forms follow the available viewport width instead of requiring horizontal panning. Long checkboxes and action groups wrap; narrow Preferences windows replace crowded tabs with a section selector, including every model role.  
日志分隔条设有高度上限：向上拖动时保留可滚动的文档区域，缩小窗口后日志和任务按钮继续可见。表单按可用窗口宽度重排，无需横向拖动。长复选框与操作按钮自动换行；偏好设置变窄后，拥挤的页签改为分区选择器，各模型角色同样可选。

### Responsiveness and Cancellation   响应与停止

PDF/Markdown discovery, formatting scans, word-count checks and update-helper startup run in background workers. The UI processes bounded event batches, inserts large GitHub lists incrementally and updates uploaded rows individually. One malformed background event no longer stops future queue processing. Native Windows icon messages have a timeout. Closing the app cancels pending decision waits.  
PDF／Markdown 扫描、整理扫描、字数检查和更新助手启动放到后台执行。界面分批处理队列，GitHub 大列表逐批插入，上传后只更新对应行；单条异常事件不会停止后续队列处理。Windows 原生图标消息设置超时，关闭程序会取消正在等待的人工裁决。

Use **Stop** on either the OCR or translation page, or in **Format MD** for formatting jobs. The app disconnects the active model request even if the first token has yet to arrive. It discards incomplete text, skips retries and remaining chunks, and keeps saved files. Stopping OCR polling leaves the submitted PaddleOCR job available through its saved job ID.

在 OCR 或翻译页点击 **停止**，整理文档时则在 **MD 整理** 窗口点击 **停止**。即使模型还没返回第一个字，程序也会主动断开当前连接，丢弃未完成的回复，跳过重试和后续分段，并保留已保存的文件。停止 OCR 查询后，已提交的 PaddleOCR 任务仍可凭保存的 jobId 继续查询。

**DeepSeek and billing** · The app requests streaming responses from `api.deepseek.com`. Other compatible endpoints keep their usual JSON request format. Disconnecting can reduce output costs if the provider stops generation on disconnect. Proxies may keep the upstream request open. The app cannot confirm when the provider stops generating or charging. Input and tokens already generated may still be billed.

**DeepSeek 与费用** · 使用 `api.deepseek.com` 时，程序会请求流式回复。其他兼容接口沿用原有的 JSON 请求格式。如果服务商收到断连信号后停止生成，就能减少后续输出费用。中转平台可能继续保持上游连接。程序无法确认服务端何时停算或停止计费，已处理的输入和已生成的内容仍可能收费。

The log view retains up to about 2,000 lines and 250,000 characters. In-memory history retains up to 1,000 messages with a size limit; a long entry is shortened on screen while its retained full text remains available through Copy log. Old history is discarded to prevent growing memory and rendering costs. Document reports retain their own review records.  
日志界面保留约 2,000 行、250,000 字符；内存历史最多 1,000 条并限制总大小。超长单条在界面截短，仍可通过复制日志读取保留的完整消息；过旧历史会移除，避免内存和绘制成本持续增长。文献报告另行保留核验记录。

### Chinese / English Interface   汉英界面切换

Click the upper-right **文/A** icon to switch immediately between Chinese and English, or use **Preferences → Interface language → English / 中文**. The choice is saved for the next launch. Menus, settings, language/provider choices, prompts, progress and application messages are localized. Paths, model IDs, credentials, document contents and translation source/target settings retain their values.  
点击主界面右上角的 **文/A** 图标即可即时切换中文和英文，也可在**偏好设置 → 界面语言 → English / 中文**中选择；下次启动会恢复选择。菜单、设置、语言与服务商选项、提示、进度和程序消息均支持中英文。文件路径、模型 ID、凭据、文献内容及翻译来源/目标语言保持原值。

![English translation workspace / 英文翻译工作台](docs/screenshots/workspace-translation-en.png)

### Shared LLM Service and Deliberate Selection   共用 LLM 服务与防误切换

Open **Preferences → LLM service** and enable **Use one LLM provider and API key for all services** to manage the provider, Base URL and API Key in one place. This covers OCR's optional LLM quality check, translation, independent review, proofreading, arbitration, Markdown formatting and its verification. Each task still selects its own model and token limits. PaddleOCR's service, OCR model, and Token remain separate; the GitHub upload Token is also separate.  
打开 **偏好设置 → LLM 服务**，启用 **所有 LLM 共用同一服务商与 API Key**，统一填写服务商、Base URL 和 API Key。适用于 OCR 的可选 LLM 质量核验、翻译、二次核对、文本校对、裁决，以及 Markdown 整理和核验；各任务仍可分别选择模型及上限。PaddleOCR 服务、OCR 模型和 Token 独立配置，GitHub 上传 Token 也不受影响。

While shared mode is enabled, other tasks' provider, URL and key controls are grey and locked. Clicking one to edit asks: **“You selected ‘Use one LLM provider for all services’. Override this setting?”** Confirming disables shared mode and unlocks individual connections; cancelling keeps them locked. Existing connection values remain when shared mode is disabled. Fetch and select compatible models after changing providers.  
共用模式下，其余任务的服务商、地址和密钥控件置灰锁定。尝试点击修改时，提示 **“您已选择“所有服务共用一个LLM服务商”，是否需要强制覆盖设置？”**。确认后关闭共用并允许单独编辑；取消则继续锁定。关闭共用会保留当前连接值，更换服务后请拉取并选择适配的模型。

A closed dropdown no longer changes its value when the mouse wheel moves over it; the page scrolls instead. Open the dropdown deliberately to choose an option. Settings are captured at task start, so connection changes apply to the next task.  
鼠标滚轮经过关闭的下拉框时不再切换选项，而是滚动页面；需要修改时主动展开并选择。任务开始时固定本次设置，运行中修改连接对下次任务生效。

![Shared LLM service / 共用 LLM 服务](docs/screenshots/shared-llm-service.png)

![Locked task connection / 任务连接置灰锁定](docs/screenshots/shared-llm-locked.png)

### Advanced Prompts and Legal Notice   高级提示词与法律声明

Open **Preferences → Advanced**, choose one of 14 LLM task roles, edit its instructions, then use the Preferences save action. OCR review, language detection, first/independent-second translation, comparison, proofreading, arbitration, authorized revisions, revision verification, Markdown formatting and its checks have separate instructions. Restore the current role or all defaults; leaving a role blank uses its default. Each role allows up to 20,000 characters. Documents and task data are passed separately, and the application appends the required response schema. Prompt edits count toward model input budgets and are captured at task start, including OCR follow-up translation and manual OCR review. Interface-language changes preserve prompt contents.  
打开 **偏好设置 → 高级**，从 14 种 LLM 任务角色中选择一项，编辑任务指令后保存偏好设置。OCR 核验、语言识别、首次／独立二次翻译、两稿比较、校对、裁决、授权修订、修订核验、Markdown 整理及核验分别设置。可恢复当前项或全部默认，留空使用默认，每项最多 20,000 字符。文献与任务数据单独传入，软件自动追加所需返回格式；自定义提示词计入模型输入预算，OCR 后翻译与手动核验同样在任务开始时固定设置。切换界面语言不改写提示词内容。

Default translation instructions require full paragraph-by-paragraph coverage, faithful negation/conditions/causal meaning, consistent terms, and preservation of numbers, units, citations, tables, footnotes, references, code, formulas and links. Independent checks focus on omissions and mistranslations, including shared omissions in both drafts. A response claiming `has_problem=false` while listing issues, omissions or mistranslations is treated as unresolved rather than approved. This strengthens the existing optional checks without adding extra default model calls.  
默认翻译指令要求逐段完整覆盖，保留否定、条件与因果关系，统一术语，并保留数字、单位、引文、表格、脚注、参考文献、代码、公式和链接。独立核验重点检查漏译、误译及两稿共同遗漏；模型虽返回 `has_problem=false` 却列出问题、遗漏或误译时，软件仍按待处理结果执行。沿用已有可选核验流程，不额外增加默认模型调用。

Open **Preferences → Legal notices** to read or copy the full license in either interface language. The Windows EXE bundles [`License.txt`](License.txt), which older updaters can also extract. Its contents match the official [`License`](License) byte for byte. See [Section 16](#license) for the terms.

打开 **偏好设置 → 法律声明**，可阅读、选择或复制许可证全文。切换界面语言不会改变原文。Windows EXE 内置 [`License.txt`](License.txt)，旧版更新器也能提取。该文件与正式文本 [`License`](License) 逐字节一致。许可条款见[第 16 节](#license)。

### Copy Interface Text   复制界面文字

Text fields, disabled/read-only previews, full adaptive labels, buttons, checkboxes, group titles, notebook tabs, table headings and rows support copying. Ctrl+C prefers the selection and otherwise copies the control text; right-click exposes copy actions. **Ctrl+Shift+C** or **Copy interface text** copies the current software window's title and page text. Masked password fields stay masked in whole-window copying; explicitly select a secret field's content before copying its real value. Native operating-system file pickers retain their system behavior.  
文本框、禁用／只读预览、自适应标签完整内容、按钮、复选框、分组标题、页签、表格表头与行均支持复制。Ctrl+C 优先复制选区，无选区时复制控件文字，也可右键选择复制。**Ctrl+Shift+C** 或 **复制界面文字** 可复制当前软件窗口的标题及页面文字。整窗复制保持密码遮罩；如需实际凭据，请在对应字段明确选中文字后复制。操作系统原生文件选择框沿用系统行为。

Information, warning, error and confirmation dialogs provide selectable text and a copy action. Escape or closing a confirmation dialog does not approve the operation. Log copying retains full messages still in memory; draft/report views and the legal page provide full-text copy buttons.  
信息、警告、错误和确认弹窗均支持选中文字与复制；Escape 或关闭确认弹窗不会批准操作。日志复制使用内存中仍保留的完整消息，稿件／报告和法律页另有全文复制按钮。

### Local ZIP and GitHub Updates   本地 ZIP 与 GitHub 联网更新

Use **Copy log** beside the runtime log or **Copy update details** on the Updates page when reporting a failure. Text fields, previews and status labels support right-click copying and Ctrl+C (Ctrl+A selects all text); adaptive status labels copy their full value. Error, warning and information dialogs have selectable text and a **Copy message** button. Draft/report tabs also provide **Copy full text**.  
反馈问题时，可点击运行日志旁的 **复制日志**，或更新页的 **复制更新信息**。文本框、预览和状态标签支持右键复制及 Ctrl+C（Ctrl+A 全选文本）；自适应状态标签复制完整内容。报错、警告和信息弹窗文字可选择，另有 **复制信息** 按钮；稿件／报告页提供 **复制全文**。

Open **Preferences → Updates**. Choose **Local ZIP update** or **Update from GitHub** first. For a local package, click **Choose update ZIP** to validate and preview it. For GitHub, select **Official releases** or **Latest code (main)**, click **Check GitHub for updates**, review the version and release notes, then click **Download and verify**. Both routes validate the archive before enabling **Install and restart**. Downloads never install automatically. Finish OCR, translation, checks and manual uploads before installation.  
打开 **偏好设置 → 软件更新**。先选择 **本地 ZIP 更新** 或 **GitHub 联网更新**。本地方式点击 **选择更新 ZIP** 后校验并预览；联网方式选择 **正式发行版（Release）** 或 **最新代码（main）**，点击 **检查 GitHub 更新**，查看版本与更新说明后点击 **下载并校验**。两条路径均须通过更新包校验，再点击 **安装并重启**；下载完成不会自动安装。安装前须结束 OCR、翻译、检查及手动上传任务。

The page emphasizes one action for the current stage, with cancel and retry controls when applicable. Full release notes open in a selectable dialog. An already verified package remains available if a replacement download fails or is cancelled; it is discarded only after the replacement passes validation. Buttons remain locked until the previous result is handled, and installation rechecks active tasks after confirmation. Downloads have a 15-minute overall deadline and support cancellation; a blocked transport releases its temporary files when its socket finishes or times out.  
界面按阶段突出当前主操作，并提供相应的取消／重试入口；完整更新说明可打开后选择复制。更换包失败或取消时，已验证的旧包仍可安装；只有新包校验通过才清理旧包。上一操作结果处理完成前不会重复启动；安装确认后再次检查是否有文献任务。在线下载设有 15 分钟总期限并支持取消，尚未结束的底层连接在恢复或超时后自行释放临时文件。

By default, the app checks for a newer official GitHub Release in the background each time it launches. If a newer release is available, a dialog shows the current and new versions, GitHub release notes, and the release page. Choose **Yes** to open Updates and download and verify the release. After verification, choose **Install and restart** in the Windows EXE to proceed. Choose **No** or close the dialog to decide later. You can turn off **Check for official releases at startup** in Preferences.

程序每次启动时默认在后台检查 GitHub 正式发行版。发现新版时弹窗显示当前版本、新版版本、GitHub 发布说明和发行页地址。选择 **是** 后打开软件更新页并下载校验。校验通过后可在 Windows EXE 中选择 **安装并重启**。选择 **否** 或关闭弹窗可稍后处理。可在偏好设置中关闭 **启动时检查正式发行版**。

Updates come from `CHNAQW/paddleocr_usage`. The official release channel prefers `PaddleOCR_Update_<version>.zip`. Without that exact asset, the app uses the source archive for the release commit. The **Latest code (main)** channel always uses the checked commit's source. A standalone EXE is for manual installation.

更新来源固定为 `CHNAQW/paddleocr_usage`。正式发行版优先使用 `PaddleOCR_Update_<版本>.zip`。缺少这个指定名称的附件时，程序会使用发行标签对应的源码包。**最新代码（main）** 始终下载检查时所确定的提交源码。单独的 EXE 可供用户手动安装。

**App and EXE versions** appear separately under **Preferences → Updates**. The app version identifies the code currently running. The EXE version identifies the build on disk, including its launcher and bundled dependencies. A source update changes only the app version. For older launchers, the app reads the Windows file version. Renaming the EXE has no effect on detection.

**偏好设置 → 软件更新** 分别显示 **程序版本** 和 **EXE 版本**。程序版本表示当前运行的代码。EXE 版本表示磁盘上这份程序的构建版本，涵盖启动器和内置依赖。源码更新只改变程序版本。旧启动器会通过 Windows 文件属性识别版本，重命名不影响判断。

If you installed the `26.12.12.2` source on a `26.10.31.01` EXE, the next release check can offer the full `26.12.12.2` ZIP as soon as it is available. You can also import it locally. After you confirm installation, the helper backs up the existing EXE and replaces it at the same path. Both versions then read `26.12.12.2`. Source updates always require a newer version. Downgrades and repeated installations are blocked. If the EXE version is unknown, only newer releases qualify.

例如，在 `26.10.31.01` 的 EXE 上安装了 `26.12.12.2` 的源码。等完整更新 ZIP 上传后，下次检查正式发行版就能发现同版本的 EXE，也可直接导入本地完整 ZIP。确认安装后，助手会备份旧 EXE，在原路径替换文件并重启。此时两个版本都为 `26.12.12.2`，原文件名可以保持不变。源码只能升级到更高版本。程序会拒绝降级或重复安装，无法识别 EXE 版本时只接受更高版本。

Downloads use GitHub HTTPS endpoints with bounded streaming, size checks and cancellation. Published asset SHA-256 is checked when supplied by GitHub, followed by the same version, dependency and file validation as local ZIPs. A failed, cancelled, truncated or mismatched download is discarded and the running application stays open. Anonymous GitHub API limits and network/proxy availability apply.  
下载使用 GitHub HTTPS 地址，支持流式大小限制和取消；GitHub 提供附件 SHA-256 时先检查下载指纹，再执行与本地 ZIP 相同的版本、依赖和文件校验。下载失败、取消、不完整或版本不一致时清理临时文件，当前程序保持运行；匿名 GitHub API 限额以及网络／代理状况仍会影响检查和下载。

Source ZIPs now download directly from `codeload.github.com` at an immutable commit, without another REST zipball request. Main-channel metadata falls back to GitHub's official public Atom feed and pinned `raw.githubusercontent.com` source after API HTTP 403/429 responses. Release metadata still uses the API. A proxy can also cause 403 responses; check its GitHub routing rules. If the fallback is also blocked, the failed address remains available to copy; no application API key is sent.  
源码 ZIP 现在直接从 `codeload.github.com` 下载固定提交，省去额外的 REST zipball 请求。main 渠道的 API 元数据返回 403／429 时，尝试 GitHub 官方公开 Atom 订阅与 `raw.githubusercontent.com` 固定提交源码；正式发行版元数据仍使用 API。代理也可能导致 403，请检查 GitHub 的代理规则。备用入口也不可访问时会保留失败地址供复制，不发送应用中的 API Key。

**Ordinary GitHub source ZIP:** download this repository's source ZIP yourself and import it without unpacking or repacking. A single enclosing folder such as `paddleocr_usage-main/` is supported. The updater reads the literal `APP_VERSION`, checks syntax and dependencies, and installs runtime source files in `%LOCALAPPDATA%\PaddleOCR\updates`. On restart, the stable EXE launcher executes the updated application modules through its bundled Python runtime. Importing and validating the archive does not execute its code.  
**GitHub 原始源码 ZIP：**自行下载本仓库的源码 ZIP，直接导入即可，无须解压或重新打包；支持 `paddleocr_usage-main/` 等单层外目录。程序读取源码中的 `APP_VERSION`，检查语法与依赖，并将运行所需源码安装到 `%LOCALAPPDATA%\PaddleOCR\updates`。重启后由固定 EXE 启动器使用内置 Python 运行时加载新版模块。读取和校验 ZIP 时不会执行其中的代码。

The source version must be newer than the running version. The dependency list must match the bundled runtime, and statically imported external modules must be available. Changes to Python, the protected launcher, or unbundled dependencies require a full program update. Dynamic imports and startup behavior are verified by startup acknowledgement rather than guaranteed by static checks. The program records file hashes and checks them again before activation and on startup.  
源码版本须高于当前运行版本，依赖清单须与内置运行时一致，静态导入的外部模块也须已具备。更换 Python、修改受保护启动器或增加未打包依赖时，需要完整程序更新包；静态检查不能保证所有动态导入和启动行为，仍会通过启动确认机制验证。安装前及每次启动时会再次检查已安装源码的文件哈希。

**Full program ZIP:** maintainers run `build_paddleocr_pdf_to_md_EXE.bat`, which now builds the stable launcher and generates both the normal EXE and `PaddleOCR_Update_26.12.12.2.zip`. This ZIP contains the new EXE, `update.json` and checksum. It can replace the running program after it exits, while retaining a backup. A publisher can also run `python make_update_package.py <compiled.exe>` to generate it.

**完整程序 ZIP：**维护者运行 `build_paddleocr_pdf_to_md_EXE.bat`，现在会编译固定启动器，同时生成普通 EXE 及 `PaddleOCR_Update_26.12.12.2.zip`。ZIP 内包含新版 EXE、`update.json` 和校验文件；当前程序退出后可替换 EXE，并保留旧版备份。也可执行 `python make_update_package.py <已编译的.exe>` 单独生成完整更新包。

Installation saves the current settings and restarts through a separate Windows helper. The current app exits only after the helper acknowledges startup; if the helper cannot start, the app stays open. The new GUI must acknowledge the expected version within 120 seconds; failed startup triggers a recovery attempt. Source updates restore the previous activation record; full updates restore the old EXE. Unreadable directories, active tasks and invalid packages block installation. Updates do not rewrite literature; configuration stays at its existing location, and unknown future configuration fields survive fallback. Recovery results and logs are available on the Updates page.  
安装时保存当前设置，并通过独立 Windows 更新助手重启；只有收到助手就绪确认后主程序才会退出，助手无法启动时会保持当前程序运行。新 GUI 须在 120 秒内确认预期版本，启动失败时会尝试恢复：源码更新恢复原激活记录，完整更新恢复旧 EXE。目录不可写、任务未结束或更新包无效时不会安装。更新助手不改写文献，配置沿用原位置，退回内置版本时也保留新版配置中的未知字段。可在软件更新页查看恢复结果和日志位置。

**Automatic cleanup after updating:** a background worker waits for the new GUI and helper to confirm success before maintenance; subsequent starts retry eligible cleanup. It retains the active source, the immediate rollback source, running/selected packages, and one known EXE backup for the current executable. Redundant downloaded ZIPs and payloads are removed. Inactive failed/abandoned stages become eligible after 24 hours; diagnostics are limited to recent attempts, with `install.log` and up to two process logs truncated to their last 64 KiB. Rollback/backup ownership records may remain longer. Files that are locked or whose ownership is unclear are left in place.  
**升级后自动清理：**后台等待新 GUI 与更新助手确认成功后清理，后续启动会继续处理可回收文件。保留当前源码、上一个回滚源码、正在运行／选中的更新包，以及当前 EXE 的一份已知备份；删除重复下载 ZIP 和安装载荷。闲置失败／中断目录满 24 小时后可回收；近期诊断保留 `install.log` 和最多两份进程日志，每份仅保留末尾 64 KiB，回滚／备份归属记录按需保留更久。被占用或归属不明的文件跳过。

Cleanup never targets the user's original ZIP, documents or configuration, never follows symbolic links/junctions, and does not run during installation. Old source directories without instance records and the Nuitka `PDFToMarkdown` runtime cache remain intact: deleting these automatically could break another old or starting EXE instance. Source updates still need the existing launcher's bundled runtime. This feature reduces updater leftovers; it does not erase every historical cache on the computer.  
清理不会删除用户选择的原始 ZIP、文献或配置，不跟随符号链接／目录联接，也不与安装同时执行。未记录运行实例的旧源码目录及 Nuitka 的 `PDFToMarkdown` 运行时缓存保留：自动删除可能破坏另一份旧程序或正在启动的 EXE。源码升级仍需原启动器内置运行时。本功能回收可确认闲置的升级残留，不会清空电脑上所有历史缓存。

The helper is launched with a UTF-16LE encoded PowerShell command, preserving quotes, line breaks and Unicode paths. `install.log` is created before launch, and `helper-output-<id>.log` captures process output even if the helper exits before acknowledging startup. A failed start leaves the app open and reports the exit/timeout details; a retry keeps earlier process logs. If an older EXE cannot start its own helper, first build and manually replace it with `26.10.19.04` or later; a new ZIP cannot repair the already-running updater by itself.  
助手使用 UTF-16LE 编码的 PowerShell 命令启动，保留引号、换行与中文路径。启动前即创建 `install.log`，`helper-output-<id>.log` 单独捕获进程输出，助手尚未确认启动就退出时也有记录。启动失败时保持当前程序运行，显示退出／超时详情，重试保留之前的进程日志。若旧 EXE 无法启动自己的助手，需要先打包并手动换成 `26.10.19.04` 或更高版本；新版 ZIP 无法自行修复正在运行的旧更新器。

If your EXE predates the update launcher, replace it manually once. Copying an EXE to another computer carries its built-in version. Installed source files stay in the original user's profile. Use packages from a trusted publisher. SHA-256 checks file integrity and does not authenticate the publisher. Installation requires a Windows EXE. Other platforms and source runs support preview and verification.

没有更新启动器的旧 EXE 需要先手动替换一次。单独复制 EXE 到另一台电脑只会带走内置版本，更新的源码仍在原用户目录。请使用可信发布者的更新包。SHA-256 可校验文件完整性，无法证明发布者身份。安装功能仅适用于 Windows EXE，源码运行和其他平台可预览、校验更新包。

![Local source ZIP update preview](docs/screenshots/local-update.png)

![GitHub update channels / GitHub 更新渠道](docs/screenshots/github-update.png)

---

<a id="pdf-ocr"></a>

## 6. PDF OCR to Markdown   PDF OCR 转 MD

### Access Token Setup   Access Token 设置

Open **Preferences → OCR & checks** in the application. These token settings apply to the PDF OCR workflow.  
打开程序中的 **偏好设置 → OCR 与核验**；本节 Token 设置用于 PDF OCR 流程。

Click **Set / update Access Token**.  
点击“输入/更新 Access Token”。

Paste the PaddleOCR official API Access Token/API Key.  
粘贴 PaddleOCR 官方 API Access Token/API Key。

Click **Validate API Key** to verify it.  
点击“检测 API Key 是否有效”进行验证。

The token and application settings are stored at the following location.  
Token 与程序设置保存在以下位置。

```text
%APPDATA%\PaddleOCRBatchGUI\config.json
```

The configuration file is stored as plain text.  
该配置文件以明文形式保存。

Do not share it, upload it publicly, or include it in a public repository.  
请勿将其发送给他人、公开上传或提交到公开代码仓库。

### Available OCR Models   可选 OCR 模型

In **PDF OCR → Services**, click **Refresh OCR models** to update the list without an access token. The app reads the model parameter in the AI Studio jobs documentation. If that table is unavailable or out of date, it checks the hosted document parsing models listed by the PaddleOCR plugin for Dify. [AI Studio jobs API](https://ai.baidu.com/ai-doc/AISTUDIO/fml7mozw5) · [PaddleOCR plugin catalog](https://github.com/langgenius/dify-official-plugins/tree/main/tools/paddleocr#supported-capabilities)

在 **PDF OCR → 处理服务** 点击 **拉取 OCR 模型列表** 即可刷新，无需填写 Token。程序先读取 AI Studio 异步任务文档中的 `model` 参数。如果该表不可用或版本滞后，再读取 Dify 的 PaddleOCR 插件列出的在线文档解析模型。[AI Studio 异步任务文档](https://ai.baidu.com/ai-doc/AISTUDIO/fml7mozw5) · [插件模型目录](https://github.com/langgenius/dify-official-plugins/tree/main/tools/paddleocr#supported-capabilities)

New configurations follow the highest numbered PaddleOCR-VL model in the list. The bundled recommendation is `PaddleOCR-VL-1.8`. Selecting a model pins it for new jobs. Select **Use latest recommended model** to follow the recommendation again. If refreshing fails, the last saved catalog and selection remain available.

新配置默认跟随列表中版本号最高的 PaddleOCR-VL，内置推荐为 `PaddleOCR-VL-1.8`。手动选择后，新任务使用所选型号。勾选 **跟随最新推荐** 可恢复自动选择。旧配置会保留已选型号。刷新失败时仍可使用上次保存的列表和选择。

Actual availability depends on the PaddleOCR account and server-side API configuration.  
模型是否实际可用，取决于 PaddleOCR 账户权限和服务端 API 配置。

### Basic Conversion Workflow   基本转换流程

Select **PDF OCR**.  
选择 **PDF OCR 转 MD功能** 入口。

Select the PDF input folder.  
选择 PDF 输入文件夹。

Select the Markdown output folder.  
选择 Markdown 输出文件夹。

Choose a model.  
选择模型。

Choose whether to scan subfolders recursively.  
选择是否递归扫描子文件夹。

Choose whether to preserve the original subfolder structure.  
选择是否保留原始子文件夹结构。

Choose whether to overwrite existing output files.  
选择是否覆盖已有输出文件。

Optionally enable **Detect foreign languages and translate** after configuring [the translation entry](#translation). Leave it off for OCR alone. Only newly completed OCR files enter this follow-up; existing outputs skipped by OCR can be processed through the translation entry.  
Enabling it expands **Translation checks (shared by both entries)** on the OCR page. Enable independent review and/or proofreading, choose **Model decision** under **When issues are found**, then use **Configure translation and decision models** for the relevant services. Configuring a decision model alone does not enable checks or select that mode. Set these options before starting; changes during a batch apply to the next run.  
按需勾选 **自动检测外文并翻译**，并先配置[翻译入口](#translation)（第 7 节）；不勾选时仅进行 OCR。只有本次新完成的 OCR 文件会进入后续翻译；被 OCR 跳过的已有输出可通过翻译入口处理。 勾选后，OCR 页会展开 **自动翻译核对设置（两入口共用）**：可直接启用二次核对／文本校对，并在 **发现问题时** 选择 **大模型裁决**。点击 **配置翻译与裁决模型** 填写相应服务。只填写裁决模型不会自动启用检查或切换处理方式；应在开始任务前设置，运行中修改用于下次任务。

Click **Start OCR**.  
点击“开始 OCR”。

Confirm the task summary.  
确认任务摘要。

The application submits each PDF as an asynchronous PaddleOCR job.  
程序会将每个 PDF 作为异步 PaddleOCR 任务提交。

It stores the returned `jobId`.  
程序会保存接口返回的 `jobId`。

It then polls the server until the task is complete.  
程序会持续查询服务器，直至任务完成。

### Automatic Large-PDF Splitting   大 PDF 自动拆分

The PaddleOCR local upload path has a 50 MB file-size limit.  
PaddleOCR 本地上传路径存在 50MB 的文件大小限制。

When the application detects a PDF larger than 50 MB, it reads the PDF by page.  
检测到超过 50MB 的 PDF 后，程序会按页读取文件。

It splits the PDF into ordered parts of approximately 45 MB.  
程序会按照原页序拆分为约 45MB 的分段。

It verifies each part before submission.  
提交前会校验每个分段。

It submits each part separately.  
每个分段会分别提交。

It maps the progress of each part back to the original PDF page range.  
程序会将各分段进度映射回原 PDF 的页码范围。

It merges all Markdown output in the original page order.  
程序会按原始页序合并全部 Markdown。

It creates one final `.md` file and one final `.json` file.  
最终只生成一个 `.md` 文件和一个 `.json` 文件。

If a single isolated page is still larger than the safe split target, the application cannot split it further.  
如果某一页单独拆出后仍超过安全拆分目标，程序将无法继续拆分。

The application will report the relevant page number.  
程序会明确提示对应页码。

Encrypted or damaged PDFs may also fail to split.  
加密或损坏的 PDF 也可能无法拆分。

### Markdown Word-Count Quality Check   Markdown 字数质量检测

After each OCR job generates Markdown, the application counts its text before accepting the result. Chinese, Japanese, and Korean unified ideographs are counted one character at a time; non-CJK text is counted by word. Markdown punctuation and formatting symbols are not counted as words.  
每次 OCR 任务生成 Markdown 后，程序都会先统计文本数量，再决定是否接受该结果。中日韩统一表意文字按单个汉字计数，非 CJK 文本按单词计数；Markdown 标点和格式符号不计入字数。

The result passes when it contains at least **150 words/CJK characters per PDF page**. For example, a two-page PDF must contain at least 300 counted units. The page count is read from the PaddleOCR job result when available and otherwise from the local PDF.  
当结果达到**平均每页至少 150 个词/汉字**时即通过。例如，两页 PDF 至少需要 300 个计数单位。程序优先读取 PaddleOCR 任务返回的页数，若返回结果没有页数，则读取本地 PDF。

If the result is below the threshold on the first or second attempt, the application deletes all artifacts from that attempt before submitting a completely new OCR job:  
如果第一次或第二次结果低于阈值，程序会删除该次尝试产生的全部文件，然后重新提交一个全新的 OCR 任务：

```text
example.md
example.json (when present)
example.raw.json
_paddleocr_jobs\<document>.job.json
```

Deleting the job-cache JSON prevents the previous `jobId` from being reused. Each quality attempt receives a distinct batch ID. There are at most **three OCR attempts in total**; this is separate from queue-full submission retries.  
删除 Job 缓存 JSON 可以防止程序复用上一次的 `jobId`。每次质量重试都会使用不同的批次 ID。每个文档**最多共执行三次 OCR**；此流程与“队列已满”时的提交重试相互独立。

If the third OCR result is still below the threshold, the application keeps that final Markdown and JSON for inspection instead of entering an infinite retry loop. It records the count, page count, threshold, attempt number, and warning in the raw JSON, and appends the following warning to the runtime log and final batch summary:  
如果第三次 OCR 结果仍低于阈值，程序会保留最后一次 Markdown 和 JSON 供人工检查，而不会无限重试。Raw JSON 会记录计数、页数、阈值、尝试次数和警告，并在运行日志与最终批处理摘要中追加以下警告：

```text
请核验原件字数，PaddleOCR返回结果可能存在问题。
```

For PDFs larger than 50 MB, the check is applied to every automatically split part using that part's page count. A warning from any part is propagated to the final batch summary.  
对于超过 50MB 并被自动拆分的 PDF，程序会按照每个分段自身的页数分别检查字数；任一分段产生警告时，最终批处理摘要也会显示该警告。

### Optional OpenAI-Compatible LLM Review   可选 LLM 核验

Version `26.12.12.2` can optionally send each generated Markdown file to an OpenAI-compatible Chat Completions API (for example DeepSeek). Each chunk's raw LLM answer is immediately shown in the runtime log. A fresh OCR job is submitted only when the answer confirms missing pages or a severe logic-breaking error; ordinary OCR, layout, table, formula, ordering, or duplication defects do not trigger reconversion. Before resubmission, the app verifies deletion of the current `.md`, result JSON, review report, and jobId cache and logs the deleted paths. An LLM request failure is logged without deleting a successful OCR result.

`26.12.12.2` 可选接入 OpenAI-compatible Chat Completions API（例如 DeepSeek），并在运行日志中逐段即时显示 LLM 原始回答。只有确认缺页、少页、漏页或足以破坏原意的严重逻辑错误时，才会重新转换；普通 OCR、排版、表格、公式、顺序或重复问题不触发重转。重新提交前，程序会核实删除本次 `.md`、结果 JSON、核验报告和 jobId 缓存，并在日志列出已删除路径；LLM 请求失败只记录警告，不删除已成功生成的 OCR 结果。

1. In the PDF OCR page, enable **Check OCR quality with a model**.
2. Open **Preferences → OCR & checks** and enter the provider Base URL (the default is `https://api.deepseek.com/v1`) and API Key.
3. Click **Fetch model list** to query the compatible `GET /models` endpoint, then select a model. A model ID can also be entered manually for providers that do not expose model discovery.
4. Start the normal batch conversion. Long Markdown is reviewed in 50,000-character chunks so the whole file is covered.

The review prompt reserves `has_problem=true` for confirmed missing-page failures and severe errors that make the document's logic invalid. Uncertain findings and ordinary OCR or formatting defects must return false. The model must return structured JSON with a boolean conclusion, severity, summary, issues, and short evidence.

1. 在 PDF OCR 页面勾选 **使用 LLM 核验 OCR 质量**。
2. 打开 **偏好设置 → OCR 与核验**，填写服务商 Base URL（默认 `https://api.deepseek.com/v1`）和 API Key。
3. 点击 **拉取模型列表**，程序会调用兼容的 `GET /models` 接口，然后选择模型；若服务商不支持模型发现，也可手工输入模型 ID。
4. 正常开始批处理。长 Markdown 会按每段 50,000 字符逐段核验，避免只检查文件开头。

The API Key is saved in the same user configuration as the PaddleOCR Token. Use a trusted personal computer and check the provider's data policy; document text is sent to the configured third-party LLM service.  
API Key 会与 PaddleOCR Token 一样保存在当前用户配置文件中。请只在可信的个人电脑上使用，并确认服务商的数据处理政策；文档正文会发送给所配置的第三方 LLM 服务。

#### Test LLM API Connectivity   测试 LLM API 连通性

After entering the Base URL, API Key, and model, click **Test LLM API**. The application sends a small `chat/completions` request asking the selected model to reply `OK`. The request deliberately does not impose a tiny `max_tokens` limit because reasoning models may consume that allowance before producing visible content. A successful result therefore verifies the endpoint, authentication, selected model access, and actual generation path—not merely that `GET /models` is reachable. The test runs in the background and shows the model reply; it does not send document content.

填写 Base URL、API Key 和模型后，点击 **测试LLM API**。程序会向 `chat/completions` 发送一个仅要求所选模型回复 `OK` 的小请求。测试请求不再设置过小的 `max_tokens`，因为推理模型可能在生成可见正文前就耗尽该额度。因此测试成功能够同时验证接口地址、鉴权、模型访问权限和实际生成链路，而不只是验证 `GET /models` 是否可访问。测试在后台运行，会显示模型回复，且不会发送文档内容。

### Progress and Manual Query   进度与手动查询

The application provides a file-progress indicator.  
程序提供文件总进度条。

This shows the number of completed PDFs out of all discovered PDFs.  
该进度条显示已完成 PDF 数量与全部 PDF 数量。

The application also provides a page-progress indicator.  
程序还提供当前页数进度条。

This shows the extracted pages out of the current PDF’s total pages.  
该进度条显示当前 PDF 已解析页数与总页数。

Automatic status polling normally occurs every 3 seconds.  
程序通常每 3 秒自动查询一次任务状态。

Click **Query** to force an immediate status check.  
点击“查询”可立即查询任务状态。

This skips the current polling wait.  
该操作会跳过当前轮询等待。

It immediately queries the active `jobId`.  
程序会立即查询当前活动的 `jobId`。

It does not submit a duplicate job.  
该功能不会重复提交任务。

### Queue-Full Retry Behavior   队列已满时的自动重试

PaddleOCR may return the following message.  
PaddleOCR 可能返回以下提示。

```text
任务提交队列已满，请稍后重试
```

The application also recognizes the equivalent queue-full error code.  
程序也会识别对应的队列已满错误码。

The application waits 20 seconds before retrying.  
程序会等待 20 秒后重试。

It automatically resubmits the current document.  
程序会自动重新提交当前文档。

It attempts submission up to 3 times.  
程序最多尝试提交 3 次。

If all three attempts fail, the current PDF is skipped.  
如果三次尝试均失败，程序会跳过当前 PDF。

The batch then continues with the next file.  
随后继续处理下一个文件。

Rate-limit responses are also retried after a delay.  
遇到请求频率过高时，程序也会等待后重试。

### Stopping a Conversion   停止转换

Use the **Stop** button in the OCR entry to request cancellation.  
在 OCR 入口点击 **停止** 按钮，可以请求取消当前任务。

Clicking it opens a second confirmation dialog.  
点击该按钮后会弹出二次确认窗口。

After confirmation, the application stops submitting new files.  
确认后，程序不再提交新的文件。

It attempts to exit the current polling workflow safely.  
程序会尽量安全退出当前查询流程。

A job already submitted to the PaddleOCR server cannot be cancelled by this application.  
已经提交到 PaddleOCR 服务器的任务无法由本程序撤销。

Its saved `jobId` may be reused during the next run.  
其已保存的 `jobId` 可在下次运行时复用。

Stopping the application does not necessarily stop server-side processing.  
停止本程序并不一定会终止服务器端已经开始的 OCR。

### Manual Markdown Checks   手动检验已有 Markdown

Use the **Word-count check** toolbar button to select one or more existing `.md` files. The application reads the page count from a sibling `.raw.json`/`.json` or same-name PDF when available; otherwise it conservatively treats the document as one page. It reports the counted words/CJK characters and the required threshold without deleting files or resubmitting OCR.

Use the **Model check** toolbar button to review existing `.md` files with the configured OpenAI-compatible model. It runs in the background and writes a sibling `.llm-review.json`. Manual checks are diagnostic only: they never delete files or submit OCR jobs.

使用 主界面的 **字数检验** 按钮 可选择一个或多个已有 `.md`。程序优先从同名 `.raw.json`、`.json` 或 PDF 获取页数，均不存在时按一页计算；该操作只显示字数与阈值，不删除文件，也不重新提交 OCR。

使用 主界面的 **LLM 检验** 按钮 可通过已配置的 OpenAI-compatible 模型核验已有 `.md`。检验在后台运行，并写入同名 `.llm-review.json`。两种手动检验都仅供诊断，不会删除文件或提交 OCR 任务。

### Repair JSON to Markdown   将 JSON 修复为 Markdown

Use the **Repair JSON** toolbar button when OCR completed but no usable Markdown was produced.  
当 OCR 已完成但没有生成可用 Markdown 时，可以使用主界面的“修复 JSON”按钮。

Use it when you downloaded the API `jsonUrl` result.  
当你已经下载接口返回的 `jsonUrl` 结果时，也可以使用该功能。

Use it when you have a previous `.raw.json`.  
当你持有旧版程序生成的 `.raw.json` 时，也可以使用该功能。

Use it when you have PaddleOCR output in JSONL format.  
当你持有 PaddleOCR 返回的 JSONL 文件时，也可以使用该功能。

Supported input formats are listed below.  
支持的输入格式如下。

```text
.json
.jsonl
.raw.json
```

The repair tool parses ordinary JSON and line-delimited JSON.  
修复工具同时支持普通 JSON 和逐行 JSON。

It looks for structures such as the following.  
程序会尝试提取以下结构。

```text
layoutParsingResults[*].markdown.text
```

It writes a same-name `.md` file to the selected output folder.  
程序会在所选输出文件夹中生成同名 `.md` 文件。

If repair fails, a diagnostic file may be created.  
修复失败时，程序可能生成诊断文件。

```text
filename.repair_error.txt
```

---

<a id="translation"></a>

## 7. Document Translation and Markdown Formatting   外文翻译与 Markdown 整理

### Entry and Language Detection   入口与语言检测

Open **Document translation**, select a folder containing existing UTF-8 Markdown files, and optionally include subfolders. The default target language is Simplified Chinese; select another language or enter its name when needed. The source language can be detected automatically, selected from the common PaddleOCR language-code choices, or entered manually. Actual translation coverage depends on the selected LLM.  
打开 **外文文献翻译功能**，选择包含已有 UTF-8 Markdown 文件的文件夹，可选择递归扫描子文件夹。默认目标语言为简体中文，也可选择或手工输入其他语言。来源语言可自动检测、从常用 PaddleOCR 语言代码选项中选择，或手工输入；实际翻译范围取决于所选大模型。

For every file, the translation model reads the **first 300 characters** to identify its main language and determine whether it already matches the target. Matching files are skipped. A manually selected source language is used for translation without disabling this target-language check. Insufficient language evidence, such as an opening containing only links or code, produces an explicit error rather than an assumed detection result.  
程序对每份文件读取**前 300 字符**，由翻译模型识别主要语言并判断是否属于目标语言；已经是目标语言则跳过。手工来源语言用于翻译提示，不取消目标语言判断。若开头只有链接、代码等而无法可靠判断，会明确报错，不会假定识别成功。

The scanner excludes `TRANSLATED_*.md`, `*_TRANSLATED.md`, and a distinct output subtree inside the input folder. Click the **Scan Markdown** toolbar button to inspect the file count before starting.  
扫描会排除 `TRANSLATED_*.md`、`*_TRANSLATED.md`，以及输入文件夹内另设的输出子目录。开始前可点击主界面可见的 **扫描 Markdown** 工具按钮查看文件数量。

### OpenAI-Compatible Models   OpenAI-compatible 模型设置

Open **Preferences → Translation models**. Translation/language detection, secondary translation review, proofreading, and arbitration each have their own model settings tab. Enter the Base URL, API Key, and model or inference-endpoint ID. The presets are:  
打开 **偏好设置 → 翻译模型**，翻译/语言识别、二次翻译核对、文本校对和争议裁决分别提供模型设置标签页。填写 Base URL、API Key、模型或推理接入点 ID。提供以下预设：

| Provider 服务商 | Base URL |
| --- | --- |
| DeepSeek | `https://api.deepseek.com/v1` |
| Kimi / Moonshot | `https://api.moonshot.cn/v1` |
| Doubao / 火山方舟 | `https://ark.cn-beijing.volces.com/api/v3` |
| Custom OpenAI-compatible service 自定义兼容服务 | Enter the provider's API base address 填写服务商的 API 基础地址 |

The application appends `/models` or `/chat/completions` to the Base URL. Click **Fetch models** to fetch model IDs or **Test API** to send a small text request. Providers without a `/models` endpoint can be configured manually, including services that require an `ep-…` inference-endpoint ID. Switching provider presets clears the old Key for that model configuration.  
程序在 Base URL 后追加 `/models` 或 `/chat/completions`。点击 **拉取模型** 获取模型列表，点击 **测试接口** 发送小型文本请求。不支持 `/models` 的服务可以手填模型；要求推理接入点的服务可填写 `ep-…` 等 ID。切换服务商预设时，会清空该模型配置的旧 Key。

The selected model must support Chat Completions text input/output. Translation uses a model input budget instead of a fixed character count. In **Preferences → Translation models → Translation chunk budget**, set the input-limit percentage from **50% to 80%**, default **50%**. Typed values outside that range cannot be saved or used.  
所选模型须支持 Chat Completions 文本输入与输出。翻译按模型输入预算分段，不再固定按字符数切。在**偏好设置 → 翻译模型 → 翻译分段预算**中，将输入上限使用比例设置为 **50%–80%**，默认 **50%**；手填超出范围的值不能保存或运行。

**Where the limit comes from:** **Fetch models** retains explicit input, context and output limits when `/models` supplies them, including supported fields such as `max_input_tokens`, `context_length` and `max_output_tokens`. Standard OpenAI-compatible model listings do not guarantee any limit metadata. If unavailable, the fallback is the official DeepSeek-V4.1-Flash catalog's **1,000,000-token context / 256,000-token output** defaults. Each model shows its source. Enable **Override the input limit manually** to enter the actual deployment's input limit. Settings persist; changing the endpoint or model clears a manual override, and cached API limits apply only to the same endpoint/model. Fetch again after provider limit changes.  
**上限来源：**点击**拉取模型**时，保留 `/models` 实际返回的输入、上下文及输出限制，识别 `max_input_tokens`、`context_length`、`max_output_tokens` 等明确字段。标准 OpenAI-compatible 模型列表不保证包含限制；拿不到时使用官方 DeepSeek-V4.1-Flash 目录的 **1,000,000 tokens 上下文 / 256,000 tokens 输出**默认值。各模型显示数值来源；可勾选**手动设置输入上限**，按实际接入服务填写并保存。切换接口或模型会清除手动覆盖，缓存的接口限制仅用于相同接口和模型；服务商调整限制后须重新拉取。

Fallback references: [official model catalog](https://github.com/deepseek-ai/deepseek-harness/blob/687f282e8625c6b8d11ff58211a90524be2e4317/packages/llm/llm-deepseek/src/models.ts) and [context/output defaults](https://github.com/deepseek-ai/deepseek-harness/blob/687f282e8625c6b8d11ff58211a90524be2e4317/packages/llm/llm-deepseek/src/defaults.ts). These are fallback values, not a guarantee for every compatible deployment.  
兜底数值依据：[官方模型目录](https://github.com/deepseek-ai/deepseek-harness/blob/687f282e8625c6b8d11ff58211a90524be2e4317/packages/llm/llm-deepseek/src/models.ts)及[上下文/输出默认配置](https://github.com/deepseek-ai/deepseek-harness/blob/687f282e8625c6b8d11ff58211a90524be2e4317/packages/llm/llm-deepseek/src/defaults.ts)。这组值是兜底配置，不代表所有兼容服务都具备同等容量。

**How chunks fit:** default 50% means a 500,000-token total-input ceiling before a safety margin and prompt overhead. The budget includes system instructions, JSON/message framing and translations used by comparison, proofreading and arbitration. The smallest enabled model budget can reduce a source chunk. When a context window is known, output space is reserved too; with the fallback's 256,000-token output reserve, selecting 80% is capped at 744,000 input tokens before the safety margin. Compatible APIs have no universal tokenizer: the app conservatively estimates with UTF-8 bytes plus message overhead, rather than claiming exact counts.  
**如何分段：**默认 50% 对应整次输入最高 500,000 tokens，再扣除安全余量与提示词开销。预算计入系统指令、JSON/消息封装及核对、校对、裁决所需的译文；参与步骤中更小的模型预算会进一步限制原文段长。已知上下文窗口时同时为输出留空间；使用默认 256,000 tokens 输出预留时，即使选择 80%，实际输入也会先限于 744,000 tokens，再扣安全余量。兼容接口没有统一 tokenizer，程序使用 UTF-8 字节数加消息开销作保守估算，不声称通用的精确 token 计数。

Complete Markdown paragraphs and code blocks are kept together where the budget permits; an oversized block is split further. Actual generated responses are checked before each downstream request. Excessive expansion or output truncation causes a smaller **original source** chunk to be translated and checked afresh; partial translations are never accepted. Prompts request preservation of citations, numbers, formulas, code, images and links. When an output cap is known, it is sent with the request to avoid a small server default truncating a long translation. Empty/filtered responses or invalid review JSON fail the document. Inspect cross-chunk context and model accuracy.  
预算允许时保留完整 Markdown 段落与代码块；单块过大才继续拆分。各后续请求发送前会按实际译文再次检查；译文膨胀超预算或输出截断时，缩小**原文分段**后重新翻译、核对，不接受残缺译文。提示模型保留引用、数字、公式、代码、图片与链接；已知输出上限时会随请求提交，避免服务端较小的默认输出长度截断长译文；空响应、过滤响应或无效核验 JSON 仍按失败处理。跨段上下文与模型准确性仍须复核。

![Translation chunk budget preferences](docs/screenshots/translation-budget.png)

### Secondary Translation Review and Arbitration   二次翻译核对与争议裁决

Enable **Independent translation review** and configure its model to independently translate each original chunk again, then compare both translations against the source for omissions, mistranslations, numbers, and citations. Choose how disagreements are resolved:  
The OCR and translation entries use the same checkboxes and decision-mode selection. At least one check must be enabled to select an issue-handling mode.  
勾选 **二次翻译核对** 并指定模型后，该模型会独立重译每段原文，再对照原文比较两份译文中的漏译、误译、数字和引文问题。发现问题时可选择以下裁决方式：

- **用户自行裁决 — User decision:** inspect the original, drafts and findings; keep the first or second draft as pending review, or discard the current drafts and retry this chunk. Keeping a disputed draft does not approve it for upload.
  **用户自行裁决：**查看原文、稿件及问题，可保留第一稿或第二稿并标记待处理，或丢弃本次稿件、重试当前分段；保留有争议的稿件不代表核验通过，也不会据此上传。

- **大模型裁决 — Model decision:** a separately configured arbitration model selects an acceptable translation against the source. An unresolved decision or a finding that both candidates have problems keeps the document pending review.
  **大模型裁决：**另行指定裁决模型，对照原文选择可接受的译文；未能明确批准或两份均存在问题时，文件保持待处理状态。

### Allow the Decision Model to Revise   授权裁决模型直接修订

Enable at least one quality check, select **Model decision**, then optionally select **Allow model revisions**. Permission is **off by default**, saved and shared by translation and post-OCR translation. Each task captures its settings at the start; later changes apply to the next task. The checkbox is disabled when model arbitration is inactive.  
先启用至少一项检查并选择 **大模型裁决**，再按需勾选 **允许裁决模型直接修订译文**。授权**默认关闭**，会保存并由独立翻译与 OCR 后自动翻译共用。任务开始时固定权限，运行中修改对下次任务生效；没有启用大模型裁决时该选项置灰。

Without permission, the model can approve an existing candidate but cannot replace it with newly written text. With permission, it can return a complete corrected translation for a translation dispute or proofreading finding. The reviewer or proofreader automatically checks the revision against the source; a passing revision is applied without another confirmation and continues through the remaining checks. Originals and existing translations remain protected.  
未授权时，模型仍可批准已有候选稿，但不能用新写的文字替换译文。授权后，可针对翻译分歧或校对疑点返回完整修订稿，由二次核对／校对模型自动对照原文核验；通过后直接采用并继续其余检查，无需用户再次确认。原文及已有译文仍不会覆盖。

Missing revisions, failed or inconclusive checks, invalid responses and network failures remain pending. Available revisions can be kept or retried in the issue dialog; keeping one manually does not approve it for upload. Reports include `allowArbiterRevision`, effective `arbiterRevisionAuthorized` and `checks[].revisions`, retaining before/after text, verification and whether the revision was applied.  
修订稿缺失、核验失败或仍有疑点、响应格式错误、网络失败均保持待处理。弹窗保留可用修订稿供选择或重试，人工保留不代表核验通过，也不会据此上传。报告通过 `allowArbiterRevision`、实际生效的 `arbiterRevisionAuthorized` 及 `checks[].revisions` 保存权限、修订前后文字、核验结果和是否已采用。

![Model revision permission / 模型修订授权](docs/screenshots/arbiter-revision.png)

### Fully Automatic Mode   强制全自动模式

Enable **Fully automatic (no manual decisions)** in the OCR/translation quality options or **Preferences → LLM service**. This is a saved, shared setting. It enables translation proofreading, forces model decisions and grants revision permission; select the proofreading and decision models before starting. Settings are captured for each run, including post-OCR translation and Markdown formatting.  
在 OCR／翻译质量选项或 **偏好设置 → LLM 服务** 启用 **强制全自动（无需人工裁决）**。这是保存到配置的共用设置，会启用译文文本校对、强制模型裁决并授予修订权限；开始前配置校对和裁决模型。本次任务固定设置，OCR 后翻译与 Markdown 整理同样适用。

Translation disputes and proofreading findings go to the decision model. Authorized corrections are independently verified before adoption. Formatting findings receive verification-only model arbitration, without a second formatting pass; deterministic content-loss checks cannot be overridden. Processing and completion do not wait for decision dialogs.  
翻译分歧和校对疑点交给裁决模型，修订稿独立核验通过后自动采用。整理疑点只做模型复核裁决，不进行二次整理；确定性的内容缺失检查不能被裁决覆盖。处理与完成不等待人工选择弹窗。

Operations that fail before producing a draft get at most two attempts. Unresolved or failed checks preserve an available draft and report as pending, or record a failed file when no draft exists, then continue with the batch. Pending results are never approved for automatic GitHub upload. Configuration errors still need to be fixed before starting; full automation does not turn failed checks into approval.  
尚未生成稿件的操作失败最多尝试两次。疑点未解决或核验失败时，已有稿件和报告保留为待处理；无稿件时记录文件失败，再继续后续文件。待处理结果不能自动上传 GitHub。启动前仍须完成有效配置；全自动不会把失败检查改成通过。

![Fully automatic processing / 强制全自动处理](docs/screenshots/force-automatic.png)

### Text Proofreading   文本校对

Enable **Text proofreading** independently or after secondary review, and configure its model. It checks the final selected translation against the source for awkward or broken sentences, missing characters and omissions, without polishing or rewriting it. With **Model decision** selected, findings go to the configured decision model for an independent check against the source, selected translation and proofreading report. Only explicit approval with no remaining problem clears a finding. Confirmed problems, inconclusive decisions and unresolved translation disputes remain pending and block automatic uploads. In user mode, unresolved proofreading findings open the issue dialog; the findings remain in the report.
**文本校对** 可单独启用，也可在二次核对后启用，并另行指定模型。模型结合原文检查最终选定译文是否存在语句不通、缺字少字、漏译等问题；不擅自润色或改写。选择 **大模型裁决** 时，校对疑点会进一步交给指定裁决模型，独立对照原文、最终译文及校对报告复核。只有明确返回批准且确认没有遗留问题，才会排除该疑点；真实问题、不能明确批准或尚未解决的翻译分歧仍保留待处理，禁止自动上传。用户模式下，未解决的校对问题会打开问题弹窗，并保留报告供人工复核。

### Resolve Issues Without Losing Drafts   问题弹窗与稿件选择

In manual mode, unresolved translation or formatting findings show a dialog with the concrete problem, source, available drafts and full report. Choose **Keep first draft**, **Discard and retry previous step**, or **Keep second draft**. The second-draft action and tab appear only when a second translation actually exists; Markdown formatting never generates a second candidate. If generation failed before any draft exists, choose **Skip this file** or retry.  
未启用强制全自动时，翻译或整理仍有未解决的问题会弹窗显示具体原因、原文、已有稿件及完整报告，可选 **保留第一稿／删除并重试上一步／保留第二稿**。只有确有第二份译文时才显示第二稿按钮与标签；Markdown 整理不会生成第二候选稿。生成阶段失败、尚无稿件时，提供 **跳过此文件** 或重试。

Retry discards the current in-memory generated drafts and reruns only the current chunk or failed file. Original Markdown/PDF files and already completed chunks/files are retained; retries require an explicit click. Kept drafts with unresolved findings remain `needs_review` and cannot auto-upload. Closing the dialog also leaves an existing draft pending. Stopping disconnects the active model request and cancels the remaining work.

重试会丢弃本次尚未落盘的生成稿，仅重做当前分段或失败文件；不删除原 Markdown／PDF，也不重做已完成的分段或文件，只有用户明确点击才重试。保留仍有疑点的稿件会继续标记 `needs_review`，不会自动上传；关闭问题窗口也会让已有稿件保持待处理。停止时程序会断开当前 LLM 连接，并取消后续处理。

With model arbitration enabled, the decision model still runs first. The dialog appears only if a problem remains unresolved or a later check fails; successful model arbitration does not ask for a manual choice.  
已选择大模型裁决时，仍先运行裁决模型；只有疑点仍未解决或后续检查失败时，才弹窗让用户选择。模型已明确裁决通过时不会再要求人工选择。

![Draft choices / 稿件选择](docs/screenshots/processing-issue.png)

### Decision Logs and Pending Results   裁决日志与待处理原因

Each file logs the actual enabled checks, decision mode and model used by its captured job settings. A dispute logs the start of the model call, its decision and reason. The report preserves original proofreading findings in `checks[].proofreading`, the independent decision in `checks[].proofreadingArbitration`, and unresolved causes in `pendingReasons`. A pending result means a check has not been approved, not necessarily that model arbitration was skipped. If an existing translation is skipped, preserve and move it with its report before retrying.  
每份文献会按任务开始时固定的设置，记录实际启用的检查、处理方式和裁决模型；有争议时记录模型调用开始、裁决结果及理由。报告通过 `checks[].proofreading` 保留原校对疑点，通过 `checks[].proofreadingArbitration` 保存独立裁决，并用 `pendingReasons` 区分未解决的翻译分歧与校对问题。“尚未通过”表示仍有检查未获批准，不表示一定没调用裁决模型。已有译文被跳过时，须先另存并移走译文及报告再重试。

![Post-OCR translation checks](docs/screenshots/ocr-translation-checks.png)

### Output Location, Names, and Reports   输出位置、命名与报告

When **Save translations beside source files** is selected, **Translation folder** is greyed out, cannot be edited, and follows **Source folder**, including typed changes. **Browse** first asks whether to override this setting. Only confirming and selecting a folder unlocks the field and clears the checkbox; cancelling either dialog keeps the current setting. With subfolders enabled, each translation is still saved beside its own source file.  
勾选**译文保存在原文所在文件夹**时，**译文位置**呈灰色、不可编辑，并始终与**原文位置**同步（包括手工输入）。点击**选择文件夹**会先提示“您已选择‘译文保存在原文文件夹’，是否需要强制覆盖设置？”。只有确认且选定新目录后才取消勾选并解锁；取消任一对话框均保留原设置。递归处理时，每份译文仍保存在对应原文所在子文件夹。

Choose **Save translations beside source files**, or clear that option and select a separate output directory. A separate directory preserves the relative subfolder structure. The filename marker can be placed before or after the original name:  
可选择 **译文保存在原文所在文件夹**，或取消该选项并指定独立输出目录。独立目录保留原有子目录层级；文件名标记可放在原名称之前或之后：

```text
TRANSLATED_example.md
example_TRANSLATED.md
```

Original files are retained and existing translations are not overwritten. Each new translation has a sibling `*.translation.json` report recording languages, input/output SHA-256, model IDs, chunk checks, and arbitration. Chunks with secondary review retain both candidates in the report. API keys are not included.  
原文件会保留，已有同名译文不会覆盖。每份新译文旁会生成 `*.translation.json` 报告，记录语言、输入/输出 SHA-256、模型 ID、分段检查及裁决；启用二次核对的分段还会保留两份候选译文。报告不包含 API Key。

| Status 状态 | Meaning 含义 |
| --- | --- |
| `verified` | At least one check enabled and all enabled checks passed 至少启用一项检查，且全部启用检查通过 |
| `needs_review` | An unresolved review or proofreading problem 仍有未解决的核对或校对问题 |
| `unverified` | No quality checks enabled 未启用质量检查 |
| `target_language` | Already in the target language; skipped 已是目标语言，跳过 |
| `existing` | Translation already exists; skipped 已有译文，跳过 |

These statuses record the current model checks or user decision, not a guarantee of correctness. To retry a pending document, first preserve and move the existing translation and report so the overwrite protection does not skip it. **Stop** disconnects the active model request and keeps completed files. A GitHub write already in progress finishes its response before cancellation.

这些状态记录本次模型检查或用户裁决，不保证内容绝对正确。重新处理待处理文献前，请先另存并移走已有译文和报告，以免覆盖保护将其跳过。点击翻译入口的 **停止** 会断开当前 LLM 连接，保留已完成的文件。已开始的 GitHub 写入会等到响应返回后停止。

### Format Markdown for Human Reading   Markdown 排版整理

Click **Format MD** in the always-visible toolbar. Choose one `.md` / `.MD` file or a folder, optionally include subfolders, and choose output beside the source or in a separate folder. Source files and translations are both supported; folder scans skip formatted outputs and a distinct output subtree. Relative directories are preserved. Choose `FORMATTED_` before the name or `_FORMATTED` after it. Existing outputs or reports are never overwritten.  
点击始终可见工具栏中的 **MD 整理**，选择单个 `.md`／`.MD` 文件或文件夹，可包含子文件夹；整理稿可放在原文件夹或指定位置，并保留相对目录。原文及译文均可整理，扫描会跳过已有整理稿和独立输出子目录。文件名可选 `FORMATTED_` 前缀或 `_FORMATTED` 后缀，已有结果或报告不会覆盖。

Configure the **Formatting model** and **Verification model (review only)** independently, or enable the shared LLM provider. The formatting call improves headings, paragraphs, blank lines, lists and tables while preserving the original language, content and order. It must not translate, summarize, polish, repair suspected OCR errors, or invent headings. A second independent call compares the source and formatted draft and returns findings only; it never regenerates or rewrites the draft.  
分别配置 **整理模型** 和 **核验模型（只校对）**，也可共用统一 LLM 服务。整理调用优化标题层级、段落、空行、列表和表格，保留原语言、内容与顺序，不翻译、摘要、润色、擅自修复疑似 OCR 错字或补写标题；随后独立调用核验模型对照原文与整理稿，只返回问题及结论，不重新生成或改写整理稿。

Long documents share the 50%–80% input-limit percentage used by translation. Both models' prompts, source and expected formatted content count toward the budget. Complete code blocks, displayed equations and contiguous tables stay together; a block that cannot fit fails with an actionable message. Truncated formatting output is not silently retried. Additional local checks detect changes to text order, numbers, links, code and equations even if the verifier approves.  
长文共用翻译的 50%–80% 输入上限比例，预算同时计入两个模型的提示词、原文与预估整理稿。完整代码块、展示公式及连续表格不拆开，无法装入模型预算时提示提高上限或更换模型；输出截断不会静默重做。除 LLM 核验外，本地还检查文字顺序、数字、链接、代码及公式变化，不能仅凭模型一句“通过”放行已检测出的改变。

Each result has a sibling `*.formatting.json` report with source/output SHA-256, model IDs, budgets, chunk checks and any explicitly requested retries. Findings, malformed reviews or verification failures preserve the draft as pending review and open the issue dialog. Each attempt formats once and then verifies; a new attempt runs only when the user chooses retry. No automatic upload follows formatting. Manual GitHub upload also requires the original document's prior quality evidence, so formatting cannot turn an unverified OCR result into an upload-approved document.  
每份结果旁保存 `*.formatting.json`，记录输入／输出 SHA-256、模型、预算、分段核验和用户主动重试。发现问题、核验格式不合法或核验调用失败时，保留整理稿为待处理并显示问题弹窗。每次尝试只整理一次再核验，只有点击重试才开始新尝试；整理后不自动上传。后续手动上传仍要求原文已有的质量核验记录，不能借排版整理将未核验的 OCR 文档变为可上传文件。

The source is retained. Formatting checks content consistency and readability; it does not establish the truth of the document or guarantee error-free OCR. Closing the formatting window keeps a running job in the background; reopen **Format MD** to inspect or stop it. OCR/translation and installation are blocked while formatting runs.  
原文始终保留。整理核验检查内容一致性和可读性，不证明文献事实正确或 OCR 绝无错误。关闭整理窗口时任务继续在后台运行，重新点击 **MD 整理** 可查看或停止；整理期间阻止同时启动 OCR／翻译及安装更新。

![Markdown formatting / Markdown 整理](docs/screenshots/markdown-formatting.png)

---

<a id="output-files"></a>

## 8. Output Files and Task Recovery   输出文件与任务恢复

### Normal PDFs of 50 MB or Less   50MB 及以下的普通 PDF

For a source file named `example.pdf`, the application normally creates the following files.  
对于名为 `example.pdf` 的源文件，程序通常会生成以下文件。

```text
example.md
example.raw.json
```

If an error occurs, the application may also create the following diagnostic file.  
如果处理失败，程序还可能生成以下诊断文件。

```text
example.error.txt
```

### PDFs Larger Than 50 MB   超过 50MB 的 PDF

Large PDFs are automatically split by page into parts of approximately 45 MB.  
程序会按页将大 PDF 自动拆分为约 45MB 的分段。

Each part contains no more than approximately 900 pages.  
每个分段最多约 900 页。

Each part is submitted separately.  
每个分段会分别提交。

The results are merged after all parts are complete.  
全部分段完成后，程序会合并结果。

The final output contains the following files.  
最终输出包含以下文件。

```text
example.md
example.json
```

The merged JSON contains source-file metadata and the OCR result of each split part.  
合并后的 JSON 包含源文件信息以及各拆分段的 OCR 结果。

Temporary split files are stored in the following directory.  
临时拆分文件保存在以下目录。

```text
_paddleocr_split_work
```

Temporary split PDFs and intermediate results are removed after a successful merge.  
合并成功后，临时 PDF 和中间结果会被自动清理。

Job cache files may remain for troubleshooting and task recovery.  
为便于排错和任务恢复，job 缓存文件可能继续保留。

### Translation Output   翻译输出

Translation creates `example_TRANSLATED.md` or `TRANSLATED_example.md`, plus a `*.translation.json` review report, in the selected output location. Original Markdown files are retained. See [translation output options](#translation) for naming, review status, and overwrite protection.  
翻译会在所选位置生成 `example_TRANSLATED.md` 或 `TRANSLATED_example.md`，并生成 `*.translation.json` 检查报告；原 Markdown 会保留。命名、核验状态及覆盖保护见[外文文献翻译](#translation)（第 7 节）。

### Formatted Markdown Output   Markdown 整理输出

Formatting creates `example_FORMATTED.md` or `FORMATTED_example.md` plus `*.formatting.json`. A translated source can become `example_TRANSLATED_FORMATTED.md`; its report retains the translation role for GitHub content filtering. Pending formatting results remain local and are not approved for upload.  
整理生成 `example_FORMATTED.md` 或 `FORMATTED_example.md` 及 `*.formatting.json`。译文整理后可以是 `example_TRANSLATED_FORMATTED.md`，报告保留译文类型供 GitHub 内容筛选；待处理结果保留本地，不视为上传核验通过。

### Log File   日志文件

The output directory contains the following log file.  
输出目录中会生成以下日志文件。

```text
paddleocr_batch_log.txt
```

The log records successful files, skipped files, failed files, model selection, input/output paths, and processing times.  
日志会记录成功、跳过、失败、模型选择、输入输出路径和处理时间。

### Job Cache   Job 缓存

Submitted task IDs are stored in the following directory.  
已提交任务的 ID 保存在以下目录。

```text
_paddleocr_jobs
```

If the application is interrupted, the saved `jobId` may allow the next run to continue querying the existing server task.  
如果程序中断，已保存的 `jobId` 可能使下次运行能够继续查询已有服务器任务。

This may avoid submitting the same document again.  
这样可能避免重复提交同一文档。

**Abnormal job recovery:** normal queries require a successful HTTP response, integer `code=0`, and a recognized `pending`, `running` or `done` state. Other codes, failed/unknown states, malformed responses, network failures and query timeouts use the same bounded recovery. After an initial abnormal result, retry that job ID at most three times; normal waiting states do not consume or reset this error budget. If it still fails, remove and verify removal of the old local job record, then resubmit using the batch identifier format from 26.10.20.01. Allow at most three resubmissions after the original job; if all fail, log a skip and continue with later files. Stop cancels recovery. A cache-deletion failure ends that file instead of silently reusing the bad ID. Existing queue-full/rate-limit handling and quality-driven reprocessing retain their separate bounds.  
**异常 jobId 恢复：**正常查询须为成功 HTTP 响应、整数 `code=0`，且状态为 `pending`、`running` 或 `done`。其他错误码、失败／未知状态、无效响应、网络错误和查询超时统一进入有界恢复。首次异常后，同一 jobId 最多重试 3 次；正常等待不占用也不重置该异常预算。仍失败则删除并确认旧 jobId 缓存已移除，再按 26.10.20.01 的批次标识格式重新提交；原始任务之外最多重新提交 3 次，全部失败就记录跳过并继续后续文件。停止操作不会触发重提；缓存删除失败会结束该文件，避免继续复用坏 ID。已有队列满／限流提交重试、质量核验重做分别保留自身次数上限。


---

<a id="github-upload"></a>

## 9. Upload Reviewed Files to GitHub   核验后上传 GitHub

Open the third entry, **GitHub document uploads**, to configure a destination, scan and upload documents independently. You can also open **Preferences → GitHub uploads → Open upload setup wizard**. All three entries share the destination, session credentials and upload-content choice. The four-step wizard supports Chinese and English.  
第三入口 **GitHub 文档上传** 可独立配置目标、扫描并上传文档，无需先运行 OCR／翻译，也不用开启自动上传。也可从 **偏好设置 → GitHub 上传 → 打开上传设置向导** 配置；仓库、会话凭据与上传内容选项由三个入口共用，四步向导支持中英文。

![GitHub document uploads / GitHub 文档上传](docs/screenshots/github-workspace.png)

### Four-Step Setup   四步设置

1. **Connect GitHub.** Click **Create an access token on GitHub** to open GitHub in your browser, or paste an existing token. For a fine-grained token, choose the repository's resource owner, select the target under **Repository access**, and set **Repository permissions → Contents → Read and write**. Copy the generated token into the masked input and click **Connect & continue**.  
   **连接 GitHub。**点击 **在 GitHub 创建访问凭据** 在浏览器中创建 Token，或粘贴已有 Token。创建细粒度凭据时，选择目标仓库的所属账号，在 **Repository access** 中选择该仓库，并将 **Repository permissions → Contents → Read and write** 设为读写。将生成的 Token 粘贴到隐藏输入框，点击 **连接并继续**。

2. **Choose a repository.** Select an accessible repository from the loaded list, or paste its GitHub URL; `owner/repository` is also accepted. If you need a new repository, use the GitHub creation button, select **Add a README file**, and paste the new repository's URL into the wizard. Organization repositories may require administrator approval of the token.  
   **选择仓库。**从自动读取的列表中选择可访问的仓库，或直接粘贴 GitHub 仓库链接，也支持 `owner/repository`。没有仓库时，可点击按钮前往 GitHub 新建，勾选 **Add a README file**，再将新仓库链接粘贴回向导。组织仓库可能需要管理员批准 Token。

3. **Choose the destination.** The actual default branch is selected for a new repository choice; a saved branch is retained when it is still available. Leave the folder empty for the repository root, use **Browse existing folders** to select or open subfolders, or enter a new relative path such as `papers/2026`. New folders are created with the first uploaded file.  
   **选择保存位置。**新选择仓库时会自动使用该仓库的真实默认分支；重新设置时会保留仍然有效的已保存分支。文件夹留空即使用仓库根目录，可点击 **浏览已有文件夹** 选择或打开子目录，也可填写 `papers/2026` 等新的相对路径；新目录会随首个文件上传而创建。

4. **Review and save.** Check the repository, branch and folder in the summary. Keep **Upload verified Markdown automatically** enabled if desired, then click **Save settings**. Cancelling the wizard leaves the previous settings and token unchanged. Editing the token or destination invalidates the previous check and requires another check before saving.  
   **确认并保存。**核对摘要中的仓库、分支和文件夹，按需勾选 **自动上传核验通过的 Markdown**，然后点击 **保存设置**。取消向导会保留之前的设置和 Token；修改凭据或保存位置后，须重新检查才能保存。

Connection checks only read account, repository, branch and folder information. They do not create a repository, branch, folder, test file or commit. They can confirm access and detect some permission problems, but do not prove Contents write permission or bypass branch protection; the actual upload still checks these conditions.  
连接检查只读取账号、仓库、分支和文件夹信息，不会创建仓库、分支、目录、测试文件或提交。检查可以确认可访问性并发现部分权限问题，但不保证 Contents 写入权限，也不会绕过分支保护；实际上传仍会校验这些条件。

The Token is held only for the current session. Repository, branch and folder settings are saved, so the next launch only needs reconnection with a valid token. Existing `GITHUB_TOKEN` or `GH_TOKEN` process bindings can also be used.  
Token 仅保留在本次运行内存中，仓库、分支和目录设置会保存；下次启动时只需使用有效 Token 重新连接，也可使用进程已有的 `GITHUB_TOKEN` 或 `GH_TOKEN`。

![GitHub upload setup wizard / GitHub 上传设置向导](docs/screenshots/github-setup-review.png)

### Choose Content and Upload Missing Documents   选择内容与手动补传

Choose **Originals only**, **Translations only**, or **Originals and translations** in the third entry or GitHub upload preferences. This setting applies to automatic uploads and manual uploads. “Originals” means source/OCR Markdown, not the original PDF. The choice and local folder are saved; the Token remains session-only.  
在第三入口或 GitHub 上传偏好设置中选择 **仅上传原文／仅上传翻译稿／同时上传**，自动上传和手动上传均遵循此选项。“原文”指来源或 OCR 生成的 Markdown，不包含 PDF。内容选择和本地位置会保存，Token 仍仅在本次运行中保留。

1. Open **GitHub document uploads** (or click **Scan and upload missing documents** in preferences to jump there), choose the local folder containing the documents, and set the content choice before scanning. Relative subdirectories are retained under the configured remote folder. For separate original and translation folders, scan and upload each folder with the corresponding choice.  
   打开第三入口 **GitHub 文档上传**（也可从偏好设置点击 **手动扫描与补传** 跳转），选择本地文件夹，并在扫描前选择上传内容；相对目录保留在设置的远端目录下。原文和译文分开保存时，可分别选择对应文件夹与内容类型进行补传。
2. Click **Scan missing documents**. The application reads the complete remote tree and shows existing files, files ready to upload, and files needing review. Existing paths are skipped. Only missing, verified files are selected by default; use Ctrl / Shift to adjust the selection. No upload occurs during scanning.  
   点击 **扫描缺失文档**，程序读取完整远端目录，列出远端已有、可以补传和需要核验的文件；同名路径跳过，默认只选中缺少且核验通过的文件，可用 Ctrl / Shift 调整选择。扫描阶段不会上传。
3. Click **Upload selected documents**, review the exact destination and count, then confirm. Before each commit the application checks the file fingerprint and review again, then rechecks the remote path to avoid overwriting a file added since scanning. Stop cancels the remaining work after the current API request; successful uploads remain on GitHub.  
   点击 **上传选中文档**，确认目标仓库、分支、目录、内容类型及数量。每次提交前重新检查核验结果与文件指纹，并再次检查远端路径，避免覆盖扫描后新增的文件。停止会在当前 API 请求返回后取消后续文件，已上传的文件保留在 GitHub。

New OCR/manual LLM review reports include a text fingerprint; translations use their recorded output SHA-256 and quality results. A legacy report without a matching fingerprint cannot authorize manual upload: run **Check OCR with a model** again for the source Markdown. Keep the `*.llm-review.json` / `*.translation.json` sidecars beside their document. Missing, failed or changed evidence is shown in the list and is not uploaded. If the remote tree cannot be completely read, scanning fails without uploading.  
新版 OCR／手动 LLM 核验报告会记录文本指纹，译文使用输出 SHA-256 及质量结论。旧报告缺少对应指纹时不能直接手动补传，请对来源 Markdown 重新运行 **手动 LLM 核验**。将 `*.llm-review.json`／`*.translation.json` 保留在文档旁；缺少报告、检查失败或文件变化均在列表标明且不上传。无法完整读取远端目录时扫描会报错，不会据此上传。

![Manual comparison and upload / 手动比较与补传](docs/screenshots/github-manual-upload.png)

### Upload Rules   上传规则

Automatic upload handles current OCR/translation results; manual upload handles existing local documents. Both require positive review evidence:  
自动上传处理本次 OCR／翻译结果，手动上传处理本地已有文档，两者均要求有通过的核验记录：

- OCR Markdown must have positive LLM-review evidence and no failed word-count check, quality warning, or review error; every automatically split part must pass.
  OCR Markdown 须有通过的 LLM 核验结果，不得存在字数检查失败、质量警告或核验错误；自动拆分的全部分段均须通过。

- Translations must have at least one quality check enabled and pass every enabled check. An upstream OCR quality warning blocks upload even when translation checks pass.
  译文须至少启用一项质量检查，且全部启用检查通过；上游 OCR 存在质量警告时，即使译文检查通过也不会上传。

- File content must still match the reviewed output. Unverified, unresolved, already-existing, or target-language-skipped translation results are not uploaded.
  文件内容须与核验时一致；未核验、问题未解决、已有译文跳过或目标语言跳过的结果不会上传。

Only Markdown is uploaded, preserving relative directories. PDFs, reports, configuration files, tokens, and image attachments are not uploaded. The limit is 20MB per file; existing remote files are never overwritten. Upload errors are logged and local output is retained.  
仅上传 Markdown，并保留相对目录；不上传 PDF、报告、配置、Token 或图片附件。每文件限制为 20MB，远端同名文件不覆盖。上传失败会记录日志，本地文件会保留。

The GitHub Contents API creates commits on the selected existing branch. It does not create a branch or a PR. For a review workflow, select an existing dedicated branch and open a PR separately. Repository permissions, branch protection, network policy, and API limits still apply.  
程序通过 GitHub Contents API 在所选已有分支创建提交，不自动创建分支或 PR。需要审阅时，可选用已有专用分支，再另外创建 PR；仓库权限、分支保护、网络策略和 API 限额仍会影响结果。

---

<a id="build-exe"></a>

## 10. Build and Distribute the Windows EXE   构建与分发 Windows EXE

### Publish with GitHub Actions   通过 GitHub Actions 自动发布

The [Windows release workflow](.github/workflows/windows-release.yml) builds the tagged source on Windows x64 using Python 3.12 and Nuitka. Enable Actions in the repository. The build job has read access. The publish job uses the built-in `GITHUB_TOKEN` with `contents: write`. Keep the four-part version in the GUI, launcher and build script in sync before tagging.

[Windows release 工作流](.github/workflows/windows-release.yml) 在 Windows x64 上用 Python 3.12 和 Nuitka 构建标签对应的源码。仓库需启用 Actions。构建任务只读，发布任务使用 GitHub 自带的 `GITHUB_TOKEN`，需要 `contents: write` 权限。打标签前请同步主程序、启动器和打包脚本的四段版本号。

| Trigger / 触发方式 | What happens / 执行结果 |
|---|---|
| Open or update a PR that changes the Windows packaging files / 提交或更新涉及 Windows 打包文件的 PR | Builds the EXE and ZIP, verifies GUI startup and saves the `windows-x64` artifact. Publishing stays disabled. / 试编译 EXE 和 ZIP，验证窗口启动，保留 `windows-x64` 构建产物。不会发布 Release。 |
| Push a tag such as `v26.12.12.2` or `26.12.12.2` / 推送版本标签 | Creates a draft with generated notes, uploads the verified files and publishes it. / 先生成带更新说明的草稿，上传已验证的文件，再正式发布。 |
| Publish a stable source-only Release on GitHub / 在 GitHub 手动发布只有源码的正式版 | Adds the build files to that Release and preserves your notes. During compilation, source updates remain available. / 保留手写的发布说明，编译完成后补齐附件。编译期间用户仍可安装源码更新。 |
| **Actions → Windows release → Run workflow** | Builds and tests a downloadable `windows-x64` artifact without publishing a Release. / 仅构建和验证，产物可在该次运行的 `windows-x64` 中下载，不对外发布。 |

Each build verifies the source and launcher versions, Windows file metadata, SHA-256 values and update ZIP contents. The packaged GUI must start in a fresh profile and report the expected version within 120 seconds. The publish job checks that the tag still points to the built commit. It leaves existing drafts, prereleases and uploaded full update ZIPs untouched. Use the tag route if your repository locks published assets.

工作流会检查源码和启动器版本、Windows 文件版本、SHA-256 和完整更新 ZIP 的内容。打包后的程序必须在全新配置下启动，并在 120 秒内返回预期版本。发布前还会检查标签是否仍指向构建时的提交。已有草稿、预发布版和已上传的完整更新 ZIP 会保留。仓库若启用了不可变发行版，请使用推送标签的方式。

A successful new Release includes four files. The EXE is for direct use and the update ZIP is for the in-app updater.

自动创建的正式发行版包含以下四个文件。用户首次下载可选 EXE，软件内更新使用完整 ZIP。

```text
PaddleOCR_PDF_to_MD_26.12.12.2.exe
PaddleOCR_PDF_to_MD_26.12.12.2.exe.sha256.txt
PaddleOCR_Update_26.12.12.2.zip
PaddleOCR_Update_26.12.12.2.zip.sha256.txt
```

### Build Requirements   打包要求

The packaging script additionally installs the pinned Nuitka compiler and its build helpers. Because the pinned Nuitka 2.7.12 supports Python 3.9–3.13, the build script selects the newest installed interpreter in that range instead of an unsupported Python 3.14 installation.  
打包脚本还会额外安装固定版本的 Nuitka 编译器及其构建依赖。由于固定的 Nuitka 2.7.12 支持 Python 3.9–3.13，构建脚本会选择该范围内已安装的最新解释器，而不会误用不受支持的 Python 3.14。

Microsoft Visual Studio Build Tools is not required. On the first build, Nuitka automatically downloads and caches its supported MinGW64 toolchain; therefore, the first build requires internet access and can take longer.  
无需安装 Microsoft Visual Studio Build Tools。首次打包时，Nuitka 会自动下载并缓存它所支持的 MinGW64 工具链，因此首次打包需要联网，耗时也会更长。

```text
Nuitka
ordered-set
```

### Build and Distribute the EXE   构建与分发 EXE

Keep the following files in the same folder.  
请将以下文件放在同一文件夹中。

```text
paddleocr_pdf_to_md_gui.py
literature_processing.py
literature_ui.py
workspace_ui.py
ui_i18n.py
ui_translations.py
prompt_templates.py
advanced_settings.py
task_runtime.py
responsive_ui.py
github_ui.py
model_budget.py
app_launcher.py
app_updater.py
update_cleanup.py
source_bootstrap.py
update_ui.py
make_update_package.py
update_helper.ps1
License
License.txt
requirements.txt
app_icon.ico
app_icon.png
build_paddleocr_pdf_to_md_EXE.bat
```

Double-click the following file.  
双击以下文件。

```text
build_paddleocr_pdf_to_md_EXE.bat
```

The script creates a virtual environment if needed.  
脚本会在需要时创建虚拟环境。

It installs the required packages.  
脚本会安装所需依赖。

It uses pinned Nuitka, the MinGW64 toolchain managed by Nuitka, and link-time optimization to compile the application into one uncompressed, windowed EXE. It automatically accepts Nuitka's toolchain download prompt, so a missing local C compiler no longer causes a fatal error. It does not use PyInstaller, UPX, or compressed payloads. The recipient needs only the resulting EXE.
脚本使用固定版本的 Nuitka、由 Nuitka 管理的 MinGW64 工具链和链接时优化，将程序编译为一个无压缩、无控制台窗口的 EXE。脚本会自动同意 Nuitka 的工具链下载提示，不会再因本机缺少 C 编译器而直接报 fatal error。它不使用 PyInstaller、UPX 或压缩载荷。接收者只需要最终 EXE。

The local build writes the EXE, its SHA-256 checksum and a complete update ZIP to one directory.

本地构建将 EXE、对应的 SHA-256 校验文件和完整更新 ZIP 写入同一目录。

```text
PaddleOCR_PDF_to_MD_EXE\PaddleOCR_PDF_to_MD_26.12.12.2.exe
PaddleOCR_PDF_to_MD_EXE\PaddleOCR_PDF_to_MD_26.12.12.2.exe.sha256.txt
PaddleOCR_PDF_to_MD_EXE\PaddleOCR_Update_26.12.12.2.zip
```

Double-clicking the BAT opens File Explorer after a successful build. For manual publishing, attach the complete update ZIP alongside the EXE and checksum so older clients can replace the executable.

双击 BAT 并成功构建后会打开资源管理器。若要手动发布，请同时上传 EXE、校验文件和完整更新 ZIP，方便支持完整更新的旧版客户端替换程序本体。

The generated EXE contains the Python runtime and bundled dependencies.
生成的 EXE 已包含 Python 运行环境和打包依赖。

End users normally do not need to install Python.  
最终用户通常无需另外安装 Python。

Internet access and credentials for the selected OCR or LLM service are still required. Updating the source version does not itself build or publish an EXE.  
仍须联网，并配置所选 OCR 或大模型服务的凭据；更新源码版本本身不代表 EXE 已经构建或发布。

---

<a id="troubleshooting"></a>

## 11. Troubleshooting   常见问题

### The BAT Window Reports a Dependency-Installation Error   BAT 显示依赖安装失败

Check the internet connection.  
检查网络连接。

Check the proxy configuration.  
检查代理设置。

Check the pip mirror or package-source configuration.  
检查 pip 镜像源或包源设置。

Check whether security software blocked Python or pip.  
检查安全软件是否拦截 Python 或 pip。

### The Model List Still Shows an Older Version  模型列表仍然显示旧版本

Confirm that the application title shows `26.12.12.2`.

确认程序标题中显示 `26.12.12.2`。

Check the folder from which you launched `paddleocr_pdf_to_md_gui.py` or the versioned EXE.  
检查你启动 `paddleocr_pdf_to_md_gui.py` 或带版本号 EXE 的所在文件夹。

An older BAT file may be launching a different copy.  
旧 BAT 可能正在启动其他目录中的旧副本。

### The API Key Check Fails   API Key 检测失败

Confirm that the token was copied completely.  
检查 Token 是否完整复制。

Check the network connection and proxy settings.  
检查网络连接和代理设置。

Confirm that the PaddleOCR API service is available to the account.  
确认当前账户具有 PaddleOCR API 使用权限。

Update the token and test again.  
更新 Token 后重新检测。

### A Job Appears Stuck   任务看起来卡住

Click **Query**.  
点击“查询”。

Review the page-progress indicator.  
查看页数进度。

Check the runtime log.  
查看运行日志。

Restarting the application may reuse the stored `jobId`.  
重启程序后，程序可能复用已保存的 `jobId`。

### OCR Finishes but No Markdown Appears   OCR 完成但没有生成 Markdown

Use the **Repair JSON** toolbar button.  
使用主界面的“修复 JSON”按钮。

Select the generated `.raw.json`, downloaded `.json`, or `.jsonl` file.  
选择生成的 `.raw.json`、下载的 `.json` 或 `.jsonl` 文件。

### A Large PDF Cannot Be Split   大 PDF 无法拆分

The PDF may be encrypted.  
PDF 可能已经加密。

The PDF may be damaged.  
PDF 文件可能已经损坏。

A single isolated page may still be too large.  
某一页单独拆出后可能仍然过大。

`pypdf` may be missing or outdated.  
`pypdf` 可能缺失或版本过旧。

Run the following command to update it.  
运行以下命令进行更新。

```bat
python -m pip install --upgrade pypdf
```

### The EXE Cannot Be Found   找不到生成的 EXE

Run the packaging BAT file again.  
重新运行打包 BAT 文件。

```text
build_paddleocr_pdf_to_md_EXE.bat
```

Then check the following path.  
随后检查以下路径。

```text
PaddleOCR_PDF_to_MD_EXE\PaddleOCR_PDF_to_MD_26.12.12.2.exe
```

You can also open the following text file.  
也可以打开以下文本文件。

```text
EXE位置.txt
```

### Bad Image / status 0xc0e90002   DLL 错误 / 状态 0xc0e90002

The release remains one independent EXE. The current one-file build uses a stable per-user cache under `%LOCALAPPDATA%\PaddleOCR\PDFToMarkdown\26.12.12.2` instead of a random `%TEMP%\onefile_*` directory. This avoids races with Temp cleanup and lets security software inspect the extracted runtime once rather than at every launch.

发布物仍然是一个独立 EXE。当前单文件构建使用 `%LOCALAPPDATA%\PaddleOCR\PDFToMarkdown\26.12.12.2` 下的固定用户缓存，不再使用随机 `%TEMP%\onefile_*` 目录。这样可避免与临时目录清理发生竞争，也无需安全软件在每次启动时重新检查运行组件。

If an older EXE reports this error, delete that old EXE and its old `%TEMP%\onefile_*` folder, rebuild with the current BAT, and send the newly generated EXE together with its SHA-256 record. The recipient should verify that the downloaded EXE hash matches before running it.
如果旧 EXE 出现此错误，请删除旧 EXE 及其旧 `%TEMP%\onefile_*` 目录，用当前 BAT 重新构建，并将新 EXE 与 SHA-256 记录一起发送。接收者运行前应确认下载所得 EXE 的哈希一致。

If the current build is interrupted during its first extraction, close the application, delete `%LOCALAPPDATA%\PaddleOCR\PDFToMarkdown\26.12.12.2`, and launch the same EXE again so it can recreate a clean cache. Do not disable antivirus protection or add an exclusion.

如果当前构建首次释放组件时被中断，请关闭程序，删除 `%LOCALAPPDATA%\PaddleOCR\PDFToMarkdown\26.12.12.2`，然后重新启动同一个 EXE，让它重建干净缓存。不要关闭杀毒保护，也不要添加排除项。

<a id="source-update-repair"></a>

### Source Updates Report an Invalid Path   源码更新提示“路径的形式不合法”

If the installation log reports an exception calling `Replace` with three arguments, the Windows helper has started but failed while replacing an existing `active-source.json` record. Windows PowerShell can convert its null backup argument to an empty string. Version **26.10.19.07** supplies a real, unique backup path to `File.Replace`, replacing the record and saving its previous bytes atomically. Startup failure restores that backup; first-time activation still uses `Move`. File hashes are computed with .NET SHA-256 without depending on PowerShell module autoloading. Exception details and the script location are recorded in the log.  
若安装日志出现“使用‘3’个参数调用‘Replace’时发生异常：路径的形式不合法”，说明助手已启动，但替换已有 `active-source.json` 时失败。Windows PowerShell 会将原来的空备份参数转换为空字符串。**26.10.19.07** 改用真实且独立的备份路径，让 `File.Replace` 原子替换并保存旧记录；启动失败时恢复备份，首次激活仍使用 `Move`。文件哈希改用 .NET SHA-256，避免依赖 PowerShell 模块自动加载；日志增加完整异常及脚本位置。

The old program still runs its old helper when importing a newer source ZIP. If it has this failure, use this one-time recovery before importing **26.10.19.07 or later**:  
旧程序导入新版源码 ZIP 时运行的仍是旧助手。已遇到此错误时，导入 **26.10.19.07 或更高版本** 前可进行以下一次性恢复：

1. Close all instances of the application. Open `%LOCALAPPDATA%\PaddleOCR\updates` in Explorer.  
   关闭所有程序窗口，在资源管理器打开 `%LOCALAPPDATA%\PaddleOCR\updates`。
2. If `active-source.json` exists, rename it to `active-source.before-repair.json`; add a timestamp if that backup name already exists. Keep the backup and the existing source folders.  
   如有 `active-source.json`，将其重命名为 `active-source.before-repair.json`；若备份名已存在，追加时间以免覆盖。保留备份及已有源码文件夹。
3. Start the EXE again to use its built-in version, then import the trusted newer ZIP. With no active record to replace, the old helper takes its first-install path; subsequent updates use the repaired helper.  
   重新启动 EXE，回到内置版本后导入可信的新版 ZIP。此时旧助手走首次安装路径，之后的更新使用修复后的助手。

Alternatively, replace the EXE with a newly built fixed version or install its full-program update ZIP. These steps preserve document folders and application configuration. The renamed record retains the prior source selection for recovery.  
也可手动换成重新构建的修复版 EXE，或使用其完整程序更新 ZIP。上述操作保留文献目录和应用配置；重命名的记录保留之前的源码选择，便于恢复。

### Antivirus Reports AndroidOS/Multiverze or Another Threat   杀毒软件报告 AndroidOS/Multiverze 或其他威胁

The Windows build produces `PaddleOCR_PDF_to_MD_26.12.12.2.exe` in Nuitka's uncompressed one-file mode.

Windows 构建使用 Nuitka 无压缩单文件模式，输出 `PaddleOCR_PDF_to_MD_26.12.12.2.exe`。

The build no longer waits for an antivirus alert and then deletes the EXE. Instead, Python modules are translated to C, compiled with Nuitka's managed MinGW64 toolchain, linked with LTO, and placed in an uncompressed one-file payload. This targets the packaging characteristics that caused the previous alert while preserving direct EXE distribution.
构建流程不再等杀毒软件告警后删除 EXE。Python 模块会转换为 C，使用 Nuitka 管理的 MinGW64 工具链编译，以 LTO 链接，并放入无压缩单文件载荷中。这样是在保留单 EXE 直接发布的同时，针对旧版告警涉及的打包特征进行处理。

No unsigned build system can guarantee acceptance by every antivirus engine because cloud reputation and heuristic definitions change independently of the source code. If Microsoft still classifies this clean Nuitka build as `AndroidOS/Multiverze`, submit that exact EXE to Microsoft Security Intelligence as an incorrectly detected file. Do not disable antivirus protection or tell recipients to add an exclusion.  
任何无签名构建方式都无法保证被每个杀毒引擎接受，因为云信誉和启发式规则会独立变化。如果 Microsoft 仍把这一份干净的 Nuitka 构建识别为 `AndroidOS/Multiverze`，请将准确的 EXE 提交给 Microsoft Security Intelligence 并选择“错误检测”。不要关闭杀毒保护，也不要让接收者添加排除项。

```powershell
Get-FileHash -Algorithm SHA256 .\PaddleOCR_PDF_to_MD_26.12.12.2.exe
Get-Content .\PaddleOCR_PDF_to_MD_26.12.12.2.exe.sha256.txt
```

### Why the Build Environment Is Recreated   为什么构建虚拟环境会被重建

The previous BAT checked `%ERRORLEVEL%` inside a parenthesized block. Windows `cmd.exe` expands `%ERRORLEVEL%` when parsing the whole block, so it could reuse the status from an earlier command and incorrectly conclude that a supported Python was unsupported. The build script now branches directly from the Python version-check command with `|| goto :rebuild_venv`, so a valid Python 3.9–3.13 environment is reused.

旧 BAT 在括号块内检查 `%ERRORLEVEL%`。Windows `cmd.exe` 会在解析整个括号块时提前展开该值，因此可能沿用之前命令的状态，误判现有 Python 不受支持。现在版本检测命令使用 `|| goto :rebuild_venv` 直接按自身退出码跳转，合法的 Python 3.9–3.13 虚拟环境会被正常复用。

**Build environment correction:** the build script now uses `.venv-nuitka-2.7.12`, separate from the launcher's `.venv`. The launcher may create `.venv` with Python 3.14, which is valid for running this application but unsupported by pinned Nuitka 2.7.12. Sharing that directory made the build legitimately replace it. In addition, the old quoted Python version expression contained CMD caret escapes (`^<`); those characters can reach Python literally and make the probe fail with a syntax error, producing the same misleading rebuild message. The new probe avoids CMD metacharacters entirely and prints the rejected interpreter version before a real rebuild.

**构建环境修正：**构建脚本现在使用独立的 `.venv-nuitka-2.7.12`，不再与启动器的 `.venv` 共用。启动器可能用 Python 3.14 创建 `.venv`；它可以正常运行本程序，但固定的 Nuitka 2.7.12 不支持它，所以共用环境时构建脚本确实会替换该环境。此外，旧版放在引号内的 Python 版本表达式含有 CMD 脱字符（`^<`），这些字符可能被原样交给 Python，导致检测语句发生语法错误，进而显示同一条误导性的重建提示。新检测不再包含 CMD 元字符，并会在确实需要重建前显示被拒绝的 Python 版本。

---

<a id="privacy"></a>

## 12. Privacy and Security   隐私与安全

Translation, review, proofreading, arbitration, formatting and formatting verification send relevant document text to the configured model providers and may each incur API charges. GitHub uploads publish Markdown to the selected repository. Translation reports may contain document excerpts and both candidate translations.  
翻译、核对、校对、裁决、整理及整理核验会向所选模型服务发送相应文献文本，并可能分别产生 API 费用。GitHub 上传会将 Markdown 提交到所选仓库；翻译报告可能包含文献片段及两份候选译文。

GitHub update checks/downloads contact the fixed public source repository and GitHub download hosts without sending document text or the upload Token. Manual document scans read the selected destination with its session Token.  
GitHub 更新检查／下载只访问固定公开源码仓库及 GitHub 下载地址，不发送文献内容或上传 Token；手动文档扫描则使用会话 Token 读取用户选定的目标仓库。

Model API Keys are stored in the same plaintext application configuration. The GitHub Token is session-only and is not saved there. Linux/macOS normally use `~/PaddleOCRBatchGUI/config.json`; the existing Windows path below is retained.  
模型 API Key 同样以明文保存在本机配置中；GitHub Token 仅在本次运行中使用，不写入该文件。Linux/macOS 默认配置路径为 `~/PaddleOCRBatchGUI/config.json`，Windows 继续沿用下方原有路径。

PDF files are uploaded to the PaddleOCR online API for processing.  
PDF 文件会被上传至 PaddleOCR 在线 API 处理。

Do not process confidential, restricted, personal, or regulated documents unless external API processing is permitted.  
对于涉密、受限、个人信息或受监管材料，请先确认相关规定允许使用外部 API。

The Access Token is stored locally in plain text.  
Access Token 会以明文形式保存在本地。

Its location is shown below.  
其保存位置如下。

```text
%APPDATA%\PaddleOCRBatchGUI\config.json
```

Protect this file.  
请妥善保护该文件。

Remove the saved token before sharing the computer, application folder, screenshots, or diagnostic packages.  
在共享电脑、程序目录、截图或诊断文件前，请先清除已保存 Token。

---

<a id="limitations"></a>

## 13. Known Limitations   已知限制

The application requires internet access.  
本程序必须联网使用。

Server-side availability, queue capacity, and model access are controlled by PaddleOCR.  
服务可用性、队列容量和模型权限由 PaddleOCR 服务端控制。

Stopping in the app leaves submitted PaddleOCR jobs running on the server.

停止本地任务后，已提交的 PaddleOCR 任务仍可在服务器上继续运行。

Automatic splitting is page-based.  
自动拆分以页面为基本单位。

An unusually large single page may still remain above the upload threshold.  
异常巨大的单页可能仍然无法降至上传限制以下。

Markdown quality depends on the selected model, document layout, image quality, language, and server output.  
Markdown 质量取决于所选模型、文档版式、图像质量、语言和服务端输出。

Language detection uses only the opening sample; model checks can miss errors, and chunked translation can affect cross-chunk context, tables, code, or references. Image attachments are not copied or uploaded. Keep important literature under human review.  
语言检测仅依据开头样本；模型检查可能漏检，分段翻译也可能影响跨段上下文、表格、代码或引用。程序不复制或上传图片附件，重要文献仍需人工复核。

---

<a id="development"></a>

## 14. Development and Tests   开发与测试

### Pull request checks   PR 检查

Open the **Checks** tab on a pull request to see the jobs for that commit. The [update checks](.github/workflows/update-checks.yml) run Windows PowerShell and Tk tests in `native-helper`, plus the full Linux suite and version checks in `linux-regression`. Changes to the Windows workflow, build or verification scripts, launcher, source loader, dependencies, update packager or version resource also trigger a [Windows build](.github/workflows/windows-release.yml). The build starts the packaged app and checks the version it reports. Download `windows-x64` from that run’s **Artifacts** section to try the build.

在 PR 的 **Checks** 页查看本次提交的检查结果。[更新检查工作流](.github/workflows/update-checks.yml) 的 `native-helper` 在 Windows 上测试 PowerShell 更新助手和 Tk 界面，`linux-regression` 运行 Linux 全套回归及版本检查。改动 Windows 发布工作流、构建或验证脚本、启动器、源码加载器、依赖、打包工具或版本资源时，还会触发 [Windows 试构建](.github/workflows/windows-release.yml)。它会启动打包后的程序，检查返回的版本号。可在这次运行的 **Artifacts** 区域下载 `windows-x64` 试用。

### Local tests   本地测试

Run the suite from the repository root. The Linux publishing tests use Bash, jq and PyYAML to simulate the GitHub CLI without changing any releases.

在仓库根目录运行测试。Linux 发布测试使用 Bash、jq 和 PyYAML 模拟 GitHub CLI，不会修改线上发行版。

```bash
python -m pip install -r requirements.txt pytest PyYAML
python -m pytest -v tests
```

The standard-library runner skips the standalone pytest functions in `test_build_script.py`.

也可使用标准库测试运行器。以下命令不会收集 `test_build_script.py` 中独立的 pytest 测试函数。

```bash
python -m unittest discover -s tests -v
```

GUI tests require a graphical display and explicitly skip when none is available. API tests use simulated responses rather than real model requests or GitHub uploads. Tests cover translation, arbitration, proofreading, output protection, OCR handoff, upload conditions, small-window layout, guided GitHub setup and read-only checks, adaptive bilingual labels, and release-version consistency. Windows EXE construction still requires a Windows build environment.
GUI 测试需要图形显示，无显示时会明确跳过。API 测试使用模拟响应，不调用真实模型或上传到真实 GitHub 仓库。测试覆盖翻译、裁决、校对、输出保护、OCR 衔接、上传条件、小窗口布局、GitHub 引导设置与只读检查、自适应双语标签和发布版本一致性；Windows EXE 构建仍须在 Windows 环境验证。

Headless Linux CI uses Xvfb and prints thread stacks every 60 seconds. Its test process has a six-minute limit; failures include the last test and stack in check annotations. Each Windows test group has a two-minute watchdog that records the stack and ends a stalled group; remaining groups still run and failures are reported together. Layout regressions explicitly exercise 96/100 DPI; unexpected dialogs fail immediately, and simulated running-task state is restored even after a failed assertion.  
Linux 无界面 CI 使用 Xvfb，每 60 秒输出线程栈，测试进程最多运行六分钟；失败时通过检查注释保留最后用例和线程栈。Windows 每组测试设有两分钟超时保护，停滞时保留线程栈并结束该组，其余组继续执行后统一报告失败。布局回归显式覆盖 96／100 DPI；未预期弹窗直接使布局用例失败，断言失败后也会恢复模拟任务状态。


Local-update tests also cover source ZIP validation without execution, dependency/module checks, corrupt packages, cancellation, startup records, source-module precedence, task guards and configuration preservation. Online-update tests cover pinned commits, release-package preference, HTTPS redirects, download fingerprints, size/version mismatch and cleanup; manual-upload tests cover role filtering, complete remote trees, legacy fingerprints, changed files, cancellation and compact bilingual layouts. Formatting tests cover single-pass generation, independent checks, protected blocks, content changes, shared connections, override/cancel, wheel events and conditional draft choices. To reproduce the opt-in native onefile probe, use an environment with Nuitka 2.7.12 and its build dependencies, then run:  
本地更新测试还覆盖不执行代码的源码 ZIP 校验、依赖／模块检查、损坏包、取消、启动记录、源码模块优先加载、任务保护与配置保留。联网更新测试还覆盖固定提交、发行包优先选择、HTTPS 重定向、下载指纹、大小／版本不一致与失败清理；手动补传覆盖原文／译文筛选、完整远端树、旧指纹、文件变化、取消及中英文小窗口。整理测试覆盖单次生成、独立核验、完整受保护块、内容变化、共用连接、覆盖／取消、滚轮事件及按稿件数量显示的问题选项。可在已安装 Nuitka 2.7.12 及其构建依赖的环境中，运行以下可选原生单文件验证：

```bash
python tests/verify_frozen_source.py
```

It builds a small probe and verifies built-in code, a source override, tamper rejection and fallback. It does not build the production GUI or test Windows file replacement/restart.  
该脚本编译小型测试程序，验证内置代码、源码覆盖、篡改拒绝及回退；不构建正式 GUI，也不代替 Windows 文件替换／重启验证。

Prompt tests cover saved overrides, runtime snapshots, request budgets and contradictory approvals with reported omissions. Job recovery tests cover all abnormal responses, cumulative retry limits, confirmed cache removal, cancellation and continuing the next document. Real Tk tests exercise the advanced/legal pages and clipboard copying for text, controls, tables, tabs, masked fields and all confirmation outcomes. The Windows workflow exercises native PowerShell handshake, source activation, successive updates, hash checks and startup rollback using a small Windows probe. It also runs cancellation/full-automation tests and real Tk heartbeat tests under slow scans, blocked update handoff and event floods. Linux runs the full suite with a virtual display. These tests do not replace production EXE validation on the user's machine.  
提示词测试覆盖保存、运行快照、请求预算及遗漏与“通过”标志矛盾的回复；任务恢复测试覆盖异常响应、累计次数上限、缓存确认删除、取消及继续下一文件。真实 Tk 测试验证高级／法律页，以及文本、控件、表格、页签、密码遮罩和各类确认结果的复制。Windows 工作流通过小型 Windows 探针执行真实 PowerShell 握手、源码激活、连续更新、哈希校验和启动回滚，并执行取消／全自动测试，以及慢扫描、阻塞更新交接和事件洪峰下的真实 Tk 心跳测试。Linux 使用虚拟显示执行完整回归；这些测试不替代用户机器上的正式 EXE 验证。

---

<a id="release-notes"></a>

## 15. Version 26.12.12.2 Changes   26.12.12.2 更新说明

The OCR and translation pages share **Stop**. During review or translation, it disconnects the active LLM request and skips the rest of the batch. DeepSeek's official API uses streaming. The provider determines when billing stops.

PDF OCR 与外文翻译页共用 **停止**。在核验或翻译阶段停止时，程序会断开当前 LLM 请求，保留已保存的文件，并跳过后续文件。DeepSeek 官方接口启用流式回复，实际停止计费的时间由服务商决定。

The app checks for a newer official GitHub Release at startup by default. The confirmation dialog shows both versions, GitHub release notes, and the release page. Choose **Yes** to download and verify the update, then choose **Install and restart** in the Windows EXE. Choose **No** or close the dialog to decide later.

程序默认在启动时检查 GitHub 正式发行版。发现新版时，确认弹窗显示当前版本、新版版本、GitHub 发布说明和发行页地址。选择 **是** 后下载并校验，再在 Windows EXE 中选择 **安装并重启**。选择 **否** 或关闭弹窗可稍后处理。

GitHub Actions can build and publish the Windows EXE and full update ZIP from a release tag. The updater tracks the installed EXE separately and offers the matching EXE if you already installed the same version from source.

GitHub Actions 可根据版本标签自动构建并发布 Windows EXE 和完整更新 ZIP。软件独立检测 EXE 版本，先更新源码的用户也可补装同一版本的 EXE。

Packaging changes now get a Windows trial build on the pull request. The workflow checks the EXE and update ZIP and verifies that the GUI starts before a maintainer publishes the release.

涉及打包的 PR 新增 Windows 试构建。工作流会校验 EXE 和完整更新 ZIP，并在正式发布前验证程序能否启动。

Version `26.12.12.2` identifies the application and launcher, Windows file and product metadata, and the build output and update ZIP filenames.

应用、启动器、Windows 文件和产品版本元数据、构建输出及更新 ZIP 文件名统一使用 `26.12.12.2`。

### Version 26.12.8.01   26.12.8.01 更新说明

Refresh the online document parsing catalog from the PDF OCR page. New configurations recommend PaddleOCR-VL-1.8 and follow newer versions as the list updates. Existing selections remain pinned.

PDF OCR 页面可刷新在线文档解析模型列表。新配置推荐 PaddleOCR-VL-1.8，刷新时可跟随新版本。已有配置保留所选型号。

### 26.10.31.01 Changes   26.10.31.01 更新说明

Restores the OCR upload batch identifier format from `26.10.20.01`, removing the added UUID and submission suffixes while retaining job recovery, cancellation and retry limits. This rollback is available for testing the reported HTTP 400 / code `10005`; a successful live upload still needs verification.

恢复 `26.10.20.01` 的 OCR 上传批次标识格式，移除后来添加的 UUID 和提交次数后缀，保留任务恢复、停止和重试上限。本次回退供 HTTP 400 / code `10005` 问题实测，仍需验证百度接口实际上传结果。

Updates application and launcher versions, build filenames, Windows version metadata and documentation to `26.10.31.01` so earlier versions can recognize this source update.

程序、启动器、构建文件名、Windows 版本元数据与文档同步更新为 `26.10.31.01`，便于旧版识别本次源码更新。

### Retained from 26.10.20.03   沿用 26.10.20.03 的改进

Strengthens translation and verification prompts against omissions and mistranslations. Adds 14 editable task prompts in **Preferences → Advanced**, saved overrides, default restoration, fixed output contracts and task-start snapshots. Contradictory approvals with listed defects remain pending.  
强化翻译与核验提示词，重点防止漏译和误译；**偏好设置 → 高级** 新增 14 项可编辑任务指令，支持保存、恢复默认、固定返回格式和运行快照；列出缺陷却声称通过的回复仍保持待处理。

Replaces special-case jobId recovery with bounded recovery for all abnormal query results: three retries of the same ID, verified local-cache deletion, then at most three resubmissions before skipping. Stop and normal pending/running states retain their intended behavior.  
jobId 异常恢复统一覆盖所有非正常查询结果：同一 ID 重试三次，确认删除旧缓存，再最多重新提交三次，仍失败跳过；保留停止及正常排队／处理状态语义。

Extends copying to controls, headings, tabs, tables and confirmation dialogs, with **Ctrl+Shift+C** for current-window text. Adds **Preferences → Legal notices** with the unchanged, selectable/copyable license, including compatibility assets for older source updaters.  
复制覆盖控件、标题、页签、表格和确认弹窗，支持 **Ctrl+Shift+C** 复制当前窗口文字；新增 **偏好设置 → 法律声明**，展示可选择／复制的原许可证，并兼容旧版源码更新器。

Reorders update interactions around source selection, preview, verification and installation, preserving a verified package through failed replacements. Audits all 18 Python modules and the update/build scripts: removes confirmed unused callbacks/imports and duplicate source parsing while preserving compatibility entry points, configuration fields and the activation/rollback protocol.  
更新交互按来源选择、预览、校验、安装排列，更换失败保留已有有效包。审计全部 18 个 Python 模块及更新／构建脚本，清理确认无用的回调／导入和重复源码语法解析，保留兼容入口、配置字段及激活／回滚协议。

Fixes pathological Markdown scans and repeated chunk-budget serialization; preserves complete fitting code fences, formulas and table endings. Avoids redundant form/table redraws, batches table clearing and copying, limits oversized message previews while keeping full copy, and releases obsolete localized-variable references. Keeps cancellation responsive even if response cleanup blocks, bounds update-download waits, continues after a scanned PDF disappears, and preserves output-only model limits across saved preferences.  
修复异常 Markdown 的长时间扫描和分段预算的重复序列化，保留能容纳的完整代码围栏、公式及表格末行；减少表单／表格重复绘制，分批清表和复制，超长弹窗有限预览但保留全文复制，及时释放已关闭界面的语言变量。连接清理阻塞不再卡住停止，更新下载等待有上限，扫描后 PDF 消失不再中断整批，单独返回的模型输出上限可随设置保存恢复。

### Retained from 26.10.20.02   沿用 26.10.20.02 的改进

Adds automatic background maintenance after a confirmed update: retain the active source, its immediate rollback source and one identifiable EXE backup, while reclaiming redundant downloaded ZIPs, extracted payloads and obsolete installations. Failed attempts retain bounded diagnostics. Maintenance processes bounded directory entries with a cooperative two-second budget between file operations; remaining work is left for a later startup. User-selected ZIPs, documents and settings are not cleanup targets; active installations and running instances are protected. The Nuitka runtime cache is preserved because older launchers cannot prove that another instance is no longer using it.  
新增启动确认后的后台自动清理：保留当前源码、紧邻的上一个回滚源码和一份可识别的 EXE 备份，回收重复下载 ZIP、解包载荷和失效安装；失败尝试限量保留诊断；维护限制目录扫描项数，并在文件操作之间按两秒协作预算让出，余项留待后续启动处理。用户选择的原始 ZIP、文献和配置不属于清理目标，正在安装及运行的实例受到保护。Nuitka 运行时缓存保留，避免误删旧启动器或正在启动的其他实例所需组件。

Reduces repeated scans when splitting long documents; preserves model output limits even when the API omits input limits. Makes folder scans and model requests cancellable, prevents duplicate model-list requests and stale responses, and bounds OCR rate-limit retries. Network responses are closed and failed document/report writes leave existing files intact.  
减少长文分段的重复扫描；接口仅返回输出上限时仍保留该限制。文件夹扫描和模型请求支持取消，阻止重复模型列表请求及过时结果回写，OCR 限流重试增加次数上限。及时关闭网络响应，文档／报告写入失败时保留既有文件并清除本轮半成品。

Copies retained full log messages while rendering only the bounded visible tail, saves settings atomically, blocks new work during update handoff, and moves update-package disposal off the GUI thread. GitHub upload waits for the complete scan table before enabling submission. Also includes the DPI log-height fix, fail-fast GUI regression isolation and the Windows process-exit race fix.  
复制日志使用保留的完整消息，界面仅重绘有界尾部；配置改为原子保存，更新交接期间阻止新任务，更新包删除移至后台。GitHub 补传列表完整显示后才允许提交。本版同时包含 DPI 日志高度修复、GUI 测试隔离与 Windows 进程退出竞态修复。

### Retained from 26.10.20.01   沿用 26.10.20.01 的功能

Adds a saved **Fully automatic (no manual decisions)** mode shared by OCR follow-up translation, translation checks and Markdown formatting. Models resolve findings and verify authorized translation corrections; remaining issues stay pending without blocking the batch on a dialog. Generation failures have bounded retries, and existing review/upload requirements remain in force.  
新增共用并保存的 **强制全自动（无需人工裁决）**，覆盖 OCR 后翻译、翻译检查与 Markdown 整理。疑点由模型处理，授权译文修订须核验；未解决问题保留待处理，不通过弹窗阻塞批次。生成失败有限重试，保留核验与上传要求。

Addresses UI stalls across scanning, manual word counts, logs, GitHub tables, queue consumers and update handoff. Adds cancellable LLM/status-query waits, close-time decision cancellation, bounded Windows icon messaging and regression tests that keep a Tk heartbeat running during slow work.  
处理扫描、手动字数检查、日志、GitHub 列表、队列和更新助手交接中的界面阻塞；增加 LLM／查询等待取消、关闭时释放裁决等待、Windows 图标消息超时，并用慢任务期间的 Tk 心跳回归验证响应。

### Retained from 26.10.19.07   沿用 26.10.19.07 的修复

Fixes repeated source updates failing with Windows PowerShell's invalid-path exception in `File.Replace`. A real backup path now enables atomic replacement and exact rollback, with unique backups for each installation attempt and fuller error diagnostics. Adds native Windows tests for first activation, successive updates, and failed-startup recovery, including Unicode and quoted paths.  
修复连续源码更新时 `File.Replace` 报“路径的形式不合法”：使用真实备份路径完成原子替换及精确回滚，每次安装使用独立备份，并补充异常诊断。新增首次激活、连续更新、启动失败恢复的原生 Windows 测试，包含中文和引号路径。

For an old helper already affected by this failure, see [the one-time recovery steps](#source-update-repair). Merely importing a newer source ZIP does not replace the old helper before installation.  
受影响的旧助手须先按[一次性恢复步骤](#source-update-repair)处理；仅导入新版源码 ZIP 不会在安装前替换旧助手。

### Retained from 26.10.19.06   沿用 26.10.19.06 的功能

Adds optional authorization for the decision model to revise translations. Automatically checked revisions are applied without another confirmation, including post-OCR translation; permission is off by default and reports retain the before/after audit. Unresolved revisions remain pending.  
增加裁决模型直接修订译文的可选授权，自动核验通过后无需再次确认即可采用，OCR 后自动翻译同样支持；默认不授权，报告保留修订前后记录，未解决问题仍待处理。

Adds **GitHub document uploads** as the third main entry, reusing the setup wizard, session token, content choice and upload checks. Scan/upload/stop actions stay visible with logs in compact windows; Ctrl+3 opens this entry.  
增加 **GitHub 文档上传** 第三主入口，复用设置向导、会话 Token、上传内容选择及上传核验。小窗口中扫描／上传／停止操作随日志保持可见，支持 Ctrl+3 切换。

Adds an opt-in startup update check with a saved **main / Release** channel. Checks run in a worker, report their result and leave downloading and installation to the user. Disabling the option cancels a pending automatic check, and existing staged packages remain selected.  
增加默认关闭的启动更新检查，允许保存 **main／Release** 渠道。后台检查并提示结果，下载和安装由用户决定；关闭时取消尚未完成的自动检查，保留已选更新包。

Bounds the log divider so enlarged logs cannot cover the document area. Forms reflow to viewport width, complete checkbox captions and action groups wrap, and narrow Preferences windows expose all sections through a selector. Chinese/English layouts, compact windows and large checkbox fonts are covered by regression tests.  
限制日志分隔条的拖动范围，防止日志增高后遮挡上方文档区域。表单随可用宽度重排，完整选项与按钮组换行，窄偏好设置窗口通过选择器访问所有分区；已增加中英文、小窗口及大字号复选框回归测试。

### Retained Improvements   沿用的改进

Fixes online source downloads by using GitHub’s official archive host directly. Main-channel checks can use GitHub’s public commit feed and pinned raw source when REST requests return HTTP 403/429. All existing version, dependency, integrity and startup checks remain in place.  
修复联网源码下载：直接使用 GitHub 官方源码下载地址，main 渠道遇到 REST API 403／429 时尝试公开提交订阅与固定提交的原始源码。保留版本、依赖、完整性及启动核验。

The Windows helper uses a UTF-16LE encoded PowerShell command, with an installation log created before launch and separate captured process output. Early exits, missing PowerShell and timeouts now leave readable diagnostics; failed startup keeps the running app and permits retry.  
Windows 更新助手改用 UTF-16LE 编码命令，启动前创建安装日志并单独保存进程输出。提前退出、找不到 PowerShell 或超时均保留可读诊断；启动失败时保持当前程序和更新包，允许重试。

Adds copy buttons for logs, update details and document previews, plus selectable error/information dialogs. Text controls, paths and status labels support right-click copying and Ctrl+C; adaptive labels copy their full text. Copy actions are available in Chinese and English.  
新增日志、更新信息和稿件预览复制按钮，报错／信息弹窗文字可选择复制；文本控件、路径与状态标签支持右键复制和 Ctrl+C，自适应标签复制完整文字。复制操作提供中英界面。

### Retained Features   保留的已有功能

Adds **Format MD**: one formatting pass followed by independent verification, separate model selection, token-budget chunking, protected source/output paths and `.formatting.json` reports. No second formatted candidate or automatic rewrite is generated. Originals and translations can both be formatted.  
增加 **MD 整理**：一次排版后独立核验，分别指定模型，按 token 预算分段，保护原文／已有输出并生成 `.formatting.json`。不生成第二候选整理稿，也不自动改写；原文和译文均可整理。

Adds an optional shared provider, Base URL and API key for all LLM tasks, keeping PaddleOCR separate and role-specific model selection available. Shared connection fields are grey and locked; the exact requested override prompt disables sharing only after confirmation. Closed dropdowns no longer change selections on mouse-wheel input.  
增加所有 LLM 任务共用服务商、Base URL 和 API Key 的可选设置，PaddleOCR 独立、各任务仍可分别选模型。共用连接控件置灰，使用指定的覆盖提示，确认后才解除共用；修复关闭下拉框被滚轮误切换的问题。

Unresolved translation/formatting issues show the source, available drafts and findings, with keep-first, discard-and-retry, and keep-second only when it exists. Kept disputed drafts stay pending; model arbitration still runs first when selected, and retries are explicit and scoped to the current chunk/file.  
翻译／整理疑点弹窗展示原文、已有稿件及问题，提供保留第一稿、删除并重试，以及仅在确有第二稿时显示保留第二稿；保留争议稿仍待处理。已选模型裁决时仍先裁决，重试只由用户触发并限定当前分段／文件。

Version `26.10.31.01` adapts sidebar width to navigation text and font metrics, recalculates it when the interface language changes, and switches to top navigation when width or height is limited. The original icon, shared background, visible tools and compact-window logs remain available.  
`26.10.31.01` 将侧栏改为按导航文字和字体尺寸计算宽度，切换界面语言后重新适配；宽度或高度不足时使用顶部导航，保留原图标、统一底色、直接显示的工具及小窗口日志。

GitHub uploads gain manual scanning, a reviewable missing-document list and selective upload. Choose original Markdown only, translations only, or both before uploading; the choice also filters automatic uploads. Existing remote files are skipped, review fingerprints are checked again before upload, and stale or failed reviews are blocked.  
GitHub 增加手动扫描、可查看的缺失文档列表与选中补传；上传前可选仅原文 Markdown、仅翻译稿或两者同时上传，自动上传也遵循选择。远端已有文件跳过，上传前再次核验指纹，过期或失败记录不能上传。

Updates support both local ZIPs and explicit GitHub checks/downloads, with official-release and main channels. The stable launcher, archive validation, saved configuration, installation confirmation and startup recovery are shared by both paths. Dependency changes still require a full EXE package; dependencies are never installed automatically, and background checks require the new opt-in setting.  
更新支持本地 ZIP 和主动 GitHub 联网检查／下载，提供正式发行版与 main 两个渠道；两条路径共用固定启动器、更新包校验、配置保存、安装确认和启动恢复机制。依赖改变仍需完整 EXE 包，不会自动安装依赖，后台检查须通过新增选项启用。

Display/build version and filenames use `26.10.31.01`; Windows numeric metadata use `26.10.31.1`. A native Nuitka onefile smoke program verified that local source modules can override compiled modules. Windows replacement/restart and the production EXE still require Windows validation; no new EXE is published by this change.  
显示／构建版本及文件名为 `26.10.31.01`，Windows 数字元数据为 `26.10.31.1`。已用真实 Nuitka 单文件测试程序验证本地源码能覆盖编译模块；Windows 替换／重启和正式 EXE 仍需在 Windows 验证，本次代码变更不代表新版 EXE 已发布。

---

<a id="license"></a>

## 16. License   许可证

![Source available · not OSI open source](docs/badges/source-available.svg)

Unless otherwise specified, the [CHNAQW Attribution and Noncommercial License v1.1](License) applies to the original software, source code, scripts, executables, documentation and other original materials the rights holder may license.  
除特定文件另有说明外，本仓库有权授权的原创软件、源代码、脚本、可执行文件、说明文档及其他原创材料均适用 [CHNAQW 署名非商业许可协议第 1.1 版](License)。

Under this license, eligible users may copy, redistribute, modify, and build upon the licensed materials for noncommercial purposes, provided that appropriate attribution is retained and any modifications are clearly indicated.  
根据本协议，符合条件的使用者可以出于非商业目的复制、传播、修改和演绎上述许可材料，但须保留适当署名，并明确说明是否进行了修改。

**[Anthropic and Claude exclusions](./NO-CLAUDE.md)** apply to every grant. Anthropic and other excluded parties receive no license. No user may use the work for training involving covered models or in ways that confer a material benefit on a covered entity or model, including in third-party and offline deployments.  
**[Anthropic 与 Claude 排除条款](./NO-CLAUDE.md)**适用于全部授权。Anthropic 等排除主体不获许可。任何人均不得将本作品用于涉及受限模型的训练，或以使受益主体或受限模型获得实际收益的方式使用本作品。第三方部署与离线部署同样适用。

### Snapshot   速览

| 项目 / Item | 内容 / Value |
| --- | --- |
| 自定义许可标识 / License identifier | `LicenseRef-CHNAQW-OCR-NC-1.1` |
| 许可性质 / License type | 代码公开软件，**非** OSI 认可的开源许可<br />Source-available software, **not** OSI-approved open source |
| 权利人 / Copyright holder | `CHNAQW` |
| 许可证全文 / Full legal text | [`License`](License)（兼容副本 / byte-identical copy: [`License.txt`](License.txt)） |
| 附加许可 / Additional permissions | 研究生学术活动、作者获酬的学术研究与出版<br />Graduate students’ academic activities and research or publications for which authors receive compensation |
| 商业授权 / Commercial licensing | 附加许可之外的商业用途须事先取得书面许可，排除条款仍适用<br />Commercial uses outside the additional permissions require prior written permission and remain subject to the exclusions |

### 许可卡片 / License card

| 使用情形 / Use | 适用条件 / Conditions |
| --- | --- |
| 非商业使用、修改与再分发<br />Noncommercial use, modification and redistribution | 保留著作权、许可证及署名声明，说明是否修改<br />Retain copyright, license and attribution notices and indicate whether you made changes |
| 研究生在学术会议、答辩等活动中使用或演示<br />Use or demonstrations by graduate students at conferences, thesis defences and similar events | 适用下文第 1 项附加许可<br />See additional permission 1 below |
| 作者获稿酬、版税等报酬的学术研究与出版<br />Academic research or publications for which authors receive honoraria, royalties or similar payments | 适用下文第 2 项附加许可<br />See additional permission 2 below |
| 引用源码、展示截图、介绍流程或展示结果<br />Code excerpts, screenshots, workflow descriptions and results | 附加许可涵盖上述学术活动合理所需的范围。第三方权利仍适用。<br />Covered to the extent reasonably necessary for those academic activities. Third-party rights still apply. |
| 出售、出租、有偿授权、商业托管、收费服务、整合进商业产品或服务、代表营利性主体使用<br />Sale, rental, paid licensing, commercial hosting, paid services, integration into commercial products or services, or use on behalf of a for-profit entity | 须事先取得著作权人的书面许可，且不得绕过 A 部分第 3 条<br />The Holder’s prior written permission is required and cannot override Part A, Section 3 |

> 本卡片仅概述符合条件的使用者在排除条款范围之外的权限。完整条款以 [`License`](License) 为准。  
> This card summarizes permitted uses for eligible recipients outside the exclusions. The full [`License`](License) governs.

### Additional Academic Permissions   学术用途附加许可

Under Part A, Section 2, the following academic uses are permitted even if commercial, subject to attribution and the exclusions in Sections 3–5.  
根据 A 部分第 2 条，以下学术用途即使具有商业性质亦获准，仍须履行署名义务并遵守第 3 至 5 条的排除规定。

1. Use, modification, demonstration, and presentation of the software and other licensed materials by graduate students in academic conferences, forums, workshops, seminars, thesis defenses, and similar academic activities.  
   研究生可以在学术会议、学术论坛、工作坊、研讨会、学位论文答辩及其他类似学术活动中使用、修改、演示和展示本软件及其他许可材料。

2. Use of the software and other licensed materials in academic research or academic publications for which an author receives royalties, honoraria, publication remuneration, or other comparable compensation.  
   使用者可以在学术研究或学术出版成果中使用本软件及其他许可材料，即使成果作者因此获得版税、稿酬、出版报酬或其他类似报酬。

These additional permissions include the reasonable reproduction of source-code excerpts, interface screenshots, workflow descriptions, and results generated with the software where necessary for the permitted academic activity.  
在上述获准的学术活动确有合理需要时，附加许可还包括引用适量源代码、展示程序界面截图、说明程序工作流程，以及展示使用本软件生成结果的权利。

The above additional permissions do **not** authorize the sale, rental, paid licensing, commercial hosting, provision of the software as a paid service, incorporation of the software into a commercial product or service, or use of the software on behalf of a for-profit entity.  
上述附加许可**不包括**出售、出租、有偿授权、商业托管、将本软件作为收费服务提供、将本软件整合进商业产品或商业服务，或者代表营利性主体使用本软件。

These uses require prior written permission. A separate permission letter cannot override Part A, Section 3.  
实施上述行为应事先取得许可人的书面许可。单独的授权函不能解除 A 部分第 3 条规定的限制。

### Attribution and Modification Notices  署名与修改声明

Attribution remains required for all permitted uses.  
所有获准使用情形均须履行署名义务。

Users who copy, modify, redistribute, demonstrate, present, or describe the licensed materials must retain the copyright, license, and attribution notices contained in this repository.  
复制、修改、再分发、演示、展示或介绍许可材料时，使用者应保留本仓库中已有的著作权、许可证和署名声明。

Users must clearly indicate whether modifications have been made.  
使用者还应明确说明是否对许可材料进行了修改。

**署名示例 / Example attribution**

> Based on *Literature Processing Software / 文献处理软件* by [CHNAQW](https://github.com/CHNAQW/paddleocr_usage), licensed under [CHNAQW Attribution and Noncommercial License v1.1](License).
>
> 基于 [CHNAQW](https://github.com/CHNAQW/paddleocr_usage) 的《文献处理软件》，依 [CHNAQW 署名非商业许可协议第 1.1 版](License) 许可使用。

请按实际情况补充“已作修改”或“未作修改”。以上措辞仅供参考。

Add “Changes were made” or “No changes were made” as appropriate. The wording is illustrative.

### Software Distribution Notice  软件分发说明

This project is **source-available software** and is not distributed under an open-source license approved by the Open Source Initiative (**OSI**).  
本项目属于**代码公开软件**，并非依据开放源代码促进会（**OSI**）认可的开源许可证进行分发。

Distribution of a compiled executable does not alter, replace, or supersede the licenses applicable to Python, third-party libraries, runtimes, APIs, models, fonts, icons, or other bundled third-party components.  
分发编译后的可执行文件，不会改变、取代或覆盖 Python、第三方程序库、运行环境、API、模型、字体、图标及其他随附第三方组件各自适用的许可证。

Unless otherwise agreed in writing, this license does not require users who modify the software to publish, disclose, or provide the corresponding modified source code.  
除非另有书面约定，本许可证不要求修改本软件的使用者公开、披露或提供相应的修改后源代码。

However, users who redistribute a modified version must retain the applicable copyright, license, and attribution notices and must clearly indicate that modifications have been made.  
但是，使用者再分发修改后的版本时，仍须保留适用的著作权、许可证及署名声明，并明确说明该版本已经过修改。

### Third-Party Components   第三方组件

This license applies only to original materials for which the repository owner holds the relevant rights.  
本许可证仅适用于仓库权利人享有相应权利的原创材料。

Third-party libraries, runtimes, APIs, models, icons, fonts, and other third-party components remain subject to their respective licenses and terms.  
第三方程序库、运行环境、API、模型、图标、字体及其他第三方组件，分别适用其各自的许可证和服务条款。

Where this license conflicts with a third-party license or service term, the third-party license or service term governs the relevant component.  
本许可证与第三方许可证或服务条款存在冲突时，就相应第三方组件而言，以第三方许可证或服务条款为准。

### Input Documents and OCR Outputs   输入文档与 OCR 输出

This license does not grant any rights in PDF files, images, datasets, articles, books, or other materials supplied by users or third parties.  
本许可证不对用户或第三方提供的 PDF、图片、数据集、论文、图书及其他材料授予任何权利。

OCR output generated from such materials remains subject to the rights and restrictions applicable to the original materials.  
基于上述材料生成的 OCR 结果，仍受原始材料所涉及的权利和限制约束。

Users are responsible for ensuring that they have the authority to upload, process, reproduce, modify, publish, or distribute their input documents and OCR outputs.  
用户应自行确认其有权上传、处理、复制、修改、发表或传播输入文档及相应 OCR 输出。

### Disclaimer   免责声明

The licensed materials are provided “as is”, without warranties of any kind.  
本许可材料均按“现状”提供，不作任何形式的保证。

To the maximum extent permitted by applicable law, the Licensor shall not be liable for any loss, data loss, service interruption, API charge, or other liability arising from the use of the licensed materials.  
在适用法律允许的最大范围内，许可人不对因使用许可材料而产生的任何损失、数据丢失、服务中断、API 费用或其他责任承担赔偿责任。

For licensing inquiries, open an [Issue](https://github.com/CHNAQW/paddleocr_usage/issues/new) with a nonsensitive summary only and request a private follow-up.  
许可咨询可通过 [Issue](https://github.com/CHNAQW/paddleocr_usage/issues/new) 请求私下联系。请勿在公开页面提交敏感信息。

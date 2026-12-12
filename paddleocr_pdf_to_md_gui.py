# -*- coding: utf-8 -*-
"""
PaddleOCR PDF -> Markdown 批处理图形化工具

本版要点：
1. 使用 PaddleOCR official API 异步任务接口（仅需 requests，不再依赖本地 paddleocr 包）：提交任务 -> 保存 jobId -> 轮询进度 -> 下载 Markdown。
2. 支持单个 PDF 内部页数进度：已解析页数 / 总页数。
3. 遇到“任务提交队列已满，请稍后重试”（错误码 10010）会自动等待并重新提交。
4. 提供“检测 API Key 是否有效”按钮。
5. 提供“手动查询当前结果”按钮，可打断轮询等待并立即查询一次。
6. 正确解析异步接口 jsonUrl 返回的 JSONL，并从 layoutParsingResults[*].markdown.text 提取 Markdown。
7. 新增“修复JSON为MD”功能，可把已有 .json/.jsonl/.raw.json 修复成可直接使用的 .md。
8. 超过 50MB 的 PDF 自动按页拆分，逐段 OCR 后合并为一个 .md 和一个 .json。
9. Access Token / API Key 保存到用户目录配置文件，不需要每次输入。
10. 可刷新在线文档解析模型目录，并跟随最新推荐或手动选择模型。
11. 图形界面随窗口大小自适应。
12. 文件总进度实时显示文件总数、当前序号和整体百分比；大文件额外显示分段进度。
13. 内置统一应用图标，覆盖 EXE 文件、程序窗口、任务栏及 Alt+Tab 图标。
14. 通过 Win32 窗口类图标与 WM_SETICON 强制设置标题栏图标。
15. 在程序内容区左上角显示应用图标，避免系统标题栏隐藏图标时完全不可见。
16. 移除字体、图标及脚本位置相关运行日志和脚本位置按钮。
"""

from __future__ import annotations

import hashlib
import json
import os
import queue
import re
import shutil
import sys
import tempfile
import threading
import time
import traceback
from task_runtime import drain_events, cancellable_call

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable, Optional

from workspace_ui import WorkspaceLayout, configure_workspace_theme
from literature_processing import ProcessingCancelled, review_text_sha256
from model_budget import ModelCatalog
from prompt_templates import resolve_prompt

import tkinter as tk
from tkinter import font as tkfont, ttk
from ui_i18n import LocalizedVar, filedialog, join_text, language, messagebox, set_language, simpledialog, tr

try:
    import requests
except Exception:  # pragma: no cover - 运行时给用户明确提示
    requests = None  # type: ignore

try:
    from pypdf import PdfReader, PdfWriter
except Exception:  # pragma: no cover - 运行时给用户明确提示
    PdfReader = None  # type: ignore
    PdfWriter = None  # type: ignore

APP_NAME = "文献处理软件"
APP_VERSION = "26.12.12.2"
CONFIG_DIR = Path(os.environ.get("APPDATA", str(Path.home()))) / "PaddleOCRBatchGUI"
CONFIG_PATH = CONFIG_DIR / "config.json"
LOG_FILE_NAME = "paddleocr_batch_log.txt"
MAX_LOCAL_UPLOAD_MB = 50.0
SPLIT_TARGET_MB = 45.0
MAX_PAGES_PER_SPLIT = 900
DEFAULT_BASE_URL = "https://paddleocr.aistudio-app.com"
JOB_PATH = "/api/v2/ocr/jobs"
DEFAULT_POLL_INTERVAL = 3.0
QUEUE_FULL_RETRY_SECONDS = 20.0
QUEUE_FULL_MAX_ATTEMPTS = 3
RATE_LIMIT_RETRY_SECONDS = 20.0
RATE_LIMIT_MAX_ATTEMPTS = 3
JOB_QUERY_MAX_RETRIES = 3
JOB_MAX_RESUBMISSIONS = 3
REQUEST_TIMEOUT_SECONDS = 300.0
TOKEN_CHECK_TIMEOUT_SECONDS = 20.0
DEFAULT_LLM_BASE_URL = "https://api.deepseek.com/v1"
LLM_REVIEW_CHUNK_CHARS = 50000
MIN_WORDS_OR_CJK_PER_PAGE = 150
MAX_OCR_QUALITY_ATTEMPTS = 3
OCR_QUALITY_WARNING = "请核验原件字数，PaddleOCR返回结果可能存在问题。"

OCR_API_DOC = "https://ai.baidu.com/ai-doc/AISTUDIO/fml7mozw5"
DIFY_OCR_DOC = "https://raw.githubusercontent.com/langgenius/dify-official-plugins/main/tools/paddleocr/README.md"
DOCUMENT_MODEL_ID = re.compile(
    r"(?<![A-Za-z0-9_.-])(?:PaddleOCR-VL(?:-[0-9]+(?:\.[0-9]+)*)?|PP-StructureV[0-9]+(?:\.[0-9]+)*)"
    r"(?![A-Za-z0-9_-]|\.[0-9])"
)
DEFAULT_MODEL = "PaddleOCR-VL-1.8"
MODEL_CHOICES = [
    DEFAULT_MODEL,
    "PaddleOCR-VL-1.6",
    "PaddleOCR-VL-1.5",
    "PaddleOCR-VL",
    "PP-StructureV3",
]


APP_ICON_PNG_NAME = "app_icon.png"
APP_ICON_ICO_NAME = "app_icon.ico"
WINDOWS_APP_USER_MODEL_ID = "PaddleOCR.PDFToMarkdown.GUI"

DESIGN_COLORS = {
    "log_timestamp": "#7c8aa5",
    "log_info": "#bfdbfe",
    "log_success": "#86efac",
    "log_warning": "#fde68a",
    "log_error": "#fca5a5",
}


def configure_design_language(root: tk.Tk) -> None:
    """Apply the shared desktop theme before building the workspace."""
    configure_workspace_theme(root)


def resource_path(relative_name: str) -> Path:
    """Return a bundled-resource path in source and frozen EXE modes."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(getattr(sys, "_MEIPASS")) / relative_name
    return Path(__file__).resolve().parent / relative_name


def _collect_windows_process_handles(root: tk.Tk) -> list[int]:
    """Collect Tk wrapper HWNDs and all top-level HWNDs owned by this process."""
    if not sys.platform.startswith("win"):
        return []

    try:
        import ctypes
        from ctypes import wintypes

        user32 = ctypes.windll.user32
        kernel32 = ctypes.windll.kernel32

        GA_ROOT = 2
        GA_ROOTOWNER = 3

        handles: set[int] = set()

        root.update_idletasks()
        client_hwnd = int(root.winfo_id())
        if client_hwnd:
            handles.add(client_hwnd)

            get_parent = user32.GetParent
            get_parent.argtypes = [wintypes.HWND]
            get_parent.restype = wintypes.HWND
            parent = get_parent(client_hwnd)
            if parent:
                handles.add(int(parent))

            get_ancestor = user32.GetAncestor
            get_ancestor.argtypes = [wintypes.HWND, wintypes.UINT]
            get_ancestor.restype = wintypes.HWND

            for flag in (GA_ROOT, GA_ROOTOWNER):
                ancestor = get_ancestor(client_hwnd, flag)
                if ancestor:
                    handles.add(int(ancestor))

        current_pid = int(kernel32.GetCurrentProcessId())

        EnumWindowsProc = ctypes.WINFUNCTYPE(
            wintypes.BOOL, wintypes.HWND, wintypes.LPARAM
        )

        get_window_pid = user32.GetWindowThreadProcessId
        get_window_pid.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
        get_window_pid.restype = wintypes.DWORD

        @EnumWindowsProc
        def enum_callback(hwnd, _lparam):
            pid = wintypes.DWORD()
            get_window_pid(hwnd, ctypes.byref(pid))
            if int(pid.value) == current_pid:
                handles.add(int(hwnd))
            return True

        user32.EnumWindows(enum_callback, 0)
        setattr(root, "_enum_windows_callback", enum_callback)

        return [handle for handle in handles if handle]
    except Exception:
        return []


def _set_windows_native_icons(root: tk.Tk, ico_path: Path) -> str:
    """
    Force the icon into the native Windows title bar.

    This applies WM_SETICON to every HWND owned by the current process and also
    updates the window-class HICON/HICONSM values. The latter is important for
    Tk/PyInstaller combinations where setting only the Tk icon is insufficient.
    """
    if not sys.platform.startswith("win") or not ico_path.exists():
        return ""

    try:
        import ctypes
        from ctypes import wintypes

        user32 = ctypes.windll.user32

        IMAGE_ICON = 1
        LR_LOADFROMFILE = 0x0010
        WM_SETICON = 0x0080
        ICON_SMALL = 0
        ICON_BIG = 1
        GCLP_HICON = -14
        GCLP_HICONSM = -34

        load_image = user32.LoadImageW
        load_image.argtypes = [
            wintypes.HINSTANCE,
            wintypes.LPCWSTR,
            wintypes.UINT,
            ctypes.c_int,
            ctypes.c_int,
            wintypes.UINT,
        ]
        load_image.restype = wintypes.HANDLE

        send_timeout = user32.SendMessageTimeoutW
        send_timeout.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM,
                                 wintypes.UINT, wintypes.UINT, ctypes.POINTER(ctypes.c_size_t)]
        send_timeout.restype = wintypes.LPARAM
        def send_message(hwnd, message, wparam, lparam):
            result = ctypes.c_size_t()
            # Do not wait indefinitely for another window thread to process its icon.
            return send_timeout(hwnd, message, wparam, lparam, 0x0002, 200, ctypes.byref(result))

        if hasattr(user32, "SetClassLongPtrW"):
            set_class_icon = user32.SetClassLongPtrW
            set_class_icon.argtypes = [
                wintypes.HWND,
                ctypes.c_int,
                ctypes.c_void_p,
            ]
            set_class_icon.restype = ctypes.c_void_p
        else:
            set_class_icon = user32.SetClassLongW
            set_class_icon.argtypes = [
                wintypes.HWND,
                ctypes.c_int,
                wintypes.LONG,
            ]
            set_class_icon.restype = wintypes.DWORD

        large_icon = load_image(
            None, str(ico_path), IMAGE_ICON, 32, 32, LR_LOADFROMFILE
        )
        small_icon = load_image(
            None, str(ico_path), IMAGE_ICON, 16, 16, LR_LOADFROMFILE
        )

        handles = _collect_windows_process_handles(root)
        applied = 0

        for raw_hwnd in handles:
            hwnd = wintypes.HWND(raw_hwnd)

            if large_icon:
                send_message(
                    hwnd, WM_SETICON, ICON_BIG, int(large_icon)
                )
                try:
                    set_class_icon(
                        hwnd, GCLP_HICON, ctypes.c_void_p(int(large_icon))
                    )
                except Exception:
                    pass
                applied += 1

            if small_icon:
                send_message(
                    hwnd, WM_SETICON, ICON_SMALL, int(small_icon)
                )
                try:
                    set_class_icon(
                        hwnd, GCLP_HICONSM, ctypes.c_void_p(int(small_icon))
                    )
                except Exception:
                    pass
                applied += 1

        setattr(root, "_native_large_icon_handle", large_icon)
        setattr(root, "_native_small_icon_handle", small_icon)

        return "Windows 原生图标" if applied else ""
    except Exception:
        return ""


def apply_application_icon(root: tk.Tk) -> str:
    """Apply the bundled icon to Tk and the Windows native window class."""
    icon_png_path = resource_path(APP_ICON_PNG_NAME)
    icon_ico_path = resource_path(APP_ICON_ICO_NAME)
    applied: list[str] = []

    if icon_png_path.exists():
        try:
            icon_photo = tk.PhotoImage(file=str(icon_png_path))
            root.iconphoto(True, icon_photo)
            setattr(root, "_application_icon_photo", icon_photo)
            applied.append("Tk PNG")
        except Exception:
            pass

    if sys.platform.startswith("win") and icon_ico_path.exists():
        try:
            root.iconbitmap(default=str(icon_ico_path))
            applied.append("Tk ICO")
        except Exception:
            try:
                root.wm_iconbitmap(str(icon_ico_path))
                applied.append("Tk ICO")
            except Exception:
                pass

    def refresh_native_icon(_event=None) -> None:
        result = _set_windows_native_icons(root, icon_ico_path)
        if result:
            setattr(root, "_native_icon_refresh_result", result)

    refresh_native_icon()

    if sys.platform.startswith("win"):
        root.bind("<Map>", refresh_native_icon, add="+")
        root.bind("<FocusIn>", refresh_native_icon, add="+")
        for delay in (0, 100, 300, 800, 1500, 3000):
            root.after(delay, refresh_native_icon)

    if applied:
        return "、".join(dict.fromkeys(applied))
    return ""


def choose_cjk_font_family(root: tk.Tk) -> str:
    """Choose an installed font with reliable CJK coverage for the current OS."""
    try:
        installed = {name.lower(): name for name in tkfont.families(root)}
    except Exception:
        installed = {}

    if sys.platform.startswith("win"):
        candidates = [
            "Microsoft YaHei UI",
            "Microsoft YaHei",
            "SimHei",
            "SimSun",
            "Arial Unicode MS",
        ]
    elif sys.platform == "darwin":
        candidates = [
            "PingFang SC",
            "Hiragino Sans GB",
            "Heiti SC",
            "Songti SC",
            "Arial Unicode MS",
        ]
    else:
        candidates = [
            "Noto Sans CJK SC",
            "Noto Sans CJK TC",
            "Source Han Sans SC",
            "WenQuanYi Micro Hei",
            "WenQuanYi Zen Hei",
            "Droid Sans Fallback",
            "DejaVu Sans",
        ]

    for candidate in candidates:
        actual = installed.get(candidate.lower())
        if actual:
            return actual

    try:
        return str(tkfont.nametofont("TkDefaultFont", root=root).cget("family"))
    except Exception:
        return "TkDefaultFont"


def configure_unicode_ui_fonts(root: tk.Tk) -> str:
    """Apply a Unicode-capable font to Tk and ttk widgets to prevent CJK garbling."""
    family = choose_cjk_font_family(root)

    named_font_sizes = {
        "TkDefaultFont": 10,
        "TkTextFont": 10,
        "TkFixedFont": 10,
        "TkMenuFont": 10,
        "TkHeadingFont": 10,
        "TkCaptionFont": 10,
        "TkSmallCaptionFont": 9,
        "TkIconFont": 10,
        "TkTooltipFont": 9,
    }
    for font_name, size in named_font_sizes.items():
        try:
            named = tkfont.nametofont(font_name, root=root)
            named.configure(family=family, size=size)
        except Exception:
            pass

    try:
        root.option_add("*Font", "TkDefaultFont")
        root.option_add("*Text.Font", "TkTextFont")
        root.option_add("*Menu.Font", "TkMenuFont")
        root.option_add("*Listbox.Font", "TkTextFont")
    except Exception:
        pass

    try:
        style = ttk.Style(root)
        style.configure(".", font=(family, 10))
        style.configure("TLabelframe.Label", font=(family, 10, "bold"))
        style.configure("TButton", font=(family, 10))
        style.configure("TCheckbutton", font=(family, 10))
        style.configure("TCombobox", font=(family, 10))
    except Exception:
        pass

    return family


@dataclass
class AppConfig:
    token: str = ""
    input_dir: str = ""
    output_dir: str = ""
    model: str = DEFAULT_MODEL
    recursive: bool = True
    preserve_subfolders: bool = True
    overwrite: bool = False
    request_timeout: float = REQUEST_TIMEOUT_SECONDS
    poll_timeout: float = 3600.0
    poll_interval: float = DEFAULT_POLL_INTERVAL
    base_url: str = DEFAULT_BASE_URL
    llm_review_enabled: bool = False
    llm_base_url: str = DEFAULT_LLM_BASE_URL
    llm_api_key: str = ""
    llm_model: str = ""
    literature: dict[str, Any] = field(default_factory=dict)
    ui_language: str = "zh"
    ocr_models: list[str] = field(default_factory=lambda: list(MODEL_CHOICES))
    follow_latest_ocr_model: bool = True


class PaddleOCRAPIError(RuntimeError):
    def __init__(self, message: str, code: Optional[int] = None, payload: Optional[dict[str, Any]] = None):
        super().__init__(message)
        self.code = code
        self.payload = payload or {}


class StopRequested(RuntimeError):
    pass


class QueueFullSkipped(RuntimeError):
    pass


class JobRecoverySkipped(RuntimeError):
    """The current file exhausted its bounded job recovery budget."""
    pass


@dataclass
class SplitPdfPart:
    path: Path
    part_index: int
    page_start: int
    page_end: int
    size_mb: float

    @property
    def page_count(self) -> int:
        return self.page_end - self.page_start + 1


def require_pypdf() -> None:
    if PdfReader is None or PdfWriter is None:
        raise RuntimeError(
            tr('检测到超过 50MB 的 PDF，但当前环境缺少 pypdf，无法自动拆分。请运行：python -m pip install --upgrade pypdf')
        )


def _write_pdf_page_range(reader: Any, start_index: int, end_index: int, output_path: Path) -> float:
    """写出 [start_index, end_index) 页，并返回文件大小（MB）。"""
    writer = PdfWriter()
    for page_index in range(start_index, end_index):
        writer.add_page(reader.pages[page_index])
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("wb") as f:
        writer.write(f)
    return get_file_size_mb(output_path)


def _split_range_to_limit(
    reader: Any,
    start_index: int,
    end_index: int,
    work_dir: Path,
    source_stem: str,
    target_mb: float,
    max_pages: int,
    output_ranges: list[tuple[int, int, Path, float]],
) -> None:
    """递归把页区间切到目标大小和页数限制以内，保持原始页序。"""
    page_count = end_index - start_index
    probe_path = work_dir / f"probe_{start_index + 1:06d}_{end_index:06d}.pdf"
    size_mb = _write_pdf_page_range(reader, start_index, end_index, probe_path)

    if size_mb <= target_mb and page_count <= max_pages:
        output_ranges.append((start_index, end_index, probe_path, size_mb))
        return

    try:
        probe_path.unlink()
    except Exception:
        pass

    if page_count <= 1:
        raise RuntimeError(
            tr('原 PDF 第 {arg0} 页单独拆分后仍有 {arg1:.2f}MB，超过单次上传安全目标 {arg2:.0f}MB，无法自动拆分。', arg0=start_index + 1, arg1=size_mb, arg2=target_mb)
        )

    mid = start_index + page_count // 2
    _split_range_to_limit(
        reader, start_index, mid, work_dir, source_stem, target_mb, max_pages, output_ranges
    )
    _split_range_to_limit(
        reader, mid, end_index, work_dir, source_stem, target_mb, max_pages, output_ranges
    )


def split_pdf_for_upload(
    pdf_path: Path,
    output_root: Path,
    log_callback,
    target_mb: float = SPLIT_TARGET_MB,
) -> tuple[list[SplitPdfPart], Path, int]:
    """把超限 PDF 自动拆成可上传的分段；中断后可复用现有拆分结果。"""
    require_pypdf()
    source_key = file_identity_key(pdf_path)
    work_dir = output_root / "_paddleocr_split_work" / f"{safe_filename(pdf_path.stem)}_{source_key}"
    manifest_path = work_dir / "manifest.json"

    if manifest_path.exists():
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            parts: list[SplitPdfPart] = []
            for item in manifest.get("parts", []):
                part_path = work_dir / str(item["filename"])
                if not part_path.exists():
                    raise FileNotFoundError(part_path)
                parts.append(
                    SplitPdfPart(
                        path=part_path,
                        part_index=int(item["partIndex"]),
                        page_start=int(item["pageStart"]),
                        page_end=int(item["pageEnd"]),
                        size_mb=float(item["sizeMB"]),
                    )
                )
            if parts:
                total_pages = int(manifest.get("totalPages") or parts[-1].page_end)
                log_callback(tr('复用既有拆分结果：共 {arg0} 段，{arg1} 页。', arg0=len(parts), arg1=total_pages))
                return parts, work_dir, total_pages
        except Exception:
            shutil.rmtree(work_dir, ignore_errors=True)

    work_dir.mkdir(parents=True, exist_ok=True)
    try:
        reader = PdfReader(str(pdf_path))
    except Exception as e:
        raise RuntimeError(tr('无法读取待拆分 PDF：{arg0}\n{arg1}', arg0=pdf_path, arg1=e)) from e

    if getattr(reader, "is_encrypted", False):
        try:
            reader.decrypt("")
        except Exception as e:
            raise RuntimeError(tr('PDF 已加密，无法自动拆分：{arg0}', arg0=pdf_path.name)) from e

    total_pages = len(reader.pages)
    if total_pages <= 0:
        raise RuntimeError(tr('PDF 没有可拆分页面：{arg0}', arg0=pdf_path.name))

    source_size_mb = get_file_size_mb(pdf_path)
    estimated_pages = max(1, min(MAX_PAGES_PER_SPLIT, int(total_pages * target_mb / max(source_size_mb, 0.01))))
    ranges: list[tuple[int, int, Path, float]] = []
    start = 0
    while start < total_pages:
        end = min(total_pages, start + estimated_pages)
        _split_range_to_limit(
            reader, start, end, work_dir, pdf_path.stem, target_mb, MAX_PAGES_PER_SPLIT, ranges
        )
        start = end

    parts: list[SplitPdfPart] = []
    for index, (start_index, end_index, probe_path, size_mb) in enumerate(ranges, start=1):
        final_name = f"{safe_filename(pdf_path.stem)}__part_{index:03d}__p{start_index + 1}-{end_index}.pdf"
        final_path = work_dir / final_name
        if final_path.exists():
            final_path.unlink()
        probe_path.replace(final_path)
        parts.append(
            SplitPdfPart(
                path=final_path,
                part_index=index,
                page_start=start_index + 1,
                page_end=end_index,
                size_mb=size_mb,
            )
        )

    manifest = {
        "sourcePdf": str(pdf_path),
        "sourceSizeMB": source_size_mb,
        "sourceIdentity": source_key,
        "totalPages": total_pages,
        "targetPartMB": target_mb,
        "createdAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "parts": [
            {
                "partIndex": part.part_index,
                "filename": part.path.name,
                "pageStart": part.page_start,
                "pageEnd": part.page_end,
                "sizeMB": round(part.size_mb, 4),
            }
            for part in parts
        ],
    }
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    log_callback(
        tr('自动拆分完成：{arg0}（{arg1:.2f}MB，{arg2} 页） -> {arg3} 段，每段不超过约 {arg4:.0f}MB。', arg0=pdf_path.name, arg1=source_size_mb, arg2=total_pages, arg3=len(parts), arg4=target_mb)
    )
    return parts, work_dir, total_pages


def _compact_part_raw_data(raw_data: dict[str, Any]) -> dict[str, Any]:
    """合并 JSON 时移除可由 parsed 结果替代的重复大文本，控制最终文件体积。"""
    compact = dict(raw_data)
    if compact.get("resultJsonParsed") is not None:
        compact.pop("resultJsonText", None)
    return compact


def process_split_pdf_async(
    pdf_path: Path,
    output_md_path: Path,
    output_root: Path,
    token: str,
    model_name: str,
    base_url: str,
    request_timeout: float,
    poll_timeout: float,
    poll_interval: float,
    overwrite: bool,
    stop_checker,
    progress_callback,
    segment_progress_callback,
    log_callback,
    manual_query_event: Optional[threading.Event] = None,
    llm_review_enabled: bool = False,
    llm_base_url: str = DEFAULT_LLM_BASE_URL,
    llm_api_key: str = "",
    llm_model: str = "",
    prompts=None,
) -> tuple[str, dict[str, Any]]:
    """拆分超限 PDF、逐段 OCR，并合并为一个 .md 和一个 .json。"""
    parts, work_dir, total_pages = split_pdf_for_upload(pdf_path, output_root, log_callback)
    merged_markdown_parts: list[str] = []
    merged_part_json: list[dict[str, Any]] = []
    segment_progress_callback(0, len(parts))

    for part in parts:
        if stop_checker():
            raise StopRequested(tr('用户请求停止，已停止处理拆分文档。'))
        log_callback(
            tr('开始处理拆分段 {arg0}/{arg1}：原文第 {arg2}-{arg3} 页，{arg4:.2f}MB', arg0=part.part_index, arg1=len(parts), arg2=part.page_start, arg3=part.page_end, arg4=part.size_mb)
        )
        part_md = work_dir / f"part_{part.part_index:03d}.md"

        def part_progress(state: str, done_pages: int, part_total: int, percent: float, message: str) -> None:
            completed_before = part.page_start - 1
            if state == "done":
                global_done = part.page_end
            elif part_total > 0:
                global_done = min(part.page_end, completed_before + done_pages)
            else:
                global_done = completed_before
            global_percent = global_done / total_pages * 100 if total_pages else 0.0
            progress_callback(
                state,
                global_done,
                total_pages,
                global_percent,
                tr('第 {arg0}/{arg1} 段：{arg2}', arg0=part.part_index, arg1=len(parts), arg2=message),
            )

        markdown, raw_data = process_one_pdf_async(
            pdf_path=part.path,
            output_md_path=part_md,
            output_root=output_root,
            token=token,
            model_name=model_name,
            base_url=base_url,
            request_timeout=request_timeout,
            poll_timeout=poll_timeout,
            poll_interval=poll_interval,
            overwrite=overwrite,
            stop_checker=stop_checker,
            progress_callback=part_progress,
            log_callback=log_callback,
            manual_query_event=manual_query_event,
            llm_review_enabled=llm_review_enabled,
            llm_base_url=llm_base_url,
            llm_api_key=llm_api_key,
            llm_model=llm_model,
            prompts=prompts,
        )
        merged_markdown_parts.append(
            f"<!-- 自动拆分 OCR：原 PDF 第 {part.page_start}-{part.page_end} 页 -->\n\n{markdown.strip()}"
        )
        segment_progress_callback(part.part_index, len(parts))
        merged_part_json.append(
            {
                "partIndex": part.part_index,
                "pageStart": part.page_start,
                "pageEnd": part.page_end,
                "splitPdfSizeMB": round(part.size_mb, 4),
                "rawResult": _compact_part_raw_data(raw_data),
            }
        )

    merged_markdown = "\n\n---\n\n".join(merged_markdown_parts).strip() + "\n"
    merged_json = {
        "programVersion": APP_VERSION,
        "sourcePdf": str(pdf_path),
        "sourceSizeMB": round(get_file_size_mb(pdf_path), 4),
        "autoSplit": True,
        "totalPages": total_pages,
        "partCount": len(parts),
        "model": model_name,
        "mergedAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "parts": merged_part_json,
    }

    output_md_path.parent.mkdir(parents=True, exist_ok=True)
    output_md_path.write_text(merged_markdown, encoding="utf-8")
    merged_json_path = output_md_path.with_suffix(".json")
    merged_json_path.write_text(json.dumps(merged_json, ensure_ascii=False, indent=2), encoding="utf-8")
    if llm_review_enabled:
        part_reviews = [
            item["rawResult"]["llmReview"]
            for item in merged_part_json
            if isinstance(item.get("rawResult"), dict)
            and isinstance(item["rawResult"].get("llmReview"), dict)
        ]
        if part_reviews:
            merged_review = {
                "programVersion": APP_VERSION,
                "reviewedAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "textSHA256": review_text_sha256(output_md_path.read_text(encoding="utf-8")),
                "filename": output_md_path.name,
                "model": llm_model,
                "hasProblem": any(bool(review.get("hasProblem")) for review in part_reviews),
                "parts": part_reviews,
            }
            output_md_path.with_suffix(".llm-review.json").write_text(
                json.dumps(merged_review, ensure_ascii=False, indent=2), encoding="utf-8"
            )

    # 成功合并后移除中间 PDF、分段 Markdown 和分段 raw.json；job 缓存保留以便排错。
    shutil.rmtree(work_dir, ignore_errors=True)
    try:
        if work_dir.parent.exists() and not any(work_dir.parent.iterdir()):
            work_dir.parent.rmdir()
    except Exception:
        pass
    log_callback(tr('拆分结果已合并：{arg0}；{arg1}', arg0=output_md_path, arg1=merged_json_path))
    return merged_markdown, merged_json


def sorted_ocr_models(names: Iterable[str]) -> list[str]:
    def ranking(name):
        version = tuple(int(part) for part in re.findall(r"[0-9]+", name))
        return (name.startswith("PaddleOCR-VL"), version, name)

    return sorted({name for name in names if isinstance(name, str) and len(name) <= 80
                   and DOCUMENT_MODEL_ID.fullmatch(name)}, key=ranking, reverse=True)


def _aistudio_document_models(document):
    # Only the jobs API's "model" parameter describes valid submission IDs.
    # Examples, navigation links and other parameter tables also mention models.
    models = []
    for row in re.findall(r"<tr\b[^>]*>(.*?)</tr\s*>", document, re.I | re.S):
        cells = re.findall(r"<t[dh]\b[^>]*>(.*?)</t[dh]\s*>", row, re.I | re.S)
        text = [re.sub(r"<[^>]+>", "", cell).replace("&nbsp;", " ").strip() for cell in cells]
        if text and text[0].lower() == "model":
            models.extend(DOCUMENT_MODEL_ID.findall(" ".join(text[1:])))
    return sorted_ocr_models(models)


def _dify_document_models(document):
    # The plugin distinguishes hosted models and self-hosted deployments in the same table.
    models = []
    for line in document.splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) == 2 and cells[0] in ("Document Parsing", "Large Model Document Parsing"):
            for option in cells[1].split(","):
                if "self-hosted" not in option.lower():
                    models.extend(re.findall(r"`([^`]+)`", option))
    return sorted_ocr_models(models)


def fetch_ocr_models(latest_known: str = DEFAULT_MODEL) -> tuple[list[str], str]:
    require_requests()
    errors = []
    for source, url, parse in (("AI Studio", OCR_API_DOC, _aistudio_document_models),
                               ("Dify", DIFY_OCR_DOC, _dify_document_models)):
        try:
            with requests.get(url, timeout=(4, 8)) as response:
                response.raise_for_status()
                models = parse(response.content.decode("utf-8-sig"))
            if models:
                # Some documentation revisions only show an older example in the model row.
                if sorted_ocr_models([models[0], latest_known])[0] == models[0]:
                    return models, source
                errors.append(f"{source} · {tr('目录早于已知推荐型号')}")
            else:
                errors.append(f"{source} · {tr('未找到文档解析模型')}")
        except (requests.RequestException, UnicodeError) as exc:
            errors.append(f"{source} · {exc}")
    raise RuntimeError(" / ".join(errors))


def load_config() -> AppConfig:
    if CONFIG_PATH.exists():
        try:
            data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
            defaults = AppConfig().__dict__
            cfg = AppConfig(**{**defaults, **{key: value for key, value in data.items() if key in defaults}})
            cfg.__dict__.update({key: value for key, value in data.items() if key not in defaults})
            cached = cfg.ocr_models if isinstance(cfg.ocr_models, list) else []
            cfg.ocr_models = sorted_ocr_models(cached) or list(MODEL_CHOICES)
            # Old settings recorded the selected ID but did not distinguish a manual choice.
            if "follow_latest_ocr_model" not in data:
                cfg.follow_latest_ocr_model = "model" not in data
            if cfg.model not in cfg.ocr_models:
                cfg.follow_latest_ocr_model = True
            if cfg.follow_latest_ocr_model:
                cfg.model = cfg.ocr_models[0]
            if not cfg.base_url:
                cfg.base_url = DEFAULT_BASE_URL
            return cfg
        except Exception:
            return AppConfig()
    return AppConfig()


def save_config(config: AppConfig) -> None:
    # A failed write must not destroy the only copy of saved service settings.
    payload = json.dumps(config.__dict__, ensure_ascii=False, indent=2)
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=CONFIG_DIR,
                                         prefix=".config-", suffix=".tmp", delete=False) as handle:
            temporary = Path(handle.name)
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, CONFIG_PATH)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def safe_filename(name: str) -> str:
    return re.sub(r'[<>:"/\\|?*]+', "_", name).strip() or "output"


def find_pdf_files(input_dir: Path, recursive: bool, stop_checker=lambda: False) -> list[Path]:
    """Scan incrementally, including upper-case PDF suffixes, without following directory links."""
    files, directories = [], [input_dir]
    while directories:
        if stop_checker():
            raise StopRequested(tr('用户请求停止。'))
        with os.scandir(directories.pop()) as entries:
            for entry in entries:
                if stop_checker():
                    raise StopRequested(tr('用户请求停止。'))
                if entry.is_dir(follow_symlinks=False):
                    if recursive:
                        directories.append(Path(entry.path))
                elif entry.name.lower().endswith(".pdf") and entry.is_file():
                    files.append(Path(entry.path))
    return sorted(files, key=lambda path: str(path).lower())


def get_file_size_mb(path: Path) -> float:
    return path.stat().st_size / 1024 / 1024


def split_oversized_pdfs(pdfs: list[Path], max_mb: float = MAX_LOCAL_UPLOAD_MB,
                         stop_checker=lambda: False) -> tuple[list[Path], list[tuple[Path, float]]]:
    valid: list[Path] = []
    oversized: list[tuple[Path, float]] = []
    for pdf in pdfs:
        if stop_checker():
            raise StopRequested(tr('用户请求停止。'))
        try:
            size_mb = get_file_size_mb(pdf)
        except OSError:
            valid.append(pdf)
            continue
        if size_mb > max_mb:
            oversized.append((pdf, size_mb))
        else:
            valid.append(pdf)
    return valid, oversized


def format_oversized_message(oversized: list[tuple[Path, float]]) -> str:
    lines = [
        tr('有单一文档超过50MB，请压缩后再行处理。超出限制的文档是：'),
        "",
    ]
    for pdf, size_mb in oversized:
        lines.append(f"- {pdf}（{size_mb:.2f} MB）")
    return "\n".join(lines)


def build_output_path(
    pdf_path: Path,
    input_root: Path,
    output_root: Path,
    preserve_subfolders: bool,
    existing: set[Path],
) -> Path:
    if preserve_subfolders:
        try:
            rel = pdf_path.relative_to(input_root)
        except ValueError:
            rel = Path(pdf_path.name)
        out = output_root / rel.with_suffix(".md")
    else:
        out = output_root / f"{pdf_path.stem}.md"

    out.parent.mkdir(parents=True, exist_ok=True)

    candidate = out
    idx = 2
    while candidate in existing:
        candidate = out.with_name(f"{out.stem}_{idx}{out.suffix}")
        idx += 1
    existing.add(candidate)
    return candidate


def file_identity_key(pdf_path: Path) -> str:
    try:
        stat = pdf_path.stat()
        raw = f"{pdf_path.resolve()}|{stat.st_size}|{int(stat.st_mtime)}"
    except Exception:
        raw = str(pdf_path.resolve())
    return hashlib.sha1(raw.encode("utf-8", errors="ignore")).hexdigest()[:16]


def get_job_cache_path(output_root: Path, pdf_path: Path) -> Path:
    cache_dir = output_root / "_paddleocr_jobs"
    cache_dir.mkdir(parents=True, exist_ok=True)
    return cache_dir / f"{safe_filename(pdf_path.stem)}_{file_identity_key(pdf_path)}.job.json"


def count_words_and_cjk(text: str) -> int:
    """Count CJK characters individually and non-CJK words as word-count units."""
    cjk_count = len(re.findall(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]", text or ""))
    without_cjk = re.sub(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]", " ", text or "")
    word_count = len(re.findall(r"[^\W_]+(?:['’.-][^\W_]+)*", without_cjk, flags=re.UNICODE))
    return cjk_count + word_count


def get_result_page_count(done_payload: dict[str, Any], pdf_path: Path) -> int:
    """Read the API page count, falling back to the local PDF when necessary."""
    for item in iter_dicts(done_payload):
        for key in ("totalPages", "pageCount", "total_pages", "page_count"):
            pages = int_or_zero(item.get(key))
            if pages > 0:
                return pages
    if PdfReader is not None:
        try:
            return max(1, len(PdfReader(str(pdf_path)).pages))
        except Exception:
            pass
    return 1


def markdown_is_too_short(markdown: str, page_count: int) -> tuple[bool, int]:
    units = count_words_and_cjk(markdown)
    return units < max(1, page_count) * MIN_WORDS_OR_CJK_PER_PAGE, units


def infer_markdown_page_count(markdown_path: Path) -> int:
    """Infer page count from sibling result JSON or PDF for a manual check."""
    for json_path in (markdown_path.with_suffix(".raw.json"), markdown_path.with_suffix(".json")):
        if json_path.exists():
            try:
                payload = json.loads(json_path.read_text(encoding="utf-8"))
                for item in iter_dicts(payload):
                    for key in ("totalPages", "pageCount", "total_pages", "page_count"):
                        pages = int_or_zero(item.get(key))
                        if pages > 0:
                            return pages
            except Exception:
                pass
    pdf_path = markdown_path.with_suffix(".pdf")
    if PdfReader is not None and pdf_path.exists():
        try:
            return max(1, len(PdfReader(str(pdf_path)).pages))
        except Exception:
            pass
    return 1


def manually_check_markdown_wordcount(markdown_path: Path) -> dict[str, Any]:
    markdown = markdown_path.read_text(encoding="utf-8")
    page_count = infer_markdown_page_count(markdown_path)
    too_short, count = markdown_is_too_short(markdown, page_count)
    return {
        "path": str(markdown_path),
        "count": count,
        "pageCount": page_count,
        "minimum": page_count * MIN_WORDS_OR_CJK_PER_PAGE,
        "hasProblem": too_short,
    }


def remove_quality_failed_artifacts(output_md_path: Path, job_cache_path: Path) -> list[Path]:
    """Remove OCR/review results and the job cache before a fresh API submission."""
    candidates = {
        output_md_path,
        output_md_path.with_suffix(".json"),
        output_md_path.with_suffix(".raw.json"),
        output_md_path.with_suffix(".llm-review.json"),
        job_cache_path,
    }
    removed: list[Path] = []
    for path in candidates:
        existed = path.exists()
        try:
            path.unlink(missing_ok=True)
        except TypeError:  # Python 3.7 compatibility for source execution.
            if path.exists():
                path.unlink()
        if existed:
            removed.append(path)
        if path.exists():
            raise RuntimeError(tr('质量重试前无法删除旧文件：{arg0}', arg0=path))
    return removed


# Backwards-compatible name retained for callers/tests from earlier releases.
remove_low_wordcount_artifacts = remove_quality_failed_artifacts


def get_job_url(base_url: str) -> str:
    base = (base_url or DEFAULT_BASE_URL).strip().rstrip("/")
    return f"{base}{JOB_PATH}"


def require_requests() -> None:
    if requests is None:
        raise RuntimeError(tr('缺少 requests，请先运行：python -m pip install --upgrade requests'))


def _close_response(response) -> None:
    """Cleanup must not turn usable output into a failed job or hide cancellation."""
    try:
        response.close()
    except Exception:
        pass


def auth_headers(token: str, json_content: bool = False) -> dict[str, str]:
    headers = {"Authorization": f"Bearer {token.strip()}"}
    if json_content:
        headers["Content-Type"] = "application/json"
    return headers


def openai_compatible_url(base_url: str, endpoint: str) -> str:
    """Build an OpenAI-compatible endpoint without accidentally duplicating /v1."""
    base = base_url.strip().rstrip("/")
    if not base:
        raise ValueError(tr('LLM Base URL 不能为空。'))
    return f"{base}/{endpoint.lstrip('/')}"


def fetch_openai_compatible_models(
    base_url: str, api_key: str, timeout: float = TOKEN_CHECK_TIMEOUT_SECONDS,
    *, stop=lambda: False,
) -> list[str]:
    """Fetch model IDs from an OpenAI-compatible GET /models endpoint."""
    require_requests()
    response = cancellable_call(lambda: requests.get(
        openai_compatible_url(base_url, "models"),
        headers=auth_headers(api_key),
        timeout=timeout,
    ), stop, timeout=max(1, float(timeout)) + 20)
    try:
        if not response.ok:
            raise RuntimeError(tr('拉取 LLM 模型列表失败：{arg0}', arg0=api_error_message(parse_response_json(response), response.status_code)))
        payload = parse_response_json(response)
        items = payload.get("data")
        if not isinstance(items, list):
            raise RuntimeError(tr('LLM /models 响应中没有 data 数组。'))
        models = ModelCatalog(items)
        if not models:
            raise RuntimeError(tr('LLM /models 没有返回可用模型。'))
        return models
    finally:
        _close_response(response)


def check_openai_compatible_api(
    base_url: str,
    api_key: str,
    model: str,
    timeout: float = TOKEN_CHECK_TIMEOUT_SECONDS,
    *, stop=lambda: False,
) -> str:
    """Send a minimal chat request to verify URL, key, and selected model end to end."""
    require_requests()
    if not api_key.strip() or not model.strip():
        raise ValueError(tr('测试 LLM API 前必须填写 API Key 并选择或输入模型。'))
    response = cancellable_call(lambda: requests.post(
        openai_compatible_url(base_url, "chat/completions"),
        headers=auth_headers(api_key, json_content=True),
        json={
            "model": model.strip(),
            "temperature": 0,
            "messages": [{"role": "user", "content": "只回复 OK"}],
        },
        timeout=timeout,
    ), stop, timeout=max(1, float(timeout)) + 20)
    try:
        if not response.ok:
            raise RuntimeError(
                tr('LLM API 测试失败：{arg0}', arg0=api_error_message(parse_response_json(response), response.status_code))
            )
        payload = parse_response_json(response)
        try:
            choice = payload["choices"][0]
            content_value = choice["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise RuntimeError(tr('LLM API 已响应，但缺少 choices[0].message.content。')) from exc
        content = content_value.strip() if isinstance(content_value, str) else ""
        if not content:
            finish_reason = choice.get("finish_reason") if isinstance(choice, dict) else None
            suffix = f"（finish_reason={finish_reason}）" if finish_reason else ""
            raise RuntimeError(
                tr('LLM API 已响应，但返回内容为空{arg0}。测试请求已不再限制 max_tokens；如果仍出现此错误，请确认所选模型支持 chat/completions 文本输出，而不是仅支持推理、嵌入或图像输出的模型。', arg0=suffix)
            )
        return content
    finally:
        _close_response(response)


def _parse_llm_json(content: str) -> dict[str, Any]:
    cleaned = (content or "").strip()
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", cleaned, flags=re.IGNORECASE)
    try:
        result = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise RuntimeError(tr('LLM 未返回有效 JSON：{arg0}', arg0=cleaned[:300])) from exc
    if not isinstance(result, dict) or not isinstance(result.get("has_problem"), bool):
        raise RuntimeError(tr('LLM 核验结果缺少布尔字段 has_problem。'))
    return result


def review_markdown_with_llm(
    markdown: str,
    filename: str,
    base_url: str,
    api_key: str,
    model: str,
    timeout: float = REQUEST_TIMEOUT_SECONDS,
    response_callback=None,
    stop_checker=lambda: False,
    prompts=None,
) -> dict[str, Any]:
    """Ask an OpenAI-compatible chat-completions API to review every Markdown chunk."""
    require_requests()
    if not api_key.strip() or not model.strip():
        raise ValueError(tr('启用 LLM 核验时必须填写 API Key 并选择模型。'))
    chunks = [markdown[i : i + LLM_REVIEW_CHUNK_CHARS] for i in range(0, len(markdown), LLM_REVIEW_CHUNK_CHARS)] or [""]
    reviews: list[dict[str, Any]] = []
    instruction = resolve_prompt("ocr_review", prompts)

    # Keep response parsing and cleanup inside the cancellable transport worker.
    def request(content):
        response = requests.post(
            openai_compatible_url(base_url, "chat/completions"),
            headers=auth_headers(api_key, json_content=True),
            json={
                "model": model,
                "temperature": 0,
                "response_format": {"type": "json_object"},
                "messages": [{"role": "system", "content": instruction},
                             {"role": "user", "content": content}],
            },
            timeout=timeout,
        )
        try:
            if not response.ok:
                raise RuntimeError(tr('LLM 核验失败：{arg0}', arg0=api_error_message(parse_response_json(response), response.status_code)))
            payload = parse_response_json(response)
            try:
                return str(payload["choices"][0]["message"]["content"])
            except (KeyError, IndexError, TypeError) as exc:
                raise RuntimeError(tr('LLM chat/completions 响应缺少 choices[0].message.content。')) from exc
        finally:
            _close_response(response)

    for index, chunk in enumerate(chunks, start=1):
        content = json.dumps({"filename": filename, "chunk_index": index,
                              "chunk_count": len(chunks), "markdown": chunk}, ensure_ascii=False)
        reply = cancellable_call(lambda: request(content), stop_checker,
                                 timeout=max(1, float(timeout)) + 20, cancelled=StopRequested)
        if response_callback is not None:
            response_callback(index, len(chunks), reply)
        review = _parse_llm_json(reply)
        review["chunkIndex"] = index
        reviews.append(review)
    if stop_checker():
        raise StopRequested(tr('用户请求停止。'))
    return {
        "programVersion": APP_VERSION,
        "reviewedAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "filename": filename,
        "model": model,
        "textSHA256": review_text_sha256(markdown),
        "hasProblem": any(item["has_problem"] for item in reviews),
        "chunks": reviews,
    }


def parse_response_json(resp: Any) -> dict[str, Any]:
    try:
        data = resp.json()
        if isinstance(data, dict):
            return data
        return {"code": None, "msg": str(data), "data": data}
    except Exception:
        text = getattr(resp, "text", "")
        return {"code": None, "msg": text[:500], "data": None}


def api_error_message(data: dict[str, Any], status_code: Optional[int] = None) -> str:
    code = data.get("code")
    msg = data.get("msg") or data.get("message") or ""
    detail = ""
    if isinstance(data.get("data"), dict):
        detail = data["data"].get("errorMsg") or ""
    prefix = f"HTTP {status_code}，" if status_code else ""
    code_part = f"code={code}，" if code is not None else ""
    return f"{prefix}{code_part}{msg or detail or data}".strip("，")


def is_queue_full_error(data: dict[str, Any]) -> bool:
    code = data.get("code")
    msg = str(data.get("msg") or data.get("message") or "")
    detail = ""
    if isinstance(data.get("data"), dict):
        detail = str(data["data"].get("errorMsg") or "")
    text = f"{msg} {detail}"
    return code == 10010 or "任务提交队列已满" in text or "queue" in text.lower() and "full" in text.lower()


def is_rate_limit_error(data: dict[str, Any], status_code: Optional[int] = None) -> bool:
    return data.get("code") == 12002 or status_code == 429


def build_optional_payload(model_name: str) -> dict[str, Any]:
    if model_name.startswith("PP-StructureV"):
        return {
            "useTableRecognition": True,
            "useFormulaRecognition": True,
            "useChartRecognition": False,
            "prettifyMarkdown": True,
        }
    return {
        "useDocOrientationClassify": False,
        "useDocUnwarping": False,
        "useChartRecognition": False,
    }


def validate_access_token(token: str, base_url: str = DEFAULT_BASE_URL,
                          *, stop_checker=lambda: False) -> tuple[bool, str, dict[str, Any]]:
    """轻量检测 token。使用不存在的 jobId 查询：有效 token 通常返回 11001/jobId 不存在；无效 token 返回 401。"""
    if requests is None:
        return False, tr('缺少 requests 包。请运行：python -m pip install requests'), {}
    if not token.strip():
        return False, tr('Access Token/API Key 为空。'), {}

    url = f"{get_job_url(base_url)}/ocrjob-token-check-probe"
    try:
        resp = cancellable_call(lambda: requests.get(url, headers=auth_headers(token, json_content=True),
            timeout=TOKEN_CHECK_TIMEOUT_SECONDS), stop_checker,
            timeout=TOKEN_CHECK_TIMEOUT_SECONDS + 20, cancelled=StopRequested)
    except StopRequested:
        raise
    except Exception as e:
        return False, tr('检测请求失败：{arg0}', arg0=e), {}

    try:
        data = parse_response_json(resp)
        code = data.get("code")

        if resp.status_code == 401 or code == 401:
            return False, tr('Token 无效：接口返回 401。'), data
        if code in {11001, 11002} or resp.status_code == 404:
            return True, tr('API Key/Access Token 有效：接口已通过鉴权。'), data
        if resp.status_code in {200, 400} and code not in {401, None}:
            # 只要不是鉴权失败，多数情况下说明 token 已通过鉴权；保守提示具体返回。
            return True, tr('API Key/Access Token 基本有效：接口返回 {arg0}。', arg0=api_error_message(data, resp.status_code)), data
        return False, tr('无法确认 Token 是否有效：{arg0}。', arg0=api_error_message(data, resp.status_code)), data
    finally:
        _close_response(resp)


def submit_document_job_once(
    pdf_path: Path,
    token: str,
    model_name: str,
    batch_id: str,
    base_url: str,
    request_timeout: float,
) -> dict[str, Any]:
    if requests is None:
        raise RuntimeError(tr('缺少 requests 包。请运行：python -m pip install requests'))

    job_url = get_job_url(base_url)
    optional_payload = build_optional_payload(model_name)
    headers = auth_headers(token)
    data = {
        "model": model_name,
        "optionalPayload": json.dumps(optional_payload, ensure_ascii=False),
        "batchId": batch_id,
    }

    try:
        with open(pdf_path, "rb") as f:
            files = {"file": f}
            resp = requests.post(job_url, headers=headers, data=data, files=files, timeout=float(request_timeout))
    except StopRequested:
        raise
    except Exception as e:
        raise PaddleOCRAPIError(tr('提交任务请求失败：{arg0}', arg0=e)) from e

    try:
        payload = parse_response_json(resp)
        if resp.status_code == 401 or payload.get("code") == 401:
            raise PaddleOCRAPIError(tr('Token 无效：接口返回 401。'), code=401, payload=payload)
        if resp.status_code not in {200, 201} or (type(payload.get("code")) is not int or payload["code"] != 0):
            code = payload.get("code") or resp.status_code
            raise PaddleOCRAPIError(api_error_message(payload, resp.status_code), code=code, payload=payload)

        job_id = None
        if isinstance(payload.get("data"), dict):
            job_id = payload["data"].get("jobId")
        if not job_id:
            raise PaddleOCRAPIError(tr('提交成功但没有返回 jobId：{arg0}', arg0=payload), payload=payload)
        return payload
    finally:
        _close_response(resp)


def submit_document_job_with_retry(
    pdf_path: Path,
    token: str,
    model_name: str,
    batch_id: str,
    base_url: str,
    request_timeout: float,
    stop_checker,
    log_callback,
) -> dict[str, Any]:
    attempt = 0
    while True:
        if stop_checker():
            raise StopRequested(tr('用户请求停止，已取消提交任务。'))
        attempt += 1
        try:
            return submit_document_job_once(
                pdf_path=pdf_path,
                token=token,
                model_name=model_name,
                batch_id=batch_id,
                base_url=base_url,
                request_timeout=request_timeout,
            )
        except PaddleOCRAPIError as e:
            payload = e.payload or {}
            if is_queue_full_error(payload):
                if attempt >= QUEUE_FULL_MAX_ATTEMPTS:
                    raise QueueFullSkipped(
                        tr('任务提交队列已满，请稍后重试。已尝试 {arg0} 次提交，跳过该文件：{arg1}', arg0=QUEUE_FULL_MAX_ATTEMPTS, arg1=pdf_path.name)
                    ) from e
                log_callback(
                    tr('任务提交队列已满，请稍后重试。第 {arg0}/{arg1} 次提交未成功，{arg2:.0f} 秒后自动重新提交：{arg3}', arg0=attempt, arg1=QUEUE_FULL_MAX_ATTEMPTS, arg2=QUEUE_FULL_RETRY_SECONDS, arg3=pdf_path.name)
                )
                wait_with_stop(QUEUE_FULL_RETRY_SECONDS, stop_checker)
                continue
            if is_rate_limit_error(payload, e.code):
                if attempt >= RATE_LIMIT_MAX_ATTEMPTS:
                    raise
                log_callback(
                    tr('请求频率过高，{arg0:.0f} 秒后自动重试提交：{arg1}', arg0=RATE_LIMIT_RETRY_SECONDS, arg1=pdf_path.name)
                )
                wait_with_stop(RATE_LIMIT_RETRY_SECONDS, stop_checker)
                continue
            raise


def wait_with_stop(seconds: float, stop_checker) -> None:
    deadline = time.monotonic() + max(0.0, seconds)
    while True:
        if stop_checker():
            raise StopRequested(tr('用户请求停止。'))
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            return
        time.sleep(min(0.5, remaining))


def wait_for_poll_interval(seconds: float, stop_checker, manual_query_event: Optional[threading.Event] = None) -> bool:
    """Wait interruptibly without being affected by changes to the system clock."""
    deadline = time.monotonic() + max(0.0, seconds)
    while True:
        if stop_checker():
            raise StopRequested(tr('用户请求停止。'))
        if manual_query_event is not None and manual_query_event.is_set():
            manual_query_event.clear()
            return True
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            return False
        time.sleep(min(0.2, remaining))


def get_job_status(job_id: str, token: str, base_url: str, request_timeout: float) -> dict[str, Any]:
    if requests is None:
        raise RuntimeError(tr('缺少 requests 包。请运行：python -m pip install requests'))
    url = f"{get_job_url(base_url)}/{job_id}"
    try:
        resp = requests.get(url, headers=auth_headers(token, json_content=True), timeout=float(request_timeout))
    except StopRequested:
        raise
    except Exception as e:
        raise PaddleOCRAPIError(tr('查询任务状态失败：{arg0}', arg0=e)) from e
    try:
        payload = parse_response_json(resp)
        if resp.status_code not in {200, 201}:
            raise PaddleOCRAPIError(api_error_message(payload, resp.status_code),
                                    code=payload.get("code") or resp.status_code, payload=payload)
        validate_job_status_payload(payload)
        return payload
    finally:
        _close_response(resp)


def validate_job_status_payload(payload):
    """Only documented successful job states count as a healthy response."""
    if (not isinstance(payload, dict) or type(payload.get("code")) is not int
            or payload["code"] != 0 or not isinstance(payload.get("data"), dict)):
        raise PaddleOCRAPIError(tr('jobId 返回异常响应：{arg0}', arg0=payload),
                                code=payload.get("code") if isinstance(payload, dict) else None)
    job = payload["data"]
    state = str(job.get("state") or "").strip().lower()
    if state == "failed":
        raise PaddleOCRAPIError(tr('任务解析失败：{arg0}', arg0=job.get("errorMsg") or payload),
                                code=11003, payload=payload)
    if state not in {"pending", "running", "done"}:
        raise PaddleOCRAPIError(tr('jobId 返回未知或缺失状态：{arg0}', arg0=state or tr('未知')), payload=payload)
    return job, state


def int_or_zero(value: Any) -> int:
    try:
        return int(value)
    except Exception:
        return 0


def poll_job_until_done(
    job_id: str,
    token: str,
    base_url: str,
    request_timeout: float,
    poll_timeout: float,
    poll_interval: float,
    stop_checker,
    progress_callback,
    log_callback,
    manual_query_event: Optional[threading.Event] = None,
) -> dict[str, Any]:
    start = time.monotonic()
    last_done = -1
    last_total = 0
    while True:
        if stop_checker():
            raise StopRequested(tr('用户请求停止，已停止轮询当前任务。'))
        if poll_timeout and time.monotonic() - start > float(poll_timeout):
            raise TimeoutError(tr('任务 {arg0} 查询超时，超过 {arg1:.0f} 秒。', arg0=job_id, arg1=poll_timeout))

        payload = cancellable_call(lambda: get_job_status(job_id, token, base_url, request_timeout),
                                   stop_checker, timeout=max(1, float(request_timeout)) + 20, cancelled=StopRequested)
        job, state = validate_job_status_payload(payload)

        if state == "pending":
            progress_callback("pending", 0, 0, 0.0, tr('排队中'))
        elif state == "running":
            progress = job.get("extractProgress") if isinstance(job.get("extractProgress"), dict) else {}
            total_pages = int_or_zero(progress.get("totalPages"))
            done_pages = int_or_zero(progress.get("extractedPages"))
            percent = done_pages / total_pages * 100 if total_pages else 0.0
            if total_pages and (done_pages != last_done or total_pages != last_total):
                log_callback(tr('页数进度：{arg0}/{arg1} 页（{arg2:.2f}%）', arg0=done_pages, arg1=total_pages, arg2=percent))
                last_done = done_pages
                last_total = total_pages
            progress_callback("running", done_pages, total_pages, percent, tr('正在解析：{arg0}/{arg1} 页', arg0=done_pages, arg1=total_pages))
        elif state == "done":
            progress = job.get("extractProgress") if isinstance(job.get("extractProgress"), dict) else {}
            total_pages = int_or_zero(progress.get("totalPages"))
            done_pages = int_or_zero(progress.get("extractedPages")) or total_pages
            progress_callback("done", done_pages or 1, total_pages or 1, 100.0, tr('解析完成'))
            return payload

        interrupted = wait_for_poll_interval(max(1.0, float(poll_interval)), stop_checker, manual_query_event)
        if interrupted:
            log_callback(tr('收到手动查询请求，立即查询当前任务状态。'))


def poll_job_with_retries(*, job_id, stop_checker, log_callback, poll_interval,
                          manual_query_event=None, **kwargs):
    """Allow three retries after the first anomaly, with one budget per jobId.

    A normal pending/running response continues polling inside the current call;
    it neither spends nor resets the anomaly budget. Cancellation always escapes.
    """
    for attempt in range(JOB_QUERY_MAX_RETRIES + 1):
        if stop_checker():
            raise StopRequested(tr('用户请求停止。'))
        try:
            return poll_job_until_done(job_id=job_id, stop_checker=stop_checker,
                log_callback=log_callback, poll_interval=poll_interval,
                manual_query_event=manual_query_event, **kwargs)
        except StopRequested:
            raise
        except Exception as exc:
            if stop_checker():
                raise StopRequested(tr('用户请求停止。')) from exc
            log_callback(tr('jobId {arg0} 查询异常（{arg1}/{arg2}）：{arg3}',
                            arg0=job_id, arg1=attempt + 1, arg2=JOB_QUERY_MAX_RETRIES + 1, arg3=exc))
            if attempt >= JOB_QUERY_MAX_RETRIES:
                raise
            wait_for_poll_interval(max(1.0, float(poll_interval)), stop_checker, manual_query_event)


def discard_failed_job_cache(path, job_id, log_callback):
    """Never silently reuse a failed job when its cache cannot be removed."""
    try:
        existed = path.exists()
        path.unlink(missing_ok=True)
        if path.exists():
            raise OSError(str(path))
    except OSError as exc:
        raise RuntimeError(tr('无法删除异常 jobId 缓存，已停止此文件：{arg0}；{arg1}', arg0=path, arg1=exc)) from exc
    if existed:
        log_callback(tr('已删除异常 jobId 缓存：{arg0}；jobId：{arg1}', arg0=path, arg1=job_id or '—'))


def write_job_cache(path, record):
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                         prefix=".job-", suffix=".tmp", delete=False) as handle:
            temporary = Path(handle.name)
            json.dump(record, handle, ensure_ascii=False, indent=2)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def download_text_url(url: str, timeout: float, *, stop_checker=lambda: False) -> str:
    require_requests()
    resp = cancellable_call(lambda: requests.get(url, timeout=float(timeout)),
                            stop_checker, timeout=max(1, float(timeout)) + 20, cancelled=StopRequested)
    try:
        resp.raise_for_status()
        if resp.encoding is None:
            resp.encoding = "utf-8"
        return resp.text
    finally:
        _close_response(resp)


def download_binary_url(url: str, timeout: float, *, stop_checker=lambda: False) -> bytes:
    require_requests()
    resp = cancellable_call(lambda: requests.get(url, timeout=float(timeout)),
                            stop_checker, timeout=max(1, float(timeout)) + 20, cancelled=StopRequested)
    try:
        resp.raise_for_status()
        return resp.content
    finally:
        _close_response(resp)


def iter_dicts(data: Any) -> Iterable[dict[str, Any]]:
    if isinstance(data, dict):
        yield data
        for v in data.values():
            yield from iter_dicts(v)
    elif isinstance(data, list):
        for item in data:
            yield from iter_dicts(item)


def parse_json_or_jsonl_text(text: str) -> Any:
    """兼容普通 JSON 与官方异步接口返回的 JSONL。"""
    raw = (text or "").lstrip("\ufeff").strip()
    if not raw:
        return []

    # 先按普通 JSON 尝试。
    try:
        return json.loads(raw)
    except Exception:
        pass

    # 再按 JSONL 尝试：一行一个 JSON。
    items: list[Any] = []
    bad_lines: list[tuple[int, str]] = []
    for line_no, line in enumerate(raw.splitlines(), start=1):
        line = line.strip()
        if not line:
            continue
        if line.startswith("data:"):
            line = line[5:].strip()
        try:
            items.append(json.loads(line))
        except Exception:
            bad_lines.append((line_no, line[:120]))

    if items:
        return items

    # 保留原文，便于报错时写入排查文件。
    return {"_unparsed_text": raw, "_jsonl_bad_lines": bad_lines[:20]}


def read_json_or_jsonl_file(path: Path) -> Any:
    return parse_json_or_jsonl_text(path.read_text(encoding="utf-8", errors="replace"))


def text_looks_like_json_or_jsonl(value: str) -> bool:
    s = (value or "").lstrip("\ufeff").strip()
    if not s:
        return False
    if s[0] in "[{":
        return True
    first = next((line.strip() for line in s.splitlines() if line.strip()), "")
    return first.startswith("{") or first.startswith("[") or first.startswith("data:")


def is_http_url(value: str) -> bool:
    return value.strip().lower().startswith(("http://", "https://"))


def is_probably_markdown(value: str) -> bool:
    s = (value or "").strip()
    if not s or is_http_url(s):
        return False
    if len(s) < 2:
        return False
    # 不把大段 JSON/JSONL 当作 Markdown 写进去。
    if text_looks_like_json_or_jsonl(s):
        return False
    return True


def _extract_markdown_text_from_markdown_obj(markdown_obj: Any) -> list[str]:
    parts: list[str] = []
    if isinstance(markdown_obj, str):
        if is_probably_markdown(markdown_obj):
            parts.append(markdown_obj.strip())
        return parts
    if isinstance(markdown_obj, dict):
        # 官方 JSONL 示例：res["markdown"]["text"]。
        for key in ("text", "markdown", "md", "content", "markdownText", "markdown_text"):
            value = markdown_obj.get(key)
            if isinstance(value, str) and is_probably_markdown(value):
                parts.append(value.strip())
        # 有些版本可能是 markdown["texts"] / markdown["pages"]。
        for key in ("texts", "markdownTexts", "markdown_texts", "pages", "items"):
            value = markdown_obj.get(key)
            if isinstance(value, list):
                for item in value:
                    if isinstance(item, str) and is_probably_markdown(item):
                        parts.append(item.strip())
                    elif isinstance(item, dict):
                        parts.extend(_extract_markdown_text_from_markdown_obj(item))
    return parts


def _extract_from_ocr_results_as_plain_text(data: Any) -> list[str]:
    """PP-OCRv5 等没有 Markdown 时的兜底：提取识别文本，组合为普通 Markdown。"""
    parts: list[str] = []
    for d in iter_dicts(data):
        for key in ("ocrResults", "ocr_results", "recResults", "rec_results"):
            value = d.get(key)
            if isinstance(value, list):
                lines: list[str] = []
                for item in value:
                    if isinstance(item, dict):
                        for text_key in ("text", "recText", "rec_text", "recognizedText", "recognized_text"):
                            text = item.get(text_key)
                            if isinstance(text, str) and text.strip() and not is_http_url(text):
                                lines.append(text.strip())
                                break
                if lines:
                    parts.append("\n".join(lines))
    return parts


def extract_markdown_parts_from_data(data: Any, _depth: int = 0) -> list[str]:
    """
    从 PaddleOCR 异步 API 的普通 JSON / JSONL / raw.json 包装结构中提取 Markdown。

    重点兼容官方异步示例：
    JSONL 每行结构约为 {"result": {"layoutParsingResults": [{"markdown": {"text": "..."}}]}}
    """
    if _depth > 5:
        return []

    parts: list[str] = []

    if isinstance(data, str):
        if text_looks_like_json_or_jsonl(data):
            parsed = parse_json_or_jsonl_text(data)
            if parsed is not data:
                return extract_markdown_parts_from_data(parsed, _depth + 1)
        if is_probably_markdown(data):
            return [data.strip()]
        return []

    if isinstance(data, list):
        for item in data:
            parts.extend(extract_markdown_parts_from_data(item, _depth + 1))
        return parts

    if not isinstance(data, dict):
        return []

    # 先处理常见包装字段。raw.json 中经常会把 JSONL 放在 resultJsonText 里。
    for key in ("resultJson", "resultJsonText", "jsonl", "jsonlText", "jsonText", "result", "data", "output"):
        value = data.get(key)
        if value is not None:
            parts.extend(extract_markdown_parts_from_data(value, _depth + 1))

    # 官方结构：layoutParsingResults[*].markdown.text。
    for key in ("layoutParsingResults", "layout_parsing_results", "pageResults", "page_results", "pages", "results"):
        value = data.get(key)
        if isinstance(value, list):
            for item in value:
                if isinstance(item, dict):
                    if "markdown" in item:
                        parts.extend(_extract_markdown_text_from_markdown_obj(item.get("markdown")))
                    parts.extend(extract_markdown_parts_from_data(item, _depth + 1))

    # 直接 markdown 字段。
    if "markdown" in data:
        parts.extend(_extract_markdown_text_from_markdown_obj(data.get("markdown")))

    # 常见直接字段。
    for key in ("markdownText", "markdown_text", "md", "content"):
        value = data.get(key)
        if isinstance(value, str) and is_probably_markdown(value):
            parts.append(value.strip())

    # 如果没有 Markdown，尝试把 OCR 纯文本拼起来。
    if not parts:
        parts.extend(_extract_from_ocr_results_as_plain_text(data))

    return parts


def join_markdown_parts(parts: list[str]) -> str:
    clean: list[str] = []
    seen: set[str] = set()
    for part in parts:
        part = (part or "").strip()
        if not part:
            continue
        # 递归提取时同一页的 markdown 可能被命中两次；这里做精确去重。
        if part in seen:
            continue
        clean.append(part)
        seen.add(part)
    return "\n\n---\n\n".join(clean).strip()


def extract_markdown_from_json_data(data: Any) -> str:
    return join_markdown_parts(extract_markdown_parts_from_data(data))


def output_md_name_for_json(json_path: Path) -> str:
    name = json_path.name
    lowered = name.lower()
    for suffix in (".raw.json", ".jsonl", ".json"):
        if lowered.endswith(suffix):
            return name[: -len(suffix)] + ".md"
    return json_path.stem + ".md"


def repair_json_file_to_markdown(json_path: Path, output_dir: Path) -> Path:
    payload = read_json_or_jsonl_file(json_path)
    markdown = extract_markdown_from_json_data(payload)
    if not markdown:
        raise RuntimeError(
            tr('没有从该 JSON/JSONL 中提取到 Markdown。请确认它是 PaddleOCR 返回的 jsonUrl 文件，或程序生成的 .raw.json 文件。')
        )
    output_dir.mkdir(parents=True, exist_ok=True)
    out_path = output_dir / output_md_name_for_json(json_path)
    out_path.write_text(markdown.strip() + "\n", encoding="utf-8")
    return out_path


def collect_urls_by_key(data: Any, keywords: tuple[str, ...]) -> list[str]:
    urls: list[str] = []
    for d in iter_dicts(data):
        for key, value in d.items():
            lk = str(key).lower()
            if isinstance(value, str) and value.startswith(("http://", "https://")):
                if any(word in lk for word in keywords):
                    urls.append(value)
    return list(dict.fromkeys(urls))


def save_result_resources(
    done_payload: dict[str, Any],
    output_md_path: Path,
    raw_json_path: Path,
    request_timeout: float,
    *, stop_checker=lambda: False,
) -> tuple[str, dict[str, Any]]:
    job = done_payload.get("data") if isinstance(done_payload.get("data"), dict) else {}
    result_url = job.get("resultUrl") if isinstance(job.get("resultUrl"), dict) else {}

    raw_data: dict[str, Any] = {"jobStatus": done_payload}
    markdown = ""

    markdown_url = result_url.get("markdownUrl") or result_url.get("mdUrl")
    json_url = result_url.get("jsonUrl")

    # 官方异步接口的 jsonUrl 对 PaddleOCR-VL / PP-StructureV3 常返回 JSONL：一行一个 JSON。
    # 关键字段通常是 result.layoutParsingResults[*].markdown.text。
    if json_url:
        try:
            json_text = download_text_url(json_url, request_timeout, stop_checker=stop_checker)
            raw_data["resultJsonText"] = json_text
            raw_data["resultJsonParsed"] = parse_json_or_jsonl_text(json_text)
        except StopRequested:
            raise
        except Exception as e:
            raw_data["jsonDownloadError"] = str(e)

    if markdown_url:
        try:
            markdown_text = download_text_url(markdown_url, request_timeout, stop_checker=stop_checker).strip()
            raw_data["markdownUrlTextHead"] = markdown_text[:1000]
            # 有些返回虽然叫 markdownUrl，但内容仍可能是 JSON/JSONL；先判断再写。
            if markdown_text and not text_looks_like_json_or_jsonl(markdown_text):
                markdown = markdown_text
            elif markdown_text:
                raw_data["markdownUrlParsed"] = parse_json_or_jsonl_text(markdown_text)
        except StopRequested:
            raise
        except Exception as e:
            raw_data["markdownDownloadError"] = str(e)

    if not markdown:
        markdown = extract_markdown_from_json_data(raw_data)

    if not markdown:
        markdown = (
            "<!-- 未能从接口返回结果中直接提取 Markdown。下面写入原始 JSON，便于排查字段结构。 -->\n\n"
            "```json\n"
            + json.dumps(raw_data, ensure_ascii=False, indent=2)
            + "\n```\n"
        )

    if stop_checker():
        raise StopRequested(tr('用户请求停止。'))
    output_md_path.parent.mkdir(parents=True, exist_ok=True)
    output_md_path.write_text(markdown.strip() + "\n", encoding="utf-8")
    raw_json_path.write_text(json.dumps(raw_data, ensure_ascii=False, indent=2), encoding="utf-8")
    return markdown, raw_data


def process_one_pdf_async(
    pdf_path: Path,
    output_md_path: Path,
    output_root: Path,
    token: str,
    model_name: str,
    base_url: str,
    request_timeout: float,
    poll_timeout: float,
    poll_interval: float,
    overwrite: bool,
    stop_checker,
    progress_callback,
    log_callback,
    manual_query_event: Optional[threading.Event] = None,
    quality_attempt: int = 1,
    llm_review_enabled: bool = False,
    llm_base_url: str = DEFAULT_LLM_BASE_URL,
    llm_api_key: str = "",
    llm_model: str = "",
    prompts=None,
) -> tuple[str, dict[str, Any]]:
    job_cache_path = get_job_cache_path(output_root, pdf_path)
    raw_json_path = output_md_path.with_suffix(".raw.json")
    batch_id = (
        f"batch-{datetime.now():%Y%m%d-%H%M%S}-{file_identity_key(pdf_path)}"
        f"-quality{quality_attempt}"
    )
    job_id = ""
    if job_cache_path.exists() and not overwrite:
        try:
            cached = json.loads(job_cache_path.read_text(encoding="utf-8"))
            candidate = cached.get("jobId") if isinstance(cached, dict) else None
            if not isinstance(candidate, str) or not candidate.strip():
                raise ValueError(tr('缓存中没有有效 jobId。'))
            job_id = candidate.strip()
            log_callback(tr('发现已保存 jobId，继续查询：{arg0}', arg0=job_id))
        except Exception as exc:
            if stop_checker():
                raise StopRequested(tr('用户请求停止。')) from exc
            log_callback(tr('jobId 缓存无法读取：{arg0}', arg0=exc))
            discard_failed_job_cache(job_cache_path, "", log_callback)

    retired_ids = set()
    for generation in range(JOB_MAX_RESUBMISSIONS + 1):
        if stop_checker():
            raise StopRequested(tr('用户请求停止。'))
        failure = None
        if not job_id:
            try:
                submitted = submit_document_job_with_retry(
                    pdf_path=pdf_path, token=token, model_name=model_name, batch_id=batch_id,
                    base_url=base_url, request_timeout=request_timeout,
                    stop_checker=stop_checker, log_callback=log_callback)
                data = submitted.get("data") if isinstance(submitted, dict) else None
                candidate = data.get("jobId") if isinstance(data, dict) else None
                if not isinstance(candidate, str) or not candidate.strip():
                    raise PaddleOCRAPIError(tr('提交任务后未返回 jobId：{arg0}', arg0=submitted))
                candidate = candidate.strip()
                if candidate in retired_ids:
                    raise PaddleOCRAPIError(tr('重新提交返回了已淘汰的 jobId：{arg0}', arg0=candidate))
                job_id = candidate
            except StopRequested:
                raise
            except Exception as exc:
                failure = exc
            else:
                # Cache local I/O failures are not job failures: do not create
                # more remote jobs when their ids cannot be recorded safely.
                write_job_cache(job_cache_path, {
                    "pdf": str(pdf_path), "output": str(output_md_path), "jobId": job_id,
                    "batchId": batch_id, "model": model_name, "baseUrl": base_url,
                    "createdAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                })
                log_callback(tr('任务提交成功，jobId：{arg0}', arg0=job_id))
        if job_id:
            try:
                done_payload = poll_job_with_retries(
                    job_id=job_id, token=token, base_url=base_url, request_timeout=request_timeout,
                    poll_timeout=poll_timeout, poll_interval=poll_interval, stop_checker=stop_checker,
                    progress_callback=progress_callback, log_callback=log_callback,
                    manual_query_event=manual_query_event)
            except StopRequested:
                raise
            except Exception as exc:
                failure = exc
            else:
                break
        if stop_checker():
            raise StopRequested(tr('用户请求停止。')) from failure
        if job_id:
            retired_ids.add(job_id)
        discard_failed_job_cache(job_cache_path, job_id, log_callback)
        job_id = ""
        if generation >= JOB_MAX_RESUBMISSIONS:
            raise JobRecoverySkipped(tr('重新提交 {arg0} 次后仍异常，跳过文件：{arg1}；{arg2}',
                                        arg0=JOB_MAX_RESUBMISSIONS, arg1=pdf_path, arg2=failure)) from failure
        log_callback(tr('准备重新提交（{arg0}/{arg1}）：{arg2}；{arg3}',
                        arg0=generation + 1, arg1=JOB_MAX_RESUBMISSIONS, arg2=pdf_path.name, arg3=failure))
        wait_for_poll_interval(max(1.0, float(poll_interval)), stop_checker, manual_query_event)

    markdown, raw_data = save_result_resources(
        done_payload, output_md_path, raw_json_path, request_timeout, stop_checker=stop_checker
    )
    page_count = get_result_page_count(done_payload, pdf_path)
    too_short, word_count = markdown_is_too_short(markdown, page_count)
    raw_data["wordCountCheck"] = {
        "count": word_count,
        "pageCount": page_count,
        "minimumPerPage": MIN_WORDS_OR_CJK_PER_PAGE,
        "attempt": quality_attempt,
        "passed": not too_short,
    }
    raw_json_path.write_text(json.dumps(raw_data, ensure_ascii=False, indent=2), encoding="utf-8")
    log_callback(
        tr('字数检测（第 {arg0}/{arg1} 次）：{arg2} 词/汉字，{arg3} 页，平均 {arg4:.1f}/页。', arg0=quality_attempt, arg1=MAX_OCR_QUALITY_ATTEMPTS, arg2=word_count, arg3=page_count, arg4=word_count / page_count)
    )
    llm_review: Optional[dict[str, Any]] = None
    llm_has_problem = False
    if llm_review_enabled:
        log_callback(
            tr('LLM 转换质量核验（第 {arg0}/{arg1} 次）：正在使用 {arg2}。', arg0=quality_attempt, arg1=MAX_OCR_QUALITY_ATTEMPTS, arg2=llm_model)
        )
        try:
            llm_review = review_markdown_with_llm(
                markdown=markdown,
                filename=output_md_path.name,
                base_url=llm_base_url,
                api_key=llm_api_key,
                model=llm_model,
                timeout=request_timeout,
                stop_checker=stop_checker,
                prompts=prompts,
                response_callback=lambda index, total, content: log_callback(
                    tr('LLM 回答（分段 {arg0}/{arg1}）：\n{arg2}', arg0=index, arg1=total, arg2=content)
                ),
            )
            if stop_checker():
                raise StopRequested(tr('用户请求停止。'))
            llm_review["attempt"] = quality_attempt
            llm_has_problem = bool(llm_review.get("hasProblem"))
            review_path = output_md_path.with_suffix(".llm-review.json")
            review_path.write_text(
                json.dumps(llm_review, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            raw_data["llmReview"] = llm_review
        except StopRequested:
            raise
        except Exception as exc:
            raw_data["llmReviewError"] = str(exc)
            log_callback(tr('警告：LLM 核验调用失败，保留本次 OCR 结果：{arg0}', arg0=exc))
        raw_json_path.write_text(
            json.dumps(raw_data, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        if llm_review is not None:
            log_callback(
                tr('LLM 核验结论：')
                + (tr('发现疑似转换问题。') if llm_has_problem else tr('未发现明显转换问题。'))
            )

    if stop_checker():
        raise StopRequested(tr('用户请求停止。'))
    quality_failed = too_short or llm_has_problem
    if quality_failed and quality_attempt < MAX_OCR_QUALITY_ATTEMPTS:
        reasons = []
        if too_short:
            reasons.append(tr('平均每页少于 {arg0} 词/汉字', arg0=MIN_WORDS_OR_CJK_PER_PAGE))
        if llm_has_problem:
            reasons.append(tr('LLM 核验发现疑似转换问题'))
        log_callback(join_text(tr("、"), reasons) + tr('，准备删除旧结果后重新提交。'))
        removed = remove_quality_failed_artifacts(output_md_path, job_cache_path)
        log_callback(
            tr('已删除旧文件：') + ("、".join(str(path) for path in removed) if removed else tr('无残留文件'))
            + tr('；下一次将提交全新 OCR 任务。')
        )
        return process_one_pdf_async(
            pdf_path=pdf_path,
            output_md_path=output_md_path,
            output_root=output_root,
            token=token,
            model_name=model_name,
            base_url=base_url,
            request_timeout=request_timeout,
            poll_timeout=poll_timeout,
            poll_interval=poll_interval,
            overwrite=True,
            stop_checker=stop_checker,
            progress_callback=progress_callback,
            log_callback=log_callback,
            manual_query_event=manual_query_event,
            llm_review_enabled=llm_review_enabled,
            llm_base_url=llm_base_url,
            llm_api_key=llm_api_key,
            llm_model=llm_model,
            prompts=prompts,
            quality_attempt=quality_attempt + 1,
        )
    if quality_failed:
        raw_data["qualityWarning"] = OCR_QUALITY_WARNING
        if llm_has_problem:
            raw_data["llmQualityWarning"] = tr('LLM 核验连续三次发现疑似转换问题，请人工核验原件。')
        raw_json_path.write_text(json.dumps(raw_data, ensure_ascii=False, indent=2), encoding="utf-8")
        log_callback(tr('警告：{arg0}', arg0=tr(OCR_QUALITY_WARNING)))
    return markdown, raw_data


class PaddleOCRBatchGUI:
    def __init__(self, root: tk.Tk):
        self.root = root
        self._set_adaptive_window_size()

        self.app_version = APP_VERSION
        self.compiled_application = "__compiled__" in globals()
        self.config = load_config()
        set_language(self.config.ui_language)
        self.root.tk.call("::msgcat::mclocale", "en" if language() == "en" else "zh_cn")
        self.root.title(f"{tr(APP_NAME)} | {APP_VERSION}")
        self.log_history = []
        self.log_sizes = []
        self.log_characters = 0
        self.log_queue: queue.Queue[tuple[str, Any]] = queue.Queue()
        self.worker_thread: Optional[threading.Thread] = None
        self.check_thread: Optional[threading.Thread] = None
        self.repair_thread: Optional[threading.Thread] = None
        self.model_fetch_thread: Optional[threading.Thread] = None
        self.manual_check_thread: Optional[threading.Thread] = None
        self.background_jobs = {}
        self.closed = False
        self.stop_requested = False
        self.manual_query_event = threading.Event()

        self.input_var = tk.StringVar(value=self.config.input_dir)
        self.output_var = tk.StringVar(value=self.config.output_dir)
        self.model_var = tk.StringVar(value=self.config.model)
        self.follow_latest_var = tk.BooleanVar(value=self.config.follow_latest_ocr_model)
        self.recursive_var = tk.BooleanVar(value=self.config.recursive)
        self.preserve_var = tk.BooleanVar(value=self.config.preserve_subfolders)
        self.overwrite_var = tk.BooleanVar(value=self.config.overwrite)
        self.llm_review_var = tk.BooleanVar(value=self.config.llm_review_enabled)
        self.llm_base_url_var = tk.StringVar(value=self.config.llm_base_url or DEFAULT_LLM_BASE_URL)
        self.llm_api_key_var = tk.StringVar(value=self.config.llm_api_key)
        self.llm_model_var = tk.StringVar(value=self.config.llm_model)
        self.token_state_var = LocalizedVar(value=self.token_state_text())
        self.status_var = LocalizedVar(value=tr('准备就绪。'))
        self.file_progress_var = tk.DoubleVar(value=0)
        self.file_progress_text_var = LocalizedVar(value=tr('文件总进度：尚未开始'))
        self.page_progress_var = tk.DoubleVar(value=0)
        self.page_progress_text_var = LocalizedVar(value=tr('当前文件页数进度：未开始'))
        self.split_progress_text_var = LocalizedVar(value="")
        self.total_files = 0
        self.current_file_index = 0
        self.current_file_percent = 0.0
        self.completed_files = 0

        self._build_ui()
        self.root.bind("<Destroy>", self._closed, add="+")
        self._log_poll_id = self.root.after(100, self._poll_log_queue)

        # Translation-only users do not need an OCR token on application startup.

    def _set_adaptive_window_size(self) -> None:
        try:
            sw = self.root.winfo_screenwidth()
            sh = self.root.winfo_screenheight()
            width = min(max(int(sw * 0.72), 700), 1320, sw - 40)
            height = min(max(int(sh * 0.76), 520), 920, sh - 60)
            x = max((sw - width) // 2, 0)
            y = max((sh - height) // 2, 0)
            self.root.geometry(f"{width}x{height}+{x}+{y}")
        except Exception:
            self.root.geometry("1080x760")
        self.root.minsize(540, 420)

    def _closed(self, event):
        if event.widget == self.root:
            self.closed = True
            self.stop_requested = True
            timer = getattr(self, "_log_poll_id", None)
            if timer is not None:
                self.root.after_cancel(timer)
                self._log_poll_id = None

    def _update_in_progress(self):
        updates = getattr(self, "updates", None)
        return self.closed or bool(updates and (updates.handoff or updates.installing))

    def run_background(self, key, work, completed, failed=None):
        if self.closed or key in self.background_jobs:
            return False
        def worker():
            try:
                result, error = work(), None
            except Exception as exc:
                result, error = None, exc
            if not self.closed:
                self.log_queue.put(("ui_result", (key, completed, failed, result, error)))
        thread = threading.Thread(target=worker, daemon=True)
        self.background_jobs[key] = thread
        try:
            thread.start()
        except Exception:
            self.background_jobs.pop(key, None)
            raise
        return True

    def _guard_worker(self, *args):
        try:
            self._worker(*args)
        except Exception as exc:
            self.log_queue.put(("log", tr("后台任务失败：{arg0}", arg0=exc)))
            self.log_queue.put(("done", tr("后台任务失败：{arg0}", arg0=exc)))

    def token_state_text(self) -> str:
        return tr('已保存 Access Token/API Key') if self.config.token else tr('尚未保存 Access Token/API Key')

    def _build_ui(self) -> None:
        WorkspaceLayout(self, self.config.ocr_models, fetch_openai_compatible_models, check_openai_compatible_api,
                        APP_VERSION, resource_path(APP_ICON_PNG_NAME))
        self.log(tr('欢迎使用文献处理软件。选择文件夹即可开始；连接服务请打开偏好设置。'))
        self.log(tr('当前版本：{arg0}。OCR、翻译与质量检查的结果将在这里显示。', arg0=APP_VERSION))

    def select_ocr_model(self, event=None):
        if event is not None:  # A choice from the combobox pins that exact ID.
            self.follow_latest_var.set(False)
        if self.follow_latest_var.get():
            self.model_var.set(self.config.ocr_models[0])
        self.config.follow_latest_ocr_model = self.follow_latest_var.get()
        self.config.model = self.model_var.get()
        save_config(self.config)

    def refresh_ocr_models(self):
        if self._update_in_progress() or "ocr_models" in self.background_jobs:
            return

        def completed(result):
            models, source = result
            self.fetch_ocr_models_btn.state(["!disabled"])
            self.config.ocr_models = models
            self.model_combo.configure(values=models)
            if self.model_var.get() not in models:
                self.follow_latest_var.set(True)
            self.select_ocr_model()
            self.log(tr("已从 {arg0} 获取 {arg1} 个 OCR 模型，推荐 {arg2}。",
                        arg0=source, arg1=len(models), arg2=models[0]))

        def failed(error):
            self.fetch_ocr_models_btn.state(["!disabled"])
            self.log(tr("OCR 模型目录刷新失败，已保留当前列表和选择。{arg0}", arg0=error))

        latest_known = self.config.ocr_models[0]
        if self.run_background("ocr_models", lambda: fetch_ocr_models(latest_known), completed, failed):
            self.fetch_ocr_models_btn.state(["disabled"])
            self.log(tr("正在拉取 OCR 模型目录……"))

    def _refresh_file_progress_display(self) -> None:
        total = max(int(self.total_files), 0)
        if total <= 0:
            self.file_progress_var.set(0)
            self.file_progress_text_var.set(tr('文件总进度：尚未开始'))
            return

        index = min(max(int(self.current_file_index), 0), total)
        file_percent = min(max(float(self.current_file_percent), 0.0), 100.0)
        if index > 0:
            overall_percent = ((index - 1) + file_percent / 100.0) / total * 100.0
            self.file_progress_text_var.set(
                tr('文件总进度：共 {arg0} 个文件，正在处理第 {arg1} 个，整体进度 {arg2:.2f}%', arg0=total, arg1=index, arg2=overall_percent)
            )
        else:
            overall_percent = min(max(self.completed_files / total * 100.0, 0.0), 100.0)
            self.file_progress_text_var.set(
                tr('文件总进度：共 {arg0} 个文件，尚未开始处理，整体进度 {arg1:.2f}%', arg0=total, arg1=overall_percent)
            )
        self.file_progress.config(mode="determinate", maximum=100)
        self.file_progress_var.set(overall_percent)

    def ask_token_if_missing(self) -> None:
        if not self.config.token:
            self.set_token()

    def set_token(self) -> None:
        value = simpledialog.askstring(
            "Access Token/API Key",
            tr('请输入 PaddleOCR official API 的 Access Token/API Key：\n\n这里会把它保存到本机用户配置文件，之后不用重复输入。'),
            show="*",
            parent=self.root,
        )
        if value:
            self.config.token = value.strip()
            self.token_state_var.set(self.token_state_text())
            self.save_current_config()
            self.log(tr('已保存 Access Token/API Key。'))

    def clear_token(self) -> None:
        if messagebox.askyesno(tr('确认'), tr('确定清除已保存的 Access Token/API Key 吗？'), parent=self.root):
            self.config.token = ""
            self.token_state_var.set(self.token_state_text())
            self.save_current_config()
            self.log(tr('已清除 Access Token/API Key。'))

    def check_api_key(self) -> None:
        if self._update_in_progress():
            return
        self.save_current_config()
        if not self.config.token:
            self.set_token()
        if not self.config.token:
            messagebox.showerror(tr('缺少 Token'), tr('未输入 Access Token/API Key。'), parent=self.root)
            return
        if self.check_thread and self.check_thread.is_alive():
            messagebox.showwarning(tr('正在检测'), tr('当前已经有 API Key 检测任务在运行。'), parent=self.root)
            return
        self.status_var.set(tr('正在检测 API Key 是否有效……'))
        self.log(tr('开始检测 API Key 是否有效。'))
        self.check_thread = threading.Thread(target=self._check_api_key_worker,
            args=((self.config.token, self.config.base_url),), daemon=True)
        self.check_thread.start()

    def _check_api_key_worker(self, connection=None) -> None:
        connection = connection or (self.config.token, self.config.base_url)
        try:
            ok, msg, payload = validate_access_token(*connection, stop_checker=lambda: self.closed)
        except StopRequested:
            return
        except Exception as exc:
            ok, msg, payload = False, tr('检测请求失败：{arg0}', arg0=exc), {}
        if not self.closed:
            self.log_queue.put(("keycheck", {"ok": ok, "msg": msg, "payload": payload, "connection": connection}))

    def fetch_llm_models(self) -> None:
        if self._update_in_progress():
            return
        self.save_current_config()
        if not self.config.llm_api_key:
            messagebox.showerror(tr('缺少 API Key'), tr('请先填写 LLM API Key。'), parent=self.root)
            return
        if self.model_fetch_thread and self.model_fetch_thread.is_alive():
            return
        self.fetch_models_btn.config(state="disabled")
        self.status_var.set(tr('正在拉取 LLM 模型列表……'))
        self.model_fetch_thread = threading.Thread(target=self._fetch_llm_models_worker,
            args=((self.config.llm_base_url, self.config.llm_api_key),), daemon=True)
        self.model_fetch_thread.start()

    def _fetch_llm_models_worker(self, connection=None) -> None:
        connection = connection or (self.config.llm_base_url, self.config.llm_api_key)
        try:
            result = {"models": fetch_openai_compatible_models(*connection, stop=lambda: self.closed)}
        except Exception as exc:
            result = {"error": str(exc)}
        if not self.closed:
            self.log_queue.put(("llm_models", {**result, "connection": connection}))

    def test_llm_api(self) -> None:
        if self._update_in_progress():
            return
        self.save_current_config()
        if not self.config.llm_api_key or not self.config.llm_model:
            messagebox.showerror(
                tr('LLM 配置不完整'), tr('请先填写 LLM API Key 并选择或输入模型。'), parent=self.root
            )
            return
        if self.check_thread and self.check_thread.is_alive():
            messagebox.showwarning(tr('正在检测'), tr('已有 API 检测任务正在运行。'), parent=self.root)
            return
        self.test_llm_api_btn.config(state="disabled")
        self.status_var.set(tr('正在测试 LLM API 连通性……'))
        self.log(tr('开始测试 LLM API、API Key 和所选模型。'))
        self.check_thread = threading.Thread(target=self._test_llm_api_worker,
            args=((self.config.llm_base_url, self.config.llm_api_key, self.config.llm_model),), daemon=True)
        self.check_thread.start()

    def _test_llm_api_worker(self, connection=None) -> None:
        connection = connection or (self.config.llm_base_url, self.config.llm_api_key, self.config.llm_model)
        try:
            result = {"reply": check_openai_compatible_api(*connection, stop=lambda: self.closed)}
        except Exception as exc:
            result = {"error": str(exc)}
        if not self.closed:
            self.log_queue.put(("llm_api_test", {**result, "connection": connection}))

    def _choose_markdown_files(self, title: str) -> list[Path]:
        initial = self.output_var.get() or self.input_var.get() or str(Path.home() / "Desktop")
        paths = filedialog.askopenfilenames(
            title=title,
            initialdir=initial,
            filetypes=[("Markdown", "*.md"), ("All files", "*.*")],
            parent=self.root,
        )
        return [Path(path) for path in paths]

    def manual_wordcount_check(self) -> None:
        if self._update_in_progress():
            return
        paths = self._choose_markdown_files(tr('选择要手动进行字数检验的 Markdown'))
        if not paths:
            return
        def finished(results):
            lines = []
            for result in results:
                conclusion = tr('有问题') if result["hasProblem"] else tr('通过')
                lines.append(
                    tr('{arg0}：{arg1}；{arg2} 词/汉字，{arg3} 页，最低 {arg4}。', arg0=Path(result['path']).name, arg1=conclusion, arg2=result['count'], arg3=result['pageCount'], arg4=result['minimum'])
                )
            summary = join_text("\n", lines)
            self.log(tr('手动字数检验完成：\n') + summary)
            messagebox.showinfo(tr('手动字数检验'), summary, parent=self.root)

        self.status_var.set(tr("正在后台扫描或检查文件……"))
        self.run_background("wordcount", lambda: [manually_check_markdown_wordcount(path) for path in paths], finished)

    def manual_llm_check(self) -> None:
        self.save_current_config()
        if not self.config.llm_api_key or not self.config.llm_model:
            messagebox.showerror(
                tr('LLM 配置不完整'), tr('请先填写 LLM API Key 并选择或输入模型。'), parent=self.root
            )
            return
        if self.manual_check_thread is not None:
            messagebox.showwarning(tr('正在检验'), tr('已有手动 LLM 检验正在运行。'), parent=self.root)
            return
        if self.literature.busy() or self.worker_thread is not None:
            messagebox.showwarning(tr('正在运行'), tr('请等待当前 OCR / 翻译任务完成。'), parent=self.root)
            return
        paths = self._choose_markdown_files(tr('选择要手动进行 LLM 检验的 Markdown'))
        if not paths:
            return
        self.status_var.set(tr('正在进行手动 LLM 检验……'))
        self.manual_automatic = self.literature.force_auto.get()
        self.stop_requested = False
        self.stop_btn.configure(state="normal")
        from dataclasses import replace
        self.manual_check_thread = threading.Thread(
            target=self._manual_llm_check_worker,
            args=(paths, replace(self.config), self.literature.prompt_snapshot()), daemon=True
        )
        try:
            self.manual_check_thread.start()
        except RuntimeError as exc:
            self.manual_check_thread = None
            self.stop_btn.configure(state="disabled")
            message = tr("后台任务失败：{arg0}", arg0=exc)
            self.status_var.set(message)
            self.log(message)

    def _manual_llm_check_worker(self, paths: list[Path], config=None, prompts=None) -> None:
        config = config or self.config
        results = []
        for path in paths:
            if self.stop_requested:
                break
            try:
                review = review_markdown_with_llm(
                    path.read_text(encoding="utf-8"), path.name,
                    config.llm_base_url, config.llm_api_key,
                    config.llm_model, config.request_timeout,
                    stop_checker=lambda: self.stop_requested,
                    prompts=prompts,
                    response_callback=lambda index, total, content: self.log_queue.put(
                        ("log", tr('LLM 回答（分段 {arg0}/{arg1}）：\n{arg2}', arg0=index, arg1=total, arg2=content))
                    ),
                )
                if self.stop_requested:
                    break
                report_path = path.with_suffix(".llm-review.json")
                report_path.write_text(json.dumps(review, ensure_ascii=False, indent=2), encoding="utf-8")
                results.append({"path": str(path), "review": review, "report": str(report_path)})
            except StopRequested:
                break
            except Exception as exc:
                results.append({"path": str(path), "error": str(exc)})
        self.log_queue.put(("manual_llm_done", (results, self.stop_requested)))

    def repair_json_to_md(self) -> None:
        if self._update_in_progress():
            return
        if self.repair_thread and self.repair_thread.is_alive():
            messagebox.showwarning(tr('正在修复'), tr('当前已经有 JSON 修复任务在运行。'), parent=self.root)
            return
        initial = self.output_var.get() or self.input_var.get() or str(Path.home() / "Desktop")
        paths = filedialog.askopenfilenames(
            title=tr('选择要修复的 PaddleOCR JSON/JSONL 文件'),
            initialdir=initial,
            filetypes=[
                ("JSON / JSONL", "*.json *.jsonl"),
                ("Raw JSON", "*.raw.json"),
                ("All files", "*.*"),
            ],
            parent=self.root,
        )
        if not paths:
            return
        out_dir = filedialog.askdirectory(
            title=tr('选择修复后的 Markdown 输出文件夹'),
            initialdir=self.output_var.get() or str(Path(paths[0]).parent),
            parent=self.root,
        )
        if not out_dir:
            return
        self.status_var.set(tr('正在修复 JSON 为 Markdown……'))
        self.log(tr('开始修复 {arg0} 个 JSON/JSONL 文件为 Markdown。', arg0=len(paths)))
        self.repair_thread = threading.Thread(
            target=self._repair_json_worker,
            args=([Path(p) for p in paths], Path(out_dir)),
            daemon=True,
        )
        self.repair_thread.start()

    def _repair_json_worker(self, paths: list[Path], output_dir: Path) -> None:
        ok = 0
        failed = 0
        outputs: list[str] = []
        for path in paths:
            try:
                out_path = repair_json_file_to_markdown(path, output_dir)
                ok += 1
                outputs.append(str(out_path))
                self.log_queue.put(("log", tr('修复完成：{arg0} -> {arg1}', arg0=path, arg1=out_path)))
            except Exception as e:
                failed += 1
                self.log_queue.put(("log", tr('修复失败：{arg0}\n{arg1}', arg0=path, arg1=e)))
                try:
                    err_path = output_dir / f"{path.stem}.repair_error.txt"
                    err_path.write_text(traceback.format_exc(), encoding="utf-8")
                except Exception:
                    pass
        summary = tr('JSON修复结束：成功 {arg0}，失败 {arg1}。输出目录：{arg2}', arg0=ok, arg1=failed, arg2=output_dir)
        self.log_queue.put(("repair_done", {"summary": summary, "outputs": outputs}))

    def show_config_path(self) -> None:
        msg = tr('配置文件位置：\n{arg0}', arg0=CONFIG_PATH)
        self.log(msg)
        messagebox.showinfo(tr('配置位置'), msg, parent=self.root)

    def choose_input_dir(self) -> None:
        initial = self.input_var.get() or str(Path.home() / "Desktop")
        path = filedialog.askdirectory(title=tr('选择PDF输入文件夹'), initialdir=initial)
        if path:
            self.input_var.set(path)
            if not self.output_var.get():
                self.output_var.set(str(Path(path) / "_markdown_output"))
            self.save_current_config()

    def choose_output_dir(self) -> None:
        initial = self.output_var.get() or self.input_var.get() or str(Path.home() / "Desktop")
        path = filedialog.askdirectory(title=tr('选择Markdown输出文件夹'), initialdir=initial)
        if path:
            self.output_var.set(path)
            self.save_current_config()

    def open_output_dir(self) -> None:
        if self._update_in_progress():
            return
        path = Path(self.output_var.get().strip() or str(Path.home()))
        def work():
            path.mkdir(parents=True, exist_ok=True)
            try:
                os.startfile(str(path))  # type: ignore[attr-defined]
                return True
            except Exception:
                return False
        def completed(opened):
            if not opened:
                messagebox.showinfo(tr('输出文件夹'), str(path), parent=self.root)
        self.run_background("open_output", work, completed)

    def save_current_config(self) -> None:
        self.config.input_dir = self.input_var.get().strip()
        self.config.output_dir = self.output_var.get().strip()
        self.config.model = self.model_var.get().strip() or DEFAULT_MODEL
        self.config.recursive = bool(self.recursive_var.get())
        self.config.preserve_subfolders = bool(self.preserve_var.get())
        self.config.overwrite = bool(self.overwrite_var.get())
        self.config.llm_review_enabled = bool(self.llm_review_var.get())
        self.config.llm_base_url = self.llm_base_url_var.get().strip() or DEFAULT_LLM_BASE_URL
        self.config.llm_api_key = self.llm_api_key_var.get().strip()
        self.config.llm_model = self.llm_model_var.get().strip()
        if not self.config.base_url:
            self.config.base_url = DEFAULT_BASE_URL
        self.config.literature = self.literature.config_data()
        self.config.ui_language = language()
        save_config(self.config)

    def validate_paths(self) -> tuple[Path, Path]:
        input_dir = Path(self.input_var.get().strip())
        output_dir = Path(self.output_var.get().strip())
        if not input_dir.exists() or not input_dir.is_dir():
            raise ValueError(tr('请选择有效的 PDF 输入文件夹。'))
        if not self.output_var.get().strip():
            raise ValueError(tr('请选择 Markdown 输出文件夹。'))
        output_dir.mkdir(parents=True, exist_ok=True)
        return input_dir, output_dir

    def scan_pdfs(self) -> None:
        if self._update_in_progress():
            return
        source = self.input_var.get().strip()
        recursive = self.recursive_var.get()
        self.status_var.set(tr("正在后台扫描或检查文件……"))
        def work():
            root = Path(source).expanduser().resolve()
            if not source or not root.is_dir():
                raise ValueError(tr("请选择有效的 PDF 输入文件夹。"))
            paths = find_pdf_files(root, recursive, lambda: self.closed)
            _, oversized = split_oversized_pdfs(paths, stop_checker=lambda: self.closed)
            return paths, oversized
        def finished(result):
            paths, oversized = result
            message = tr('扫描完成：发现 {arg0} 个 PDF；其中超过 50MB、将自动拆分 {arg1} 个。', arg0=len(paths), arg1=len(oversized))
            self.log(message)
            self.status_var.set(message)
        self.run_background("pdf_scan", work, finished)

    def start_batch(self) -> None:
        if "pdf_prepare" in self.background_jobs or self.literature.busy():
            messagebox.showwarning(tr('正在运行'), tr('请等待当前翻译任务完成。'), parent=self.root)
            return
        if self.worker_thread is not None:
            messagebox.showwarning(tr('正在运行'), tr('当前已有批处理任务在运行。'), parent=self.root)
            return

        self.save_current_config()
        try:
            self.literature.snapshot = self.literature.make_snapshot(self.literature.auto_translate.get())
        except Exception as exc:
            messagebox.showerror(tr('翻译 / GitHub 配置不完整'), str(exc), parent=self.root)
            return
        if not self.config.token:
            self.set_token()
            if not self.config.token:
                messagebox.showerror(tr('缺少 Token'), tr('未输入 Access Token/API Key，无法调用在线 API。'), parent=self.root)
                return
        if self.config.llm_review_enabled and (
            not self.config.llm_api_key or not self.config.llm_model
        ):
            messagebox.showerror(
                tr('LLM 配置不完整'),
                tr('已启用 LLM 核验，请填写 API Key 并选择或输入模型。'),
                parent=self.root,
            )
            return

        source, destination = self.input_var.get().strip(), self.output_var.get().strip()
        recursive = self.recursive_var.get()
        # Configuration is fixed before scanning; later preference edits affect the next task.
        from dataclasses import replace
        config = replace(self.config)
        snapshot = self.literature.snapshot
        self.stop_requested = False
        self.start_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")
        self.status_var.set(tr("正在后台扫描或检查文件……"))
        def work():
            input_dir, output_dir = Path(source).expanduser().resolve(), Path(destination).expanduser().resolve()
            if not source or not input_dir.is_dir():
                raise ValueError(tr("请选择有效的 PDF 输入文件夹。"))
            if not destination:
                raise ValueError(tr("请选择 Markdown 输出文件夹。"))
            output_dir.mkdir(parents=True, exist_ok=True)
            pdfs = find_pdf_files(input_dir, recursive, lambda: self.stop_requested or self.closed)
            if not pdfs:
                raise ValueError(tr("输入文件夹中没有找到 PDF 文件。"))
            _, sizes = split_oversized_pdfs(pdfs, stop_checker=lambda: self.stop_requested or self.closed)
            oversized = [path for path, _size in sizes]
            if oversized and (PdfReader is None or PdfWriter is None):
                raise ValueError(tr("缺少自动拆分组件"))
            return pdfs, input_dir, output_dir, oversized
        def finished(result):
            if self.stop_requested:
                self.start_btn.configure(state="normal")
                self.stop_btn.configure(state="disabled")
                self.status_var.set(tr("已停止。"))
                return
            self._begin_prepared_batch(result, config, snapshot)
        def failed(exc):
            self.start_btn.configure(state="normal")
            self.stop_btn.configure(state="disabled")
            if isinstance(exc, StopRequested):
                self.status_var.set(tr("已停止。"))
                return
            self.log(tr("后台任务失败：{arg0}", arg0=exc))
            self.status_var.set(tr("后台任务失败：{arg0}", arg0=exc))
        self.run_background("pdf_prepare", work, finished, failed)

    def _begin_prepared_batch(self, result, config, snapshot):
        pdfs, input_dir, output_dir, oversized = result
        self.literature.snapshot = snapshot
        msg = (
            tr('即将处理 {arg0} 个 PDF。\n其中超过 50MB、将自动拆分：{arg1} 个。\n\n输入：{arg2}\n输出：{arg3}\n模型：{arg4}\n\nLLM 核验：{arg5}\n\n大文件将按页拆分为约 45MB 的分段，逐段 OCR 后合并为一个 .md 和一个 .json。是否继续？', arg0=len(pdfs), arg1=len(oversized), arg2=input_dir, arg3=output_dir, arg4=config.model, arg5=tr('启用（{arg0}）', arg0=config.llm_model) if config.llm_review_enabled else tr('未启用'))
        )
        if not snapshot.get("force_auto") and not messagebox.askyesno(tr('确认开始'), msg, parent=self.root):
            self.start_btn.configure(state="normal")
            self.stop_btn.configure(state="disabled")
            return

        self.stop_requested = False
        self.literature.cancel_event.clear()
        self.manual_query_event.clear()
        self.start_btn.config(state="disabled")
        self.literature.start_button.config(state="disabled")
        self.manual_query_btn.config(state="normal")
        self.stop_btn.config(state="normal")
        self.total_files = len(pdfs)
        self.current_file_index = 0
        self.current_file_percent = 0.0
        self.completed_files = 0
        self.file_progress.config(maximum=100, value=0)
        self.file_progress_var.set(0)
        self.file_progress_text_var.set(
            tr('文件总进度：共 {arg0} 个文件，尚未开始处理，整体进度 0.00%', arg0=len(pdfs))
        )
        self.page_progress_var.set(0)
        self.page_progress_text_var.set(tr('当前文件页数进度：未开始'))
        self.split_progress_text_var.set("")
        self.split_progress_label.grid_remove()
        self.status_var.set(tr('批处理开始。'))

        args = (
            pdfs, input_dir, output_dir, config.token, config.model,
            config.base_url or DEFAULT_BASE_URL, config.preserve_subfolders, config.overwrite,
            config.request_timeout, config.poll_timeout, config.poll_interval,
            config.llm_review_enabled, config.llm_base_url,
            config.llm_api_key, config.llm_model, snapshot.get("prompts"),
        )
        self.worker_thread = threading.Thread(target=self._guard_worker, args=args, daemon=True)
        try:
            self.worker_thread.start()
        except RuntimeError as exc:
            self.log_queue.put(("done", tr("后台任务失败：{arg0}", arg0=exc)))

    def manual_query_current_result(self) -> None:
        if not (self.worker_thread and self.worker_thread.is_alive()):
            messagebox.showwarning(tr('没有运行中的任务'), tr('当前没有正在运行的 OCR 批处理任务。'), parent=self.root)
            return
        self.manual_query_event.set()
        self.log(tr('已手动触发一次查询：将跳过等待时间，立即查询当前任务状态。'))
        self.status_var.set(tr('已触发手动查询，等待接口返回。'))

    def request_stop(self) -> None:
        translation = self.literature
        if translation.scanning or (translation.thread and translation.thread.is_alive()):
            translation.stop()
            return

        preparing = "pdf_prepare" in self.background_jobs
        converting = self.worker_thread and self.worker_thread.is_alive()
        checking = self.manual_check_thread and self.manual_check_thread.is_alive()
        if self.stop_requested or not (preparing or converting or checking):
            return
        if converting and not messagebox.askyesno(
            tr('确认停止转换'),
            tr('确定要停止当前批量转换吗？程序会结束 LLM 等待并停止后续处理。已提交的 PaddleOCR 任务可凭保存的 jobId 继续查询。'),
            parent=self.root,
            icon="warning",
        ):
            self.log(tr('已取消停止操作，任务继续运行。'))
            return

        self.stop_requested = True
        message = tr('已请求停止；正在结束等待，不再处理后续文件。')
        self.log(message)
        self.status_var.set(message)
        self.manual_query_btn.configure(state="disabled")
        self.stop_btn.configure(state="disabled")

    def _worker(
        self,
        pdfs: list[Path],
        input_dir: Path,
        output_dir: Path,
        token: str,
        model_name: str,
        base_url: str,
        preserve_subfolders: bool,
        overwrite: bool,
        request_timeout: float,
        poll_timeout: float,
        poll_interval: float,
        llm_review_enabled: bool,
        llm_base_url: str,
        llm_api_key: str,
        llm_model: str,
        prompts=None,
    ) -> None:
        start_time = datetime.now()
        ok = 0
        skipped = 0
        failed = 0
        split_count = 0
        quality_warning_count = 0
        existing: set[Path] = set()
        log_path = output_dir / LOG_FILE_NAME

        def write_log_line(line: str) -> None:
            with log_path.open("a", encoding="utf-8") as f:
                f.write(line + "\n")

        def log_callback(message: str) -> None:
            self.log_queue.put(("log", message))

        def stop_checker() -> bool:
            return bool(self.stop_requested)

        def progress_callback(state: str, done_pages: int, total_pages: int, percent: float, message: str) -> None:
            self.log_queue.put(("page_progress", (state, done_pages, total_pages, percent, message)))

        def segment_progress_callback(completed_segments: int, total_segments: int) -> None:
            self.log_queue.put(("split_progress", (completed_segments, total_segments)))

        write_log_line("=" * 80)
        write_log_line(tr('开始时间：{arg0:%Y-%m-%d %H:%M:%S}', arg0=start_time))
        write_log_line(tr('程序版本：{arg0}', arg0=APP_VERSION))
        write_log_line(tr('输入目录：{arg0}', arg0=input_dir))
        write_log_line(tr('输出目录：{arg0}', arg0=output_dir))
        write_log_line(tr('模型：{arg0}', arg0=model_name))
        write_log_line(f"Base URL：{base_url}")
        write_log_line(tr('PDF数量：{arg0}', arg0=len(pdfs)))
        write_log_line(tr('LLM核验：{arg0}', arg0=tr('启用，模型=') + llm_model if llm_review_enabled else tr('未启用')))

        for index, pdf in enumerate(pdfs, start=1):
            if self.stop_requested:
                self.log_queue.put(("log", tr('用户请求停止，批处理已中止。')))
                break

            out_path = output_dir / (safe_filename(pdf.stem) + ".md")
            try:
                out_path = build_output_path(pdf, input_dir, output_dir, preserve_subfolders, existing)
                self.log_queue.put(("file_start", (index, len(pdfs), pdf.name)))
                self.log_queue.put(("status", tr('正在处理 {arg0}/{arg1}：{arg2}', arg0=index, arg1=len(pdfs), arg2=pdf.name)))
                self.log_queue.put(("page_progress", ("new", 0, 0, 0.0, tr('当前文件页数进度：等待提交'))))
                self.log_queue.put(("split_progress", (0, 0)))
                self.log_queue.put(("log", tr('[{arg0}/{arg1}] 开始：{arg2}', arg0=index, arg1=len(pdfs), arg2=pdf)))

                size_mb = get_file_size_mb(pdf)
                large_final_json = out_path.with_suffix(".json")
                output_complete = out_path.exists() and out_path.stat().st_size > 0
                if size_mb > MAX_LOCAL_UPLOAD_MB:
                    output_complete = output_complete and large_final_json.exists() and large_final_json.stat().st_size > 0

                if output_complete and not overwrite:
                    skipped += 1
                    self.log_queue.put(("log", tr('跳过：输出已存在且完整 {arg0}', arg0=out_path)))
                    write_log_line(tr('SKIP\t{arg0}\t{arg1}\t输出已存在', arg0=pdf, arg1=out_path))
                    self.log_queue.put(("file_progress", index))
                    continue

                if size_mb > MAX_LOCAL_UPLOAD_MB:
                    split_count += 1
                    self.log_queue.put(("log", tr('检测到大文件 {arg0:.2f}MB，开始自动拆分：{arg1}', arg0=size_mb, arg1=pdf.name)))
                    markdown, raw_data = process_split_pdf_async(
                        pdf_path=pdf, output_md_path=out_path, output_root=output_dir, token=token,
                        model_name=model_name, base_url=base_url, request_timeout=request_timeout,
                        poll_timeout=poll_timeout, poll_interval=poll_interval, overwrite=overwrite,
                        stop_checker=stop_checker, progress_callback=progress_callback,
                        segment_progress_callback=segment_progress_callback,
                        log_callback=log_callback, manual_query_event=self.manual_query_event,
                        llm_review_enabled=llm_review_enabled, llm_base_url=llm_base_url,
                        llm_api_key=llm_api_key, llm_model=llm_model, prompts=prompts,
                    )
                    write_log_line(f"OK_SPLIT\t{pdf}\t{out_path}\t{out_path.with_suffix('.json')}")
                else:
                    markdown, raw_data = process_one_pdf_async(
                        pdf_path=pdf, output_md_path=out_path, output_root=output_dir, token=token,
                        model_name=model_name, base_url=base_url, request_timeout=request_timeout,
                        poll_timeout=poll_timeout, poll_interval=poll_interval, overwrite=overwrite,
                        stop_checker=stop_checker, progress_callback=progress_callback,
                        log_callback=log_callback, manual_query_event=self.manual_query_event,
                        llm_review_enabled=llm_review_enabled, llm_base_url=llm_base_url,
                        llm_api_key=llm_api_key, llm_model=llm_model, prompts=prompts,
                    )
                    write_log_line(f"OK\t{pdf}\t{out_path}")
                if any(
                    item.get("qualityWarning") == OCR_QUALITY_WARNING
                    for item in iter_dicts(raw_data)
                ):
                    quality_warning_count += 1
                try:
                    self.literature.after_ocr(out_path, output_dir, raw_data, markdown)
                except ProcessingCancelled as exc:
                    raise StopRequested(str(exc)) from exc
                except Exception as exc:
                    self.log_queue.put(("log", tr('OCR 已保存，但后续文献处理失败：{arg0}；{arg1}', arg0=out_path, arg1=exc)))
                    write_log_line(f"POSTPROCESS_FAIL\t{out_path}\t{exc}")
                    failed += 1
                    self.log_queue.put(("file_progress", index))
                    continue
                ok += 1
                self.log_queue.put(("log", tr('完成：{arg0}', arg0=out_path)))
            except StopRequested as e:
                self.log_queue.put(("log", tr('已停止：{arg0}', arg0=e)))
                write_log_line(f"STOP\t{pdf}\t{out_path}\t{e}")
                break
            except JobRecoverySkipped as e:
                skipped += 1
                self.log_queue.put(("log", tr('跳过：{arg0}\n{arg1}', arg0=pdf, arg1=e)))
                write_log_line(f"SKIP_JOB_RECOVERY\t{pdf}\t{out_path}\t{e}")
            except QueueFullSkipped as e:
                skipped += 1
                self.log_queue.put(("log", tr('跳过：{arg0}\n{arg1}', arg0=pdf, arg1=e)))
                write_log_line(f"SKIP_QUEUE_FULL\t{pdf}\t{out_path}\t{e}")
            except Exception as e:
                failed += 1
                err = "".join(traceback.format_exception_only(type(e), e)).strip()
                self.log_queue.put(("log", tr('失败：{arg0}\n{arg1}', arg0=pdf, arg1=err)))
                write_log_line(f"FAIL\t{pdf}\t{out_path}\t{err}")
                err_path = out_path.with_suffix(".error.txt")
                try:
                    err_path.parent.mkdir(parents=True, exist_ok=True)
                    err_path.write_text(traceback.format_exc(), encoding="utf-8")
                except Exception:
                    pass

            self.log_queue.put(("file_progress", index))

        end_time = datetime.now()
        elapsed = end_time - start_time
        summary = (
            tr('批处理结束：成功 {arg0}，跳过 {arg1}，失败 {arg2}，自动拆分大文件 {arg3} 个，耗时 {arg4}。日志：{arg5}', arg0=ok, arg1=skipped, arg2=failed, arg3=split_count, arg4=elapsed, arg5=log_path)
        )
        if quality_warning_count:
            summary += tr(' 警告：{arg0}（{arg1} 个文件）', arg0=tr(OCR_QUALITY_WARNING), arg1=quality_warning_count)
        if self.stop_requested:
            summary = tr("已停止。") + " " + summary
        write_log_line(tr('结束时间：{arg0:%Y-%m-%d %H:%M:%S}', arg0=end_time))
        write_log_line(summary)
        self.log_queue.put(("done", summary))

    def _stale_service_result(self, payload, current):
        connection = payload.get("connection")
        if connection is None or tuple(connection) == tuple(current):
            return False
        message = tr('服务设置已变更，已忽略旧请求结果。')
        self.status_var.set(message)
        self.log(message)
        return True

    def _poll_log_queue(self) -> None:
        timer = getattr(self, "_log_poll_id", None)
        if timer is not None:
            self.root.after_cancel(timer)
            self._log_poll_id = None
        if self.closed:
            return
        try:
            for typ, payload in drain_events(self.log_queue):
                if self.closed:
                    break
                if typ == "ui_result":
                    key, completed, failed, result, error = payload
                    self.background_jobs.pop(key, None)
                    if error is None:
                        completed(result)
                    elif failed:
                        failed(error)
                    else:
                        message = tr("后台任务失败：{arg0}", arg0=error)
                        self.status_var.set(message)
                        self.log(message)
                elif typ == "log":
                    self.log(payload)
                elif typ == "status":
                    self.status_var.set(payload)
                elif typ == "file_start":
                    index, total, _filename = payload
                    self.total_files = int(total)
                    self.current_file_index = int(index)
                    self.completed_files = max(int(index) - 1, 0)
                    self.current_file_percent = 0.0
                    self._refresh_file_progress_display()
                elif typ == "file_progress":
                    completed = int(payload)
                    self.completed_files = completed
                    self.current_file_index = min(max(completed, 1), self.total_files) if self.total_files else 0
                    self.current_file_percent = 100.0
                    self._refresh_file_progress_display()
                elif typ == "page_progress":
                    state, done_pages, total_pages, percent, message = payload
                    if total_pages and total_pages > 0:
                        self.page_progress.config(mode="determinate", maximum=100)
                        self.page_progress_var.set(float(percent))
                        self.page_progress_text_var.set(tr('当前文件页数进度：{arg0}/{arg1} 页，{arg2:.2f}%', arg0=done_pages, arg1=total_pages, arg2=percent))
                        self.current_file_percent = float(percent)
                    elif state in {"pending", "new"}:
                        self.page_progress.config(mode="determinate", maximum=100)
                        self.page_progress_var.set(0)
                        self.page_progress_text_var.set(tr('当前文件页数进度：{arg0}', arg0=message))
                        self.current_file_percent = 0.0
                    elif state == "done":
                        self.page_progress.config(mode="determinate", maximum=100)
                        self.page_progress_var.set(100)
                        self.page_progress_text_var.set(tr('当前文件页数进度：100.00%'))
                        self.current_file_percent = 100.0
                    else:
                        self.page_progress_text_var.set(tr('当前文件页数进度：{arg0}', arg0=message))
                    self._refresh_file_progress_display()
                elif typ == "split_progress":
                    completed_segments, total_segments = payload
                    if int(total_segments) > 0:
                        self.split_progress_text_var.set(
                            tr('大文件分段进度：当前文件已处理 {arg0}/{arg1} 段', arg0=int(completed_segments), arg1=int(total_segments))
                        )
                        self.split_progress_label.grid()
                    else:
                        self.split_progress_text_var.set("")
                        self.split_progress_label.grid_remove()
                elif typ == "keycheck":
                    if self._stale_service_result(payload, (self.config.token, self.config.base_url)):
                        continue
                    ok = bool(payload.get("ok"))
                    msg = payload.get("msg") or ""
                    self.log(msg)
                    self.status_var.set(msg)
                    if ok:
                        messagebox.showinfo(tr('API Key 检测'), msg, parent=self.root)
                    else:
                        messagebox.showerror(tr('API Key 检测'), msg, parent=self.root)
                elif typ == "llm_models":
                    self.fetch_models_btn.config(state="normal")
                    if self._stale_service_result(payload, (
                            self.llm_base_url_var.get().strip() or DEFAULT_LLM_BASE_URL,
                            self.llm_api_key_var.get().strip())):
                        continue
                    error = payload.get("error")
                    if error:
                        self.status_var.set(tr('拉取 LLM 模型列表失败。'))
                        self.log(tr('拉取 LLM 模型列表失败：{arg0}', arg0=error))
                        messagebox.showerror(tr('拉取模型失败'), str(error), parent=self.root)
                    else:
                        models = list(payload.get("models") or [])
                        self.llm_model_combo.configure(values=models)
                        if models and self.llm_model_var.get() not in models:
                            self.llm_model_var.set(models[0])
                        self.save_current_config()
                        msg = tr('已拉取 {arg0} 个 LLM 模型。', arg0=len(models))
                        self.status_var.set(msg)
                        self.log(msg)
                elif typ == "llm_api_test":
                    self.test_llm_api_btn.config(state="normal")
                    if self._stale_service_result(payload, (
                            self.llm_base_url_var.get().strip() or DEFAULT_LLM_BASE_URL,
                            self.llm_api_key_var.get().strip(), self.llm_model_var.get().strip())):
                        continue
                    error = payload.get("error")
                    if error:
                        msg = tr('LLM API 测试失败：{arg0}', arg0=error)
                        self.status_var.set(msg)
                        self.log(msg)
                        messagebox.showerror(tr('LLM API 测试'), msg, parent=self.root)
                    else:
                        reply = str(payload.get("reply") or "")
                        msg = tr('LLM API 测试成功。模型回复：{arg0}', arg0=reply)
                        self.status_var.set(msg)
                        self.log(msg)
                        messagebox.showinfo(tr('LLM API 测试'), msg, parent=self.root)
                elif typ == "manual_llm_done":
                    results, stopped = payload
                    self.manual_check_thread = None
                    self.stop_btn.configure(state="disabled")
                    lines = []
                    for item in results:
                        name = Path(item["path"]).name
                        if item.get("error"):
                            lines.append(tr('{arg0}：检验失败；{arg1}', arg0=name, arg1=item['error']))
                        else:
                            conclusion = tr('发现疑似转换问题') if item["review"]["hasProblem"] else tr('未发现明显问题')
                            lines.append(tr('{arg0}：{arg1}；报告：{arg2}', arg0=name, arg1=conclusion, arg2=item['report']))
                    summary = join_text("\n", lines)
                    message = tr('手动 LLM 检验已停止。') if stopped else tr('手动 LLM 检验完成。')
                    self.status_var.set(message)
                    self.log(message + "\n" + summary if lines else message)
                    if not stopped and not getattr(self, "manual_automatic", False):
                        messagebox.showinfo(tr('手动 LLM 检验'), summary, parent=self.root)
                elif typ == "repair_done":
                    summary = payload.get("summary") or ""
                    self.log(summary)
                    self.status_var.set(summary)
                    messagebox.showinfo(tr('JSON修复完成'), summary, parent=self.root)
                elif typ == "done":
                    self.worker_thread = None
                    self.workspace_layout.progress_visibility()
                    self.log(payload)
                    self.status_var.set(payload)
                    if self.total_files > 0 and not self.stop_requested:
                        self.completed_files = self.total_files
                        self.current_file_index = self.total_files
                        self.current_file_percent = 100.0
                        self._refresh_file_progress_display()
                    self.start_btn.config(state="normal")
                    self.literature.start_button.config(state="normal")
                    self.manual_query_btn.config(state="disabled")
                    self.stop_btn.config(state="disabled")
                    if not self.stop_requested and not (self.literature.snapshot or {}).get("force_auto"):
                        messagebox.showinfo(tr('完成'), str(payload), parent=self.root)
        except queue.Empty:
            pass
        except Exception as exc:
            if not self.closed:
                self.log(tr("后台事件处理失败：{arg0}", arg0=exc))
        if not self.closed:
            self._log_poll_id = self.root.after(100, self._poll_log_queue)

    def _configure_log_tags(self) -> None:
        self.log_text.tag_configure("timestamp", foreground=DESIGN_COLORS["log_timestamp"])
        self.log_text.tag_configure("info", foreground=DESIGN_COLORS["log_info"])
        self.log_text.tag_configure("success", foreground=DESIGN_COLORS["log_success"])
        self.log_text.tag_configure("warning", foreground=DESIGN_COLORS["log_warning"])
        self.log_text.tag_configure("error", foreground=DESIGN_COLORS["log_error"])

    def _log_message_tag(self, message: str) -> str:
        normalized = message.lower()
        error_markers = ("失败", "错误", "异常", "无效", "error", "failed", "fail")
        warning_markers = ("警告", "重试", "等待", "队列已满", "warning", "retry")
        success_markers = ("完成", "成功", "已保存", "有效", "done", "success")
        if any(marker in normalized for marker in error_markers):
            return "error"
        if any(marker in normalized for marker in warning_markers):
            return "warning"
        if any(marker in normalized for marker in success_markers):
            return "success"
        return "info"

    def change_ui_language(self, locale: str) -> None:
        set_language(locale)
        self.root.tk.call("::msgcat::mclocale", "en" if language() == "en" else "zh_cn")
        self.root.title(f"{tr(APP_NAME)} | {APP_VERSION}")
        self.workspace_layout.refresh_language()
        self.refresh_log_language()
        self.save_current_config()

    def copyable_log_text(self):
        return "\n".join(f"[{ts}] {tr(message)}" for ts, message in self.log_history)

    @staticmethod
    def _log_display_message(message):
        display = str(tr(message))
        if len(display) > 16000:
            display = display[:16000] + "\n" + str(tr("日志过长，界面已截短；复制日志可查看保留的完整消息。"))
        return display

    def refresh_log_language(self) -> None:
        # Prepare only the visible tail before touching Tk; rebuilding the whole
        # retained history causes expensive text layout for immediately deleted data.
        entries, characters, lines = [], 0, 0
        for ts, message in reversed(self.log_history):
            display = self._log_display_message(message)
            entries.append((ts, display))
            characters += len(display) + len(ts) + 4
            lines += display.count("\n") + 1
            if characters >= 250000 or lines >= 2000:
                break
        self.log_text.configure(state="normal")
        self.log_text.delete("1.0", "end")
        for ts, display in reversed(entries):
            self.log_text.insert("end", f"[{ts}] ", ("timestamp",))
            self.log_text.insert("end", display + "\n", (self._log_message_tag(display),))
        self._trim_log_display()
        self.log_text.configure(state="disabled")
        self.log_text.see("end")

    def _trim_log_display(self):
        lines = int(self.log_text.index("end-1c").split(".")[0])
        if lines > 2000:
            self.log_text.delete("1.0", f"{lines - 2000}.0")
        characters = self.log_text.count("1.0", "end-1c", "chars")
        if characters and characters[0] > 250000:
            self.log_text.delete("1.0", "end-250001c")

    def log(self, message: str) -> None:
        if self.closed:
            return
        ts = datetime.now().strftime("%H:%M:%S")
        self.log_history.append((ts, message))
        size = len(str(message))
        self.log_sizes.append(size)
        self.log_characters += size
        while len(self.log_history) > 1000 or (self.log_characters > 2000000 and len(self.log_history) > 1):
            self.log_history.pop(0)
            self.log_characters -= self.log_sizes.pop(0)
        message = self._log_display_message(message)
        tag = self._log_message_tag(message)
        self.log_text.configure(state="normal")
        self.log_text.insert("end", f"[{ts}] ", ("timestamp",))
        self.log_text.insert("end", f"{message}\n", (tag,))
        self._trim_log_display()
        self.log_text.configure(state="disabled")
        self.log_text.see("end")


def main() -> None:
    try:
        if sys.platform.startswith("win"):
            import ctypes
            try:
                ctypes.windll.shcore.SetProcessDpiAwareness(1)
            except Exception:
                pass
            try:
                ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
                    WINDOWS_APP_USER_MODEL_ID
                )
            except Exception:
                pass
    except Exception:
        pass

    root = tk.Tk()
    apply_application_icon(root)

    try:
        style = ttk.Style(root)
        if "vista" in style.theme_names():
            style.theme_use("vista")
    except Exception:
        pass

    configure_unicode_ui_fonts(root)
    configure_design_language(root)
    app = PaddleOCRBatchGUI(root)
    from app_updater import signal_ready
    root.after(250, lambda: signal_ready(APP_VERSION))
    app.updates.schedule_automatic()
    root.mainloop()


if __name__ == "__main__":
    main()

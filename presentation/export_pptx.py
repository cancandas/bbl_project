"""Reusable, single-file PPTX exporter for the interactive web presentation.

Produces ONE clean widescreen (16:9) PowerPoint file (26 slides total):
  1. All interactive tabs across Slides 4, 5, 7, and 13 stepped sequentially as
     individual high-DPI (3200x1800) slides — ZERO layout/font shifts.
     Slide 3 (Interactive Pipeline) is exported as a single preview slide.
  2. Each of Slide 13's 6 module slides stores its COMPLETE raw Python source
     code inside the slide's Speaker Notes (no extra code appendix slides).
  3. All other slides have EMPTY Speaker Notes.

Usage
-----
Regenerate the complete PPTX (after any minor slide/text edits):
    .\\.venv\\Scripts\\python.exe -m presentation.export_pptx

Dark theme:
    .\\.venv\\Scripts\\python.exe -m presentation.export_pptx --theme dark

Custom output path:
    .\\.venv\\Scripts\\python.exe -m presentation.export_pptx --output exports/custom.pptx

Compact mode (13 default views instead of 36 stepped views):
    .\\.venv\\Scripts\\python.exe -m presentation.export_pptx --compact
"""

from __future__ import annotations

import argparse
import io
import re
import socket
import subprocess
import sys
import time
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

from playwright.sync_api import Page, sync_playwright
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

from presentation.backend.manifest import PROJECT_ROOT, build_manifest


@dataclass(frozen=True)
class SlideSpec:
    num: int
    title: str
    steps: Tuple[Tuple[str, str], ...] = ()  # (selector_spec, label)


SLIDE_SPECS: List[SlideSpec] = [
    SlideSpec(1, "Title / Cover Page"),
    SlideSpec(2, "Problem Statement & Importance"),
    SlideSpec(3, "Model Scheme & Live Pipeline"),
    SlideSpec(
        4,
        "Stage 1: Tracking & RANSAC",
        steps=(
            ("btn:Shi-Tomasi", "Shi-Tomasi Corners"),
            ("btn:Shi-Tomasi vs. Harris", "Shi-Tomasi vs. Harris"),
            ("btn:Optical Flow", "Optical Flow"),
            ("btn:RANSAC", "RANSAC Estimation"),
        ),
    ),
    SlideSpec(
        5,
        "Stage 2: Smoothing & Warping",
        steps=(
            ("btn:Gaussian (W=15)", "Gaussian (W=15)"),
            ("btn:MA vs. Gaussian (W=5,15,30)", "MA vs. Gaussian (W=5,15,30)"),
            ("btn:Warping & Cropping", "Warping & Cropping"),
        ),
    ),
    SlideSpec(6, "Datasets & Representative Images"),
    SlideSpec(7, "Fair Comparison: Input vs. Ours vs. GT"),  # dynamic from manifest
    SlideSpec(8, "NUS Benchmark: 144 Videos vs. Published Methods"),
    SlideSpec(9, "Challenging Cases & Limitations"),
    SlideSpec(10, "Computational Resources & Engineering Experience"),
    SlideSpec(11, "Conclusion & Future Improvements"),
    SlideSpec(12, "References & Bibliography"),
    SlideSpec(13, "Implementation Codes (Appendix / Q&A)"),  # dynamic from manifest
]

DEFAULT_OUTPUT = PROJECT_ROOT / "exports" / "presentation_final.pptx"
DEFAULT_VIEWPORT = (1600, 900)
SLIDE_W_IN = 13.333333  # exact 16:9 widescreen
SLIDE_H_IN = 7.5
LINES_PER_CODE_SLIDE = 44

HIDE_CHROME_CSS = """
footer {
  display: none !important;
}
html, body {
  margin: 0 !important;
  padding: 0 !important;
  overflow: hidden !important;
}
"""


def _build_resolved_specs(manifest: Dict[str, object]) -> List[SlideSpec]:
    exps = manifest.get("experiments", []) or []
    codes = manifest.get("implementation_codes", []) or []
    resolved: List[SlideSpec] = []
    for spec in SLIDE_SPECS:
        if spec.num == 7 and isinstance(exps, list) and exps:
            steps = tuple(
                (f"btn:{e['title']}", str(e["title"]))
                for e in exps
                if isinstance(e, dict) and e.get("title")
            )
            resolved.append(SlideSpec(spec.num, spec.title, steps=steps))
        elif spec.num == 13 and isinstance(codes, list) and codes:
            steps = tuple(
                (f"btn:{c['filename']}", str(c["filename"]))
                for c in codes
                if isinstance(c, dict) and c.get("filename")
            )
            resolved.append(SlideSpec(spec.num, spec.title, steps=steps))
        else:
            resolved.append(spec)
    return resolved


def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def _wait_for_server(base_url: str, timeout_s: float = 20.0) -> bool:
    deadline = time.time() + timeout_s
    health_url = f"{base_url.rstrip('/')}/api/health"
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(health_url, timeout=1.5) as resp:
                if resp.status == 200:
                    return True
        except Exception:
            time.sleep(0.25)
    return False


def _ensure_server(requested_url: Optional[str]) -> Tuple[str, Optional[subprocess.Popen]]:
    if requested_url:
        if _wait_for_server(requested_url, timeout_s=2.0):
            return requested_url.rstrip("/"), None
        raise RuntimeError(f"Could not reach presentation server at {requested_url}")

    default_url = "http://127.0.0.1:8000"
    if _wait_for_server(default_url, timeout_s=1.0):
        return default_url, None

    port = _find_free_port()
    base_url = f"http://127.0.0.1:{port}"
    proc = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "presentation.backend.app:app",
            "--host",
            "127.0.0.1",
            "--port",
            str(port),
        ],
        cwd=str(PROJECT_ROOT),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    if not _wait_for_server(base_url, timeout_s=20.0):
        proc.terminate()
        raise RuntimeError("Failed to start temporary uvicorn backend for PPTX export.")
    return base_url, proc


def _wait_for_slide_media(page: Page, video_seek_sec: float = 1.0) -> None:
    page.evaluate(
        """async (seekTime) => {
            await document.fonts.ready;

            const imgs = Array.from(document.querySelectorAll('img'));
            await Promise.all(imgs.map((img) => {
                if (img.complete && img.naturalWidth > 0) return Promise.resolve();
                return new Promise((resolve) => {
                    const done = () => resolve();
                    img.addEventListener('load', done, { once: true });
                    img.addEventListener('error', done, { once: true });
                    setTimeout(done, 4000);
                });
            }));

            const videos = Array.from(document.querySelectorAll('video'));
            await Promise.all(videos.map((v) => new Promise((resolve) => {
                try { v.pause(); } catch {}
                const target = () => {
                    if (!Number.isFinite(v.duration) || v.duration <= 0) return 0;
                    return Math.min(seekTime, Math.max(0.1, v.duration * 0.25));
                };
                const finish = () => resolve();
                const doSeek = () => {
                    const t = target();
                    if (t > 0 && Math.abs(v.currentTime - t) > 0.05) {
                        v.addEventListener('seeked', finish, { once: true });
                        try { v.currentTime = t; } catch { finish(); }
                        setTimeout(finish, 3000);
                    } else {
                        finish();
                    }
                };
                if (v.readyState >= 1) {
                    doSeek();
                } else {
                    v.addEventListener('loadedmetadata', doSeek, { once: true });
                    v.addEventListener('error', finish, { once: true });
                    setTimeout(finish, 4000);
                }
            })));

            await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
        }""",
        video_seek_sec,
    )
    page.wait_for_timeout(350)


def _navigate_to_slide(page: Page, target_slide_num: int) -> None:
    page.keyboard.press("Home")
    page.wait_for_timeout(250)
    for _ in range(target_slide_num - 1):
        page.keyboard.press("ArrowRight")
        page.wait_for_timeout(220)
    page.wait_for_timeout(300)


def _activate_step(page: Page, selector_spec: str) -> None:
    if selector_spec.startswith("stage:"):
        target_stage = int(selector_spec.split(":", 1)[1])
        if target_stage == 1:
            reset_btn = page.locator("main button[title='Reset to Stage 01']")
            if reset_btn.count() > 0:
                reset_btn.first.click()
                page.wait_for_timeout(250)
            return
        next_btn = page.locator("main button", has_text=re.compile(r"Next Step\s*\("))
        if next_btn.count() > 0:
            next_btn.first.click()
            page.wait_for_timeout(280)
            return
        raise RuntimeError(f"Could not find 'Next Step' button for stage {target_stage}")

    if selector_spec.startswith("btn:"):
        label = selector_spec.split(":", 1)[1]
        btn = page.locator("main button").filter(has_text=re.compile(rf"^{re.escape(label)}$"))
        if btn.count() == 0:
            btn = page.locator("main button", has_text=label)
        if btn.count() == 0:
            raise RuntimeError(f"Could not find tab button labeled '{label}'")
        btn.first.click()
        page.wait_for_timeout(320)
        return

    raise ValueError(f"Unknown selector_spec: {selector_spec}")


def _capture_image_slide(prs: Presentation, page: Page, note_text: Optional[str] = None) -> None:
    _wait_for_slide_media(page)
    png_bytes = page.screenshot(type="png", full_page=False)
    blank_layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank_layout)
    slide.shapes.add_picture(
        io.BytesIO(png_bytes),
        Inches(0),
        Inches(0),
        width=Inches(SLIDE_W_IN),
        height=Inches(SLIDE_H_IN),
    )
    if note_text is not None:
        slide.notes_slide.notes_text_frame.text = note_text


def _add_full_code_slides(
    prs: Presentation,
    code_modules: Sequence[Dict[str, str]],
    theme: str,
) -> int:
    """Append native, selectable, line-numbered code slides containing 100% of every module."""
    is_light = theme == "light"
    bg_color = RGBColor(0xF8, 0xFA, 0xFC) if is_light else RGBColor(0x09, 0x0F, 0x1D)
    card_bg = RGBColor(0xFF, 0xFF, 0xFF) if is_light else RGBColor(0x0F, 0x17, 0x2A)
    code_bg = RGBColor(0x0B, 0x11, 0x20)
    border_col = RGBColor(0xCB, 0xD5, 0xE1) if is_light else RGBColor(0x1E, 0x29, 0x3B)
    title_col = RGBColor(0x0F, 0x17, 0x2A) if is_light else RGBColor(0xF1, 0xF5, 0xF9)
    muted_col = RGBColor(0x47, 0x55, 0x69) if is_light else RGBColor(0x94, 0xA3, 0xB8)
    accent_col = RGBColor(0x02, 0x84, 0xC7) if is_light else RGBColor(0x38, 0xBD, 0xF8)
    code_fg = RGBColor(0xE2, 0xE8, 0xF0)

    blank_layout = prs.slide_layouts[6]
    added = 0
    total_modules = len(code_modules)

    for m_idx, mod in enumerate(code_modules, start=1):
        raw_lines = mod["code"].splitlines()
        total_lines = len(raw_lines)
        chunks = [
            raw_lines[i : i + LINES_PER_CODE_SLIDE]
            for i in range(0, max(1, total_lines), LINES_PER_CODE_SLIDE)
        ]

        for c_idx, chunk in enumerate(chunks, start=1):
            start_ln = (c_idx - 1) * LINES_PER_CODE_SLIDE + 1
            end_ln = start_ln + len(chunk) - 1

            slide = prs.slides.add_slide(blank_layout)
            bg = slide.background
            bg.fill.solid()
            bg.fill.fore_color.rgb = bg_color

            # Thin top accent bar (matches web presentation)
            bar = slide.shapes.add_shape(
                MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(SLIDE_W_IN), Inches(0.06)
            )
            bar.fill.solid()
            bar.fill.fore_color.rgb = accent_col
            bar.line.fill.background()

            # Header card
            hdr = slide.shapes.add_shape(
                MSO_SHAPE.ROUNDED_RECTANGLE,
                Inches(0.42),
                Inches(0.24),
                Inches(SLIDE_W_IN - 0.84),
                Inches(0.86),
            )
            hdr.adjustments[0] = 0.06
            hdr.fill.solid()
            hdr.fill.fore_color.rgb = card_bg
            hdr.line.color.rgb = border_col
            hdr.line.width = Pt(1.0)

            tf = hdr.text_frame
            tf.word_wrap = True
            tf.margin_left = Inches(0.2)
            tf.margin_right = Inches(0.2)
            tf.margin_top = Inches(0.08)
            tf.margin_bottom = Inches(0.06)

            p0 = tf.paragraphs[0]
            r0 = p0.add_run()
            r0.text = (
                f"APPENDIX — FULL SOURCE CODE  •  MODULE {m_idx}/{total_modules}  "
                f"•  PART {c_idx}/{len(chunks)}  (LINES {start_ln}–{end_ln} OF {total_lines})"
            )
            r0.font.name = "Segoe UI"
            r0.font.size = Pt(9.5)
            r0.font.bold = True
            r0.font.color.rgb = accent_col

            p1 = tf.add_paragraph()
            r1 = p1.add_run()
            r1.text = f"{mod['filename']}  ({mod['path']})"
            r1.font.name = "Segoe UI"
            r1.font.size = Pt(16)
            r1.font.bold = True
            r1.font.color.rgb = title_col
            r1s = p1.add_run()
            r1s.text = f"   —   {mod.get('summary', '')}"
            r1s.font.name = "Segoe UI"
            r1s.font.size = Pt(11.5)
            r1s.font.color.rgb = muted_col

            # Dark code container
            code_box = slide.shapes.add_shape(
                MSO_SHAPE.ROUNDED_RECTANGLE,
                Inches(0.42),
                Inches(1.24),
                Inches(SLIDE_W_IN - 0.84),
                Inches(SLIDE_H_IN - 1.54),
            )
            code_box.adjustments[0] = 0.015
            code_box.fill.solid()
            code_box.fill.fore_color.rgb = code_bg
            code_box.line.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
            code_box.line.width = Pt(1.0)

            ctf = code_box.text_frame
            ctf.word_wrap = False
            ctf.margin_left = Inches(0.22)
            ctf.margin_right = Inches(0.18)
            ctf.margin_top = Inches(0.14)
            ctf.margin_bottom = Inches(0.12)

            numbered_lines = [
                f"{ln:>3d} | {line}" for ln, line in enumerate(chunk, start=start_ln)
            ]
            for i, line_txt in enumerate(numbered_lines):
                para = ctf.paragraphs[0] if i == 0 else ctf.add_paragraph()
                para.alignment = PP_ALIGN.LEFT
                para.space_before = Pt(0)
                para.space_after = Pt(0)
                run = para.add_run()
                run.text = line_txt
                run.font.name = "Consolas"
                run.font.size = Pt(9.2)
                run.font.color.rgb = code_fg

            # Put the complete raw Python file in speaker notes on part 1 of each module
            notes = slide.notes_slide.notes_text_frame
            if c_idx == 1:
                notes.text = f"# {mod['path']}\n\n{mod['code']}"
            else:
                notes.text = f"# {mod['path']} (continuation: lines {start_ln}-{end_ln})"

            added += 1
            print(
                f"  [OK] Code Slide -> {mod['filename']} part {c_idx}/{len(chunks)} "
                f"(lines {start_ln}-{end_ln}/{total_lines})"
            )

    return added


def export_pptx(
    output_path: Path,
    theme: str = "light",
    base_url: Optional[str] = None,
    stepped: bool = True,
) -> Path:
    manifest = build_manifest()
    specs = _build_resolved_specs(manifest)
    code_modules = manifest.get("implementation_codes", [])
    code_by_name = {
        m["filename"]: m["code"]
        for m in code_modules
        if isinstance(m, dict) and m.get("filename") and m.get("code") is not None
    }
    url, temp_proc = _ensure_server(base_url)

    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W_IN)
    prs.slide_height = Inches(SLIDE_H_IN)

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome", headless=True)
            try:
                page = browser.new_page(
                    viewport={"width": DEFAULT_VIEWPORT[0], "height": DEFAULT_VIEWPORT[1]},
                    device_scale_factor=2,
                )
                page.goto(f"{url}/?theme={theme}", wait_until="networkidle")
                page.wait_for_selector("main", timeout=15000)
                page.wait_for_selector("footer", timeout=15000)
                page.add_style_tag(content=HIDE_CHROME_CSS)
                page.wait_for_timeout(450)

                for spec in specs:
                    _navigate_to_slide(page, spec.num)
                    if stepped and spec.steps:
                        for step_idx, (selector_spec, label) in enumerate(spec.steps, start=1):
                            _activate_step(page, selector_spec)
                            # ONLY Slide 13 gets Speaker Notes (exact raw Python source code)
                            note_text = code_by_name.get(label) if spec.num == 13 else None
                            _capture_image_slide(prs, page, note_text=note_text)
                            suffix = " [code -> notes]" if note_text is not None else ""
                            print(
                                f"  [OK] Slide {spec.num:02d} ({step_idx:02d}/{len(spec.steps):02d}) "
                                f"-> {spec.title} [{label}]{suffix}"
                            )
                    else:
                        # Compact fallback for Slide 13: bundle all 6 modules in its notes
                        note_text = None
                        if spec.num == 13 and code_modules:
                            note_text = "\n\n".join(
                                f"# === {m['path']} ===\n{m['code']}" for m in code_modules
                            )
                        _capture_image_slide(prs, page, note_text=note_text)
                        print(f"  [OK] Slide {spec.num:02d}/13         -> {spec.title}")
            finally:
                browser.close()
    finally:
        if temp_proc is not None:
            temp_proc.terminate()
            try:
                temp_proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                temp_proc.kill()

    output_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(output_path))
    print(
        f"\n  [DONE] Saved {output_path.relative_to(PROJECT_ROOT)} "
        f"({len(prs.slides)} slides, {output_path.stat().st_size / (1024 * 1024):.2f} MB)"
    )
    return output_path


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Export the presentation to ONE widescreen 16:9 PPTX (26 stepped slides, code in notes)."
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help="Output PPTX path (default: exports/presentation_final.pptx).",
    )
    parser.add_argument(
        "--theme",
        choices=("light", "dark"),
        default="light",
        help="Presentation theme to capture (default: light).",
    )
    parser.add_argument(
        "--url",
        default=None,
        help="Running presentation URL (auto-detects http://127.0.0.1:8000 or spawns temp server).",
    )
    parser.add_argument(
        "--compact",
        action="store_true",
        help="Export only 1 default view per slide (13 slides) instead of 26 stepped views.",
    )
    args = parser.parse_args(argv)

    out_path = args.output if args.output.is_absolute() else PROJECT_ROOT / args.output
    mode = "compact 13-view" if args.compact else "stepped 26-view"
    print(f"Exporting PPTX [{mode}, {args.theme} theme] -> {out_path}")
    export_pptx(
        output_path=out_path,
        theme=args.theme,
        base_url=args.url,
        stepped=(not args.compact),
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Deterministic headless renderer & QA contact-sheet generator.

Runs automatic pre-render validation FIRST (`validator.py`) and blocks rendering
if critical narration-visual alignment checks fail. Uses Google Chrome headless
via DevTools Protocol (raw WebSocket over stdlib or Node.js) to render crisp
PNG frames and encodes the final MP4 with ffmpeg.
"""

from __future__ import annotations

import argparse
import base64
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List

from PIL import Image, ImageDraw, ImageFont

from validator import format_report_md, validate_timeline

ENGINE_DIR = Path(__file__).resolve().parent
RENDERER_HTML = ENGINE_DIR / "renderer.html"


NODE_CDP_SCRIPT = r"""
const { spawn } = require("child_process");
const fs = require("fs");
const path = require("path");

async function waitForWs(port, timeoutMs = 15000) {
  const start = Date.now();
  while (Date.now() - start < timeoutMs) {
    try {
      const res = await fetch(`http://127.0.0.1:${port}/json/list`);
      if (res.ok) {
        const list = await res.json();
        const page = list.find(t => t.type === "page");
        if (page && page.webSocketDebuggerUrl) return page.webSocketDebuggerUrl;
      }
    } catch (_) {}
    await new Promise(r => setTimeout(r, 150));
  }
  throw new Error("Timed out waiting for Chrome DevTools WebSocket");
}

class CDP {
  constructor(ws) {
    this.ws = ws;
    this.id = 0;
    this.pending = new Map();
    ws.addEventListener("message", ev => {
      const msg = JSON.parse(ev.data);
      if (msg.id && this.pending.has(msg.id)) {
        const { resolve, reject } = this.pending.get(msg.id);
        this.pending.delete(msg.id);
        if (msg.error) reject(new Error(JSON.stringify(msg.error)));
        else resolve(msg.result);
      }
    });
  }
  send(method, params = {}) {
    const id = ++this.id;
    return new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject });
      this.ws.send(JSON.stringify({ id, method, params }));
    });
  }
}

(async () => {
  const cfgPath = process.argv[2];
  const cfg = JSON.parse(fs.readFileSync(cfgPath, "utf8"));
  const timeline = JSON.parse(fs.readFileSync(cfg.timelinePath, "utf8"));

  const port = 9333 + Math.floor(Math.random() * 400);
  const chromeArgs = [
    "--headless=new",
    "--no-sandbox",
    "--disable-gpu",
    "--disable-dev-shm-usage",
    "--disable-software-rasterizer",
    `--remote-debugging-port=${port}`,
    `--window-size=${cfg.width},${cfg.height}`,
    "about:blank",
  ];
  const chrome = spawn(cfg.chromeBin, chromeArgs, { stdio: "ignore" });
  try {
    const wsUrl = await waitForWs(port);
    const ws = new WebSocket(wsUrl);
    await new Promise((resolve, reject) => {
      ws.addEventListener("open", resolve);
      ws.addEventListener("error", reject);
    });
    const cdp = new CDP(ws);
    await cdp.send("Page.enable");
    await cdp.send("Page.navigate", { url: "file://" + cfg.rendererPath });
    await new Promise(r => setTimeout(r, 400));

    const loadExpr = `window.WULAN_ENGINE.load(${JSON.stringify(timeline)}, ${JSON.stringify({
      width: cfg.width,
      height: cfg.height,
      debug: cfg.debug,
    })})`;
    const loadRes = await cdp.send("Runtime.evaluate", { expression: loadExpr, returnByValue: true });
    if (loadRes.exceptionDetails) {
      throw new Error("load() failed: " + JSON.stringify(loadRes.exceptionDetails));
    }

    fs.mkdirSync(cfg.framesDir, { recursive: true });
    for (const job of cfg.jobs) {
      const expr = `window.WULAN_ENGINE.renderAt(${job.t})`;
      const res = await cdp.send("Runtime.evaluate", { expression: expr, returnByValue: true });
      if (res.exceptionDetails || !res.result || typeof res.result.value !== "string") {
        throw new Error(`renderAt(${job.t}) failed: ` + JSON.stringify(res));
      }
      const dataUrl = res.result.value;
      const b64 = dataUrl.replace(/^data:image\/png;base64,/, "");
      fs.writeFileSync(path.join(cfg.framesDir, job.file), Buffer.from(b64, "base64"));
    }

    ws.close();
  } finally {
    chrome.kill("SIGTERM");
  }
})().catch(err => {
  console.error(err);
  process.exit(1);
});
"""


def _render_jobs(
    timeline_path: Path,
    jobs: List[Dict[str, Any]],
    frames_dir: Path,
    width: int,
    height: int,
    debug: bool,
) -> None:
    chrome_bin = "/usr/bin/google-chrome"
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        script_path = tmp_path / "render_cdp.cjs"
        cfg_path = tmp_path / "cfg.json"
        script_path.write_text(NODE_CDP_SCRIPT, encoding="utf-8")
        cfg_path.write_text(
            json.dumps(
                {
                    "chromeBin": chrome_bin,
                    "rendererPath": str(RENDERER_HTML),
                    "timelinePath": str(timeline_path.resolve()),
                    "framesDir": str(frames_dir.resolve()),
                    "width": width,
                    "height": height,
                    "debug": debug,
                    "jobs": jobs,
                }
            ),
            encoding="utf-8",
        )
        subprocess.run(["node", str(script_path), str(cfg_path)], check=True)


def _build_contact_sheet(
    timeline: Dict[str, Any],
    keyframe_files: List[Dict[str, Any]],
    output_path: Path,
) -> None:
    """Create a side-by-side contact sheet comparing narration beats to rendered frames."""
    if not keyframe_files:
        return
    cols = min(4, len(keyframe_files))
    rows = (len(keyframe_files) + cols - 1) // cols
    tile_w, tile_h = 300, 533
    header_h = 64
    pad = 16
    sheet_w = cols * tile_w + (cols + 1) * pad
    sheet_h = header_h + rows * (tile_h + 74) + (rows + 1) * pad

    sheet = Image.new("RGB", (sheet_w, sheet_h), (20, 25, 35))
    draw = ImageDraw.Draw(sheet)
    try:
        font_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 24)
        font_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 14)
        font_body = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
    except OSError:
        font_title = font_small = font_body = ImageFont.load_default()

    draw.text(
        (pad, 18),
        f"{timeline['title']} — Narration vs Rendered Keyframes ({len(keyframe_files)} Beats)",
        fill=(255, 224, 71),
        font=font_title,
    )

    for idx, item in enumerate(keyframe_files):
        col = idx % cols
        row = idx // cols
        x = pad + col * (tile_w + pad)
        y = header_h + pad + row * (tile_h + 74 + pad)
        img = Image.open(item["path"]).convert("RGB").resize((tile_w, tile_h), Image.Resampling.LANCZOS)
        sheet.paste(img, (x, y))
        draw.rectangle([x, y, x + tile_w, y + tile_h], outline=(100, 116, 139), width=2)

        beat = item["beat"]
        primary = beat["character_actions"][0] if beat["character_actions"] else {}
        label = (
            f"{beat['beat_id']} [{beat['start_sec']:.1f}-{beat['end_sec']:.1f}s] "
            f"{primary.get('verb', '-')}"
        )
        draw.text((x + 4, y + tile_h + 6), label, fill=(56, 189, 248), font=font_small)
        narr = beat["narration"][:42] + ("..." if len(beat["narration"]) > 42 else "")
        draw.text((x + 4, y + tile_h + 28), narr, fill=(241, 245, 249), font=font_body)
        cam_info = f"cam: {beat['camera']['framing']} -> {beat['camera']['focus_character_id']}"
        draw.text((x + 4, y + tile_h + 48), cam_info, fill=(74, 222, 128), font=font_body)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(output_path)


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate & render a compiled Muse Wulan timeline.")
    parser.add_argument("timeline", type=Path, help="Compiled timeline JSON path")
    parser.add_argument("-o", "--out-dir", type=Path, required=True, help="Output directory")
    parser.add_argument("--width", type=int, default=540, help="Render width (default 540 preview; use 1080 final)")
    parser.add_argument("--height", type=int, default=960, help="Render height (default 960 preview; use 1920 final)")
    parser.add_argument("--fps", type=int, default=15, help="Output FPS (default 15 preview; use 30 final)")
    parser.add_argument("--keyframes-only", action="store_true", help="Render beat peak keyframes only (fast QA)")
    parser.add_argument("--debug", action="store_true", help="Draw QA debug HUD overlay on rendered frames")
    args = parser.parse_args()

    timeline = json.loads(args.timeline.read_text(encoding="utf-8"))

    # AUTOMATIC PRE-RENDER VALIDATION GATE
    report = validate_timeline(timeline)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    (args.out_dir / "validation_report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (args.out_dir / "validation_report.md").write_text(format_report_md(report), encoding="utf-8")
    print(format_report_md(report))

    if report["status"] != "PASS":
        print("RENDER BLOCKED: Fix validation errors before rendering.", file=sys.stderr)
        sys.exit(1)

    keyframes_dir = args.out_dir / "keyframes"
    kf_jobs = []
    kf_meta = []
    for beat in timeline["beats"]:
        peak_t = round((beat["start_sec"] + beat["end_sec"]) * 0.52, 3)
        fname = f"{beat['beat_id']}_peak.png"
        kf_jobs.append({"t": peak_t, "file": fname})
        kf_meta.append({"beat": beat, "path": keyframes_dir / fname})

    print(f"Rendering {len(kf_jobs)} beat keyframes ({args.width}x{args.height})...")
    _render_jobs(args.timeline, kf_jobs, keyframes_dir, args.width, args.height, args.debug)
    contact_path = args.out_dir / "contact_sheet.png"
    _build_contact_sheet(timeline, kf_meta, contact_path)
    print(f"Saved contact sheet -> {contact_path}")

    if not args.keyframes_only:
        total_dur = float(timeline["format"]["total_duration_sec"])
        total_frames = max(1, int(round(total_dur * args.fps)))
        frames_dir = args.out_dir / "frames"
        video_jobs = [
            {"t": round(i / args.fps, 4), "file": f"frame_{i:05d}.png"}
            for i in range(total_frames)
        ]
        print(f"Rendering {total_frames} video frames at {args.fps} fps ({args.width}x{args.height})...")
        _render_jobs(args.timeline, video_jobs, frames_dir, args.width, args.height, args.debug)

        mp4_path = args.out_dir / "preview.mp4"
        subprocess.run(
            [
                "ffmpeg", "-y",
                "-framerate", str(args.fps),
                "-i", str(frames_dir / "frame_%05d.png"),
                "-c:v", "libx264",
                "-pix_fmt", "yuv420p",
                "-movflags", "+faststart",
                str(mp4_path),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        print(f"Saved MP4 video -> {mp4_path}")


if __name__ == "__main__":
    main()

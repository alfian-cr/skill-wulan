"""Automatic pre-render validator for the Muse Wulan Animation Engine.

Checks narration-to-visual alignment BEFORE final rendering so mismatched
activities, stray camera framing, floating characters, broken continuity,
or out-of-sync actions are caught and blocked automatically.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

from schema import (
    ACTION_VERBS,
    CAMERA_FRAMINGS,
    EXPRESSIONS,
    LIGHTING_PRESETS,
    MOVEMENT_VERBS,
    NARRATION_ACTION_HINTS,
    PASSIVE_VERBS,
    PROP_REQUIRED_VERBS,
    TRANSITIONS,
)


def _dist(a: List[float], b: List[float]) -> float:
    return math.hypot(a[0] - b[0], a[1] - b[1])


def validate_timeline(timeline: Dict[str, Any]) -> Dict[str, Any]:
    """Run all 7 pillar checks on a compiled timeline dict."""
    errors: List[Dict[str, str]] = []
    warnings: List[Dict[str, str]] = []

    def err(check: str, beat_id: str, message: str) -> None:
        errors.append({"check": check, "beat_id": beat_id, "message": message})

    def warn(check: str, beat_id: str, message: str) -> None:
        warnings.append({"check": check, "beat_id": beat_id, "message": message})

    beats = timeline.get("beats", [])
    if not beats:
        err("storyboard_mapping", "GLOBAL", "Timeline has no storyboard beats.")
        return {"status": "FAIL", "errors": errors, "warnings": warnings, "summary": {}}

    char_ids = {c["id"] for c in timeline.get("characters", [])}
    prop_ids = {p["id"] for p in timeline.get("props", [])}
    prev_end = 0.0
    prev_char_end: Dict[str, List[float]] = {}
    prev_lighting = timeline.get("master_environment", {}).get("lighting", "morning_warm")
    prev_location = None

    alignment_scores: List[float] = []

    for idx, beat in enumerate(beats):
        bid = beat.get("beat_id", f"B{idx + 1:02d}")
        narration = (beat.get("narration") or "").strip()
        start_sec = float(beat.get("start_sec", 0.0))
        end_sec = float(beat.get("end_sec", 0.0))
        duration = end_sec - start_sec

        # 1. STORYBOARD MAPPING & TIMELINE CONTINUITY
        if not narration:
            err("storyboard_mapping", bid, "Beat has empty narration text.")
        if duration <= 0.5:
            err("storyboard_mapping", bid, f"Beat duration too short ({duration:.2f}s).")
        if idx > 0 and abs(start_sec - prev_end) > 0.05:
            err(
                "story_driven_editing",
                bid,
                f"Timeline gap/overlap: starts at {start_sec:.2f}s, previous ended at {prev_end:.2f}s.",
            )
        prev_end = end_sec

        actions = beat.get("character_actions", [])
        if not actions:
            err("storyboard_mapping", bid, "Beat has no character action depicting the narration.")
            continue

        primaries = [a for a in actions if a.get("is_primary")]
        if len(primaries) != 1:
            warn(
                "storyboard_mapping",
                bid,
                f"Expected exactly 1 primary action, found {len(primaries)}.",
            )
        primary = primaries[0] if primaries else actions[0]

        # Track semantic match score for this beat.
        beat_score = 1.0
        beat_verbs = {a.get("verb") for a in actions}
        narration_lower = narration.lower()

        # Check narration verb hints vs staged character verbs.
        hint_matched = False
        hint_checked = False
        for token, expected_verbs in NARRATION_ACTION_HINTS.items():
            if token in narration_lower:
                hint_checked = True
                if beat_verbs & expected_verbs:
                    hint_matched = True
                    break
        if hint_checked and not hint_matched:
            warn(
                "narration_action_match",
                bid,
                f"Narration mentions an action cue but staged verbs are {sorted(beat_verbs)}.",
            )
            beat_score -= 0.25

        # 2. ACTION SYNCHRONIZATION & 4. CHARACTER ANIMATION
        for act in actions:
            cid = act.get("character_id", "UNKNOWN")
            verb = act.get("verb", "")
            expr = act.get("expression", "")
            if cid not in char_ids:
                err("scene_continuity", bid, f"Unknown character_id '{cid}'.")
            if verb not in ACTION_VERBS:
                err("character_animation", bid, f"Unsupported action verb '{verb}' for {cid}.")
            if verb in PASSIVE_VERBS and act.get("is_primary"):
                err("storyboard_mapping", bid, f"Primary character {cid} is passive ({verb}).")
                beat_score -= 0.4
            if expr and expr not in EXPRESSIONS:
                err("character_animation", bid, f"Unsupported expression '{expr}' for {cid}.")

            # Ground contact check (feet must sit on ground plane unless explicitly seated/elevated).
            ground_z = float(act.get("ground_z", 0.0))
            if ground_z < 0.0 or ground_z > 0.5:
                err("ground_contact", bid, f"{cid} ground_z={ground_z} floats or sinks below ground.")

            # Action window must stay inside the beat's narration timeline.
            a_start = float(act.get("action_start_sec", start_sec))
            a_peak = float(act.get("action_peak_sec", (start_sec + end_sec) / 2))
            a_end = float(act.get("action_end_sec", end_sec))
            if a_start < start_sec - 0.02 or a_end > end_sec + 0.02:
                err(
                    "action_synchronization",
                    bid,
                    f"{cid} action window [{a_start:.2f}, {a_end:.2f}] spills outside beat [{start_sec:.2f}, {end_sec:.2f}].",
                )
                beat_score -= 0.3
            if not (a_start <= a_peak <= a_end):
                err(
                    "action_synchronization",
                    bid,
                    f"{cid} action_peak_sec ({a_peak:.2f}) not within [{a_start:.2f}, {a_end:.2f}].",
                )

            # Prop interaction check.
            tprop = act.get("target_prop_id")
            if verb in PROP_REQUIRED_VERBS and not tprop:
                err(
                    "character_animation",
                    bid,
                    f"{cid} verb '{verb}' requires target_prop_id for object interaction.",
                )
            if tprop and tprop not in prop_ids:
                err("scene_continuity", bid, f"Unknown target_prop_id '{tprop}'.")

            # Movement distance sanity check (no zero-distance walk or teleporting).
            start_pos = act.get("from_position", [0.0, 0.0])
            end_pos = act.get("to_position", start_pos)
            move_dist = _dist(start_pos, end_pos)
            if verb in MOVEMENT_VERBS and move_dist < 0.15:
                warn(
                    "character_animation",
                    bid,
                    f"{cid} has movement verb '{verb}' with tiny displacement ({move_dist:.2f}).",
                )
            if cid in prev_char_end and prev_location == beat.get("location_id"):
                jump = _dist(prev_char_end[cid], start_pos)
                if jump > 0.35:
                    err(
                        "scene_continuity",
                        bid,
                        f"{cid} teleports {jump:.2f} units between beats without a location cut.",
                    )
                    beat_score -= 0.3
            prev_char_end[cid] = list(end_pos)

        # 3. CAMERA DIRECTION (must lock onto the active character/action!)
        cam = beat.get("camera", {})
        framing = cam.get("framing", "")
        if framing not in CAMERA_FRAMINGS:
            err("camera_direction", bid, f"Unknown camera framing '{framing}'.")

        focus_char = cam.get("focus_character_id")
        primary_char = primary.get("character_id")
        if focus_char != primary_char:
            err(
                "camera_direction",
                bid,
                f"Camera focus '{focus_char}' does not match primary acting character '{primary_char}'.",
            )
            beat_score -= 0.5

        target_start = cam.get("target_start", [0.0, 0.0])
        target_end = cam.get("target_end", [0.0, 0.0])
        char_end = primary.get("to_position", [0.0, 0.0])
        char_start = primary.get("from_position", char_end)
        zoom = float(cam.get("zoom", 1.15))

        # World-space tolerance tightens as camera zooms in.
        max_offset = 2.8 / max(zoom, 0.8)
        off_start = _dist(target_start, char_start)
        off_end = _dist(target_end, char_end)
        if off_start > max_offset or off_end > max_offset:
            err(
                "camera_direction",
                bid,
                f"Active character '{primary_char}' drifts off camera center "
                f"(start offset {off_start:.2f}, end offset {off_end:.2f}, max {max_offset:.2f}).",
            )
            beat_score -= 0.4

        # 5. SCENE CONTINUITY (lighting & transition checks)
        lighting = beat.get("lighting", prev_lighting)
        if lighting not in LIGHTING_PRESETS:
            err("scene_continuity", bid, f"Unknown lighting preset '{lighting}'.")
        if lighting != prev_lighting and beat.get("transition_in") != "dissolve_time_skip":
            warn(
                "scene_continuity",
                bid,
                f"Lighting shifts {prev_lighting} -> {lighting} without dissolve_time_skip transition.",
            )
        prev_lighting = lighting
        prev_location = beat.get("location_id")

        # 6. STORY-DRIVEN EDITING
        transition = beat.get("transition_in", "")
        if transition not in TRANSITIONS:
            err("story_driven_editing", bid, f"Unknown transition '{transition}'.")
        if not beat.get("cut_reason"):
            warn("story_driven_editing", bid, "Beat is missing explicit cut_reason.")

        alignment_scores.append(max(0.0, round(beat_score, 2)))

    avg_alignment = round(sum(alignment_scores) / len(alignment_scores), 3)
    status = "PASS" if not errors else "FAIL"

    return {
        "status": status,
        "story_id": timeline.get("story_id"),
        "title": timeline.get("title"),
        "summary": {
            "total_beats": len(beats),
            "total_duration_sec": round(prev_end, 2),
            "error_count": len(errors),
            "warning_count": len(warnings),
            "narration_visual_alignment_score": avg_alignment,
        },
        "errors": errors,
        "warnings": warnings,
    }


def format_report_md(report: Dict[str, Any]) -> str:
    """Format validation result as a concise Markdown report."""
    s = report["summary"]
    lines = [
        f"# Pre-Render Validation Report: {report.get('title', report.get('story_id'))}",
        "",
        f"- **Status:** `{report['status']}`",
        f"- **Beats:** {s['total_beats']}",
        f"- **Duration:** {s['total_duration_sec']}s",
        f"- **Alignment Score:** {s['narration_visual_alignment_score']:.2f} / 1.00",
        f"- **Errors:** {s['error_count']} | **Warnings:** {s['warning_count']}",
        "",
    ]
    if report["errors"]:
        lines.append("## Blocking Errors")
        for e in report["errors"]:
            lines.append(f"- **[{e['beat_id']}] `{e['check']}`**: {e['message']}")
        lines.append("")
    if report["warnings"]:
        lines.append("## Warnings")
        for w in report["warnings"]:
            lines.append(f"- **[{w['beat_id']}] `{w['check']}`**: {w['message']}")
        lines.append("")
    if not report["errors"] and not report["warnings"]:
        lines.append("All 7 animation pillars passed pre-render validation.")
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate a compiled timeline before rendering.")
    parser.add_argument("timeline", type=Path, help="Compiled timeline JSON path")
    parser.add_argument("--report-json", type=Path, help="Optional JSON report output path")
    parser.add_argument("--report-md", type=Path, help="Optional Markdown report output path")
    args = parser.parse_args()

    timeline = json.loads(args.timeline.read_text(encoding="utf-8"))
    report = validate_timeline(timeline)
    md = format_report_md(report)

    if args.report_json:
        args.report_json.parent.mkdir(parents=True, exist_ok=True)
        args.report_json.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if args.report_md:
        args.report_md.parent.mkdir(parents=True, exist_ok=True)
        args.report_md.write_text(md, encoding="utf-8")

    print(md)
    if report["status"] != "PASS":
        sys.exit(1)


if __name__ == "__main__":
    main()

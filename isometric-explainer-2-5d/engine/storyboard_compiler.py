"""Storyboard compiler for the Muse Wulan Animation Engine.

Transforms a story specification (narration sentences + scene/action intents)
into a locked, deterministic `timeline.json` with:
  1. 1:1 narration-sentence to visual-beat storyboard mapping
  2. Synchronized action windows (start / peak / end) inside each VO beat
  3. Story-driven camera direction locked to the active subject/prop
  4. Persistent world-state continuity tracking across every beat
  5. VO-aligned cuts and transitions
"""

from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from schema import (
    CAMERA_ZOOM_BY_FRAMING,
    ENGINE_VERSION,
    HOLD_ATTACH_VERBS,
    LIGHTING_PRESETS,
    MOVEMENT_VERBS,
    RELEASE_PROP_VERBS,
)


def estimate_narration_duration(text: str, words_per_sec: float = 2.45) -> float:
    """Estimate natural Indonesian/English narration duration in seconds."""
    words = [w for w in text.strip().split() if w]
    if not words:
        return 2.0
    base = len(words) / words_per_sec
    # Slight pause allowance for punctuation.
    pause = 0.25 if text.strip().endswith((".", "!", "?")) else 0.1
    return round(max(2.2, min(6.5, base + pause)), 2)


def _compute_camera_focus(
    beat: Dict[str, Any],
    char_positions_start: Dict[str, List[float]],
    char_positions_end: Dict[str, List[float]],
    prop_positions_end: Dict[str, List[float]],
) -> Dict[str, Any]:
    """Derive a story-locked camera target that follows the active action."""
    actions = beat.get("character_actions", [])
    primary = next((a for a in actions if a.get("is_primary")), actions[0] if actions else None)

    explicit_cam = beat.get("camera", {})
    framing = explicit_cam.get("framing", "medium_action")
    zoom = explicit_cam.get("zoom", CAMERA_ZOOM_BY_FRAMING.get(framing, 1.15))

    # Lock focus target to the primary acting character unless explicitly specified.
    focus_character_id = explicit_cam.get("focus_character_id") or (
        primary.get("character_id") if primary else None
    )
    focus_prop_id = explicit_cam.get("focus_prop_id") or (
        primary.get("target_prop_id") if primary else None
    )

    if focus_character_id and focus_character_id in char_positions_start:
        start_pt = list(char_positions_start[focus_character_id])
        end_pt = list(char_positions_end[focus_character_id])
    elif focus_prop_id and focus_prop_id in prop_positions_end:
        start_pt = list(prop_positions_end[focus_prop_id])
        end_pt = list(prop_positions_end[focus_prop_id])
    else:
        start_pt = [0.0, 0.0]
        end_pt = [0.0, 0.0]

    # When interacting with a prop, bias focus slightly toward the prop so both
    # the character and the prop stay clearly framed together.
    if focus_prop_id and focus_prop_id in prop_positions_end and framing != "closeup_reaction":
        prop_pt = prop_positions_end[focus_prop_id]
        weight = 0.38 if framing == "over_shoulder_prop" else 0.28
        end_pt = [
            round(end_pt[0] * (1 - weight) + prop_pt[0] * weight, 3),
            round(end_pt[1] * (1 - weight) + prop_pt[1] * weight, 3),
        ]
        if primary and primary.get("verb") not in MOVEMENT_VERBS:
            start_pt = [
                round(start_pt[0] * (1 - weight) + prop_pt[0] * weight, 3),
                round(start_pt[1] * (1 - weight) + prop_pt[1] * weight, 3),
            ]

    cutaway = bool(explicit_cam.get("cutaway", framing == "cutaway_interior"))

    # Optional explicit camera offset in world coordinates (kept small so focus stays centered).
    offset = explicit_cam.get("offset", [0.0, 0.0])
    start_pt = [round(start_pt[0] + offset[0], 3), round(start_pt[1] + offset[1], 3)]
    end_pt = [round(end_pt[0] + offset[0], 3), round(end_pt[1] + offset[1], 3)]

    return {
        "framing": framing,
        "zoom": round(float(zoom), 3),
        "focus_character_id": focus_character_id,
        "focus_prop_id": focus_prop_id,
        "target_start": start_pt,
        "target_end": end_pt,
        "cutaway": cutaway,
        "follow_mode": (
            "track_character"
            if primary and primary.get("verb") in MOVEMENT_VERBS
            else "lock_action"
        ),
    }


def _choose_transition(
    idx: int,
    prev_beat: Optional[Dict[str, Any]],
    curr_beat: Dict[str, Any],
) -> Tuple[str, str]:
    """Select story-driven edit transition and explain why the cut happens."""
    explicit = curr_beat.get("transition_in")
    if idx == 0:
        return "start", "opening_establishing_beat"

    if explicit:
        reason = curr_beat.get("cut_reason") or f"explicit_{explicit}"
        return explicit, reason

    prev_cutaway = bool(prev_beat.get("camera", {}).get("cutaway", False)) if prev_beat else False
    curr_cutaway = bool(curr_beat.get("camera", {}).get("cutaway", False))
    curr_framing = curr_beat.get("camera", {}).get("framing", "medium_action")
    prev_location = prev_beat.get("location_id") if prev_beat else None
    curr_location = curr_beat.get("location_id")

    if prev_location != curr_location:
        return "dissolve_time_skip", "location_change"
    if curr_cutaway and not prev_cutaway:
        return "cutaway_reveal", "reveal_internal_or_underground_cause"
    if curr_framing == "closeup_reaction":
        return "reaction_cut", "emphasize_character_reaction"
    if curr_beat.get("character_actions"):
        primary = next(
            (a for a in curr_beat["character_actions"] if a.get("is_primary")),
            curr_beat["character_actions"][0],
        )
        if primary.get("verb") in MOVEMENT_VERBS:
            return "match_pan", "follow_character_movement"
    return "hard_cut_on_action", "vo_sentence_boundary"


def compile_storyboard(story: Dict[str, Any]) -> Dict[str, Any]:
    """Compile a story spec into a complete, continuity-locked timeline."""
    env = story["master_environment"]
    default_lighting = env.get("lighting", "morning_warm")
    if default_lighting not in LIGHTING_PRESETS:
        default_lighting = "morning_warm"

    # Persistent continuity world state.
    char_state: Dict[str, Dict[str, Any]] = {}
    for ch in story["characters"]:
        char_state[ch["id"]] = {
            "position": list(ch["initial_position"]),
            "facing": ch.get("initial_facing", 1),  # 1 right, -1 left
            "ground_z": float(ch.get("ground_z", 0.0)),
            "held_prop_id": ch.get("initial_held_prop_id"),
            "expression": ch.get("initial_expression", "neutral"),
        }

    prop_state: Dict[str, Dict[str, Any]] = {}
    for pr in story["props"]:
        prop_state[pr["id"]] = {
            "position": list(pr["initial_position"]),
            "ground_z": float(pr.get("ground_z", 0.0)),
            "state": pr.get("initial_state", "default"),
            "held_by": pr.get("initial_held_by"),
        }

    compiled_beats: List[Dict[str, Any]] = []
    cursor = 0.0
    prev_compiled: Optional[Dict[str, Any]] = None

    for idx, raw_beat in enumerate(story["beats"]):
        beat_id = raw_beat.get("beat_id") or f"B{idx + 1:02d}"
        narration = raw_beat["narration"].strip()

        if "start_sec" in raw_beat and "end_sec" in raw_beat:
            start_sec = round(float(raw_beat["start_sec"]), 3)
            end_sec = round(float(raw_beat["end_sec"]), 3)
            duration = round(end_sec - start_sec, 3)
        else:
            duration = float(raw_beat.get("duration_sec") or estimate_narration_duration(narration))
            start_sec = round(cursor, 3)
            end_sec = round(cursor + duration, 3)
        cursor = end_sec

        lighting = raw_beat.get("lighting", default_lighting)
        location_id = raw_beat.get("location_id") or env.get("default_location_id", "main_set")

        # Snapshot world state before this beat's actions execute.
        char_pos_start = {cid: list(st["position"]) for cid, st in char_state.items()}
        prop_pos_start = {pid: list(st["position"]) for pid, st in prop_state.items()}

        compiled_actions: List[Dict[str, Any]] = []
        raw_actions = raw_beat.get("character_actions", [])

        for a_idx, act in enumerate(raw_actions):
            cid = act["character_id"]
            if cid not in char_state:
                raise ValueError(f"Beat {beat_id}: unknown character_id '{cid}'")

            verb = act["verb"]
            st = char_state[cid]
            start_pos = list(act.get("from_position", st["position"]))
            end_pos = list(act.get("to_position", start_pos))

            # Determine facing from movement or target prop.
            target_prop_id = act.get("target_prop_id")
            if end_pos[0] > start_pos[0] + 0.05:
                facing = 1
            elif end_pos[0] < start_pos[0] - 0.05:
                facing = -1
            elif target_prop_id and target_prop_id in prop_state:
                dx = prop_state[target_prop_id]["position"][0] - start_pos[0]
                facing = 1 if dx >= 0 else -1
            else:
                facing = act.get("facing", st["facing"])

            # Synchronize action window inside the narration sentence window.
            rel_start = float(act.get("action_start_ratio", 0.05))
            rel_peak = float(act.get("action_peak_ratio", 0.52))
            rel_end = float(act.get("action_end_ratio", 0.94))
            action_start = round(start_sec + duration * rel_start, 3)
            action_peak = round(start_sec + duration * rel_peak, 3)
            action_end = round(start_sec + duration * rel_end, 3)

            expression = act.get("expression", st["expression"])
            reaction_cue = act.get("reaction_cue")
            gesture = act.get("gesture")
            is_primary = bool(act.get("is_primary", a_idx == 0))

            # Release a previously held prop when switching to another prop or an
            # unrelated action (e.g. surprised, inspect, wave, fix with wrench).
            if st["held_prop_id"] and verb not in (HOLD_ATTACH_VERBS | MOVEMENT_VERBS | RELEASE_PROP_VERBS):
                if target_prop_id != st["held_prop_id"]:
                    old_pid = st["held_prop_id"]
                    prop_state[old_pid]["held_by"] = None
                    prop_state[old_pid]["position"] = list(prop_pos_start[old_pid])
                    st["held_prop_id"] = None

            # Update continuity state for prop interactions.
            held_during = st["held_prop_id"]
            if target_prop_id and target_prop_id in prop_state:
                if verb in (HOLD_ATTACH_VERBS | {"fix"}):
                    prop_state[target_prop_id]["held_by"] = cid
                    st["held_prop_id"] = target_prop_id
                    held_during = target_prop_id
                    prop_state[target_prop_id]["position"] = list(end_pos)
                elif verb in RELEASE_PROP_VERBS:
                    release_to = act.get("release_to_character_id")
                    if release_to and release_to in char_state:
                        prop_state[target_prop_id]["held_by"] = release_to
                        prop_state[target_prop_id]["position"] = list(
                            char_state[release_to]["position"]
                        )
                        char_state[release_to]["held_prop_id"] = target_prop_id
                    else:
                        prop_state[target_prop_id]["held_by"] = None
                        if "prop_end_position" in act:
                            prop_state[target_prop_id]["position"] = list(act["prop_end_position"])
                        else:
                            prop_state[target_prop_id]["position"] = list(end_pos)
                    if st["held_prop_id"] == target_prop_id:
                        st["held_prop_id"] = None

            # Keep held prop moving with character during walk/carry.
            if verb in MOVEMENT_VERBS and st["held_prop_id"]:
                prop_state[st["held_prop_id"]]["position"] = list(end_pos)

            # Update persistent character state.
            st["position"] = list(end_pos)
            st["facing"] = facing
            st["expression"] = expression

            compiled_actions.append(
                {
                    "character_id": cid,
                    "verb": verb,
                    "is_primary": is_primary,
                    "description": act.get("description", ""),
                    "from_position": start_pos,
                    "to_position": end_pos,
                    "facing": facing,
                    "ground_z": st["ground_z"],
                    "expression": expression,
                    "gesture": gesture,
                    "reaction_cue": reaction_cue,
                    "target_prop_id": target_prop_id,
                    "held_prop_id": held_during,
                    "release_to_character_id": act.get("release_to_character_id"),
                    "look_at": act.get("look_at"),
                    "action_start_sec": action_start,
                    "action_peak_sec": action_peak,
                    "action_end_sec": action_end,
                    "talking": bool(act.get("talking", False)),
                }
            )

        # Apply explicit prop state changes (e.g., door open, pipe leaking -> fixed, steam on).
        prop_events = raw_beat.get("prop_events", [])
        for ev in prop_events:
            pid = ev["prop_id"]
            if pid not in prop_state:
                raise ValueError(f"Beat {beat_id}: unknown prop_id '{pid}'")
            if "state" in ev:
                prop_state[pid]["state"] = ev["state"]
            if "position" in ev:
                prop_state[pid]["position"] = list(ev["position"])

        char_pos_end = {cid: list(st["position"]) for cid, st in char_state.items()}
        prop_pos_end = {pid: list(st["position"]) for pid, st in prop_state.items()}

        camera = _compute_camera_focus(
            {**raw_beat, "character_actions": compiled_actions},
            char_pos_start,
            char_pos_end,
            prop_pos_end,
        )

        transition_in, cut_reason = _choose_transition(idx, prev_compiled, {
            **raw_beat,
            "location_id": location_id,
            "character_actions": compiled_actions,
            "camera": camera,
        })

        compiled_beat = {
            "beat_id": beat_id,
            "index": idx,
            "start_sec": start_sec,
            "end_sec": end_sec,
            "duration_sec": duration,
            "narration": narration,
            "keywords": raw_beat.get("keywords", []),
            "location_id": location_id,
            "lighting": lighting,
            "transition_in": transition_in,
            "cut_reason": cut_reason,
            "camera": camera,
            "character_actions": compiled_actions,
            "prop_events": prop_events,
            "ambient_events": raw_beat.get("ambient_events", []),
            "sfx_cues": raw_beat.get("sfx_cues", []),
            "continuity_start": {
                "characters": char_pos_start,
                "props": prop_pos_start,
            },
            "continuity_end": {
                "characters": copy.deepcopy(char_state),
                "props": copy.deepcopy(prop_state),
            },
        }
        compiled_beats.append(compiled_beat)
        prev_compiled = compiled_beat

    return {
        "engine_version": ENGINE_VERSION,
        "story_id": story["story_id"],
        "title": story["title"],
        "account_identity": story["account_identity"],
        "reference_note": story.get(
            "reference_note",
            "Animated storytelling technique inspired by Rick's Clips; identity & story remain Muse Wulan / target account.",
        ),
        "format": {
            "width": int(story.get("format", {}).get("width", 1080)),
            "height": int(story.get("format", {}).get("height", 1920)),
            "fps": int(story.get("format", {}).get("fps", 30)),
            "total_duration_sec": round(cursor, 3),
        },
        "master_environment": env,
        "characters": story["characters"],
        "props": story["props"],
        "beats": compiled_beats,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Compile a story JSON into a locked timeline JSON.")
    parser.add_argument("story", type=Path, help="Input story JSON path")
    parser.add_argument("-o", "--output", type=Path, required=True, help="Output timeline JSON path")
    args = parser.parse_args()

    story = json.loads(args.story.read_text(encoding="utf-8"))
    timeline = compile_storyboard(story)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(timeline, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(
        f"Compiled {len(timeline['beats'])} beats, "
        f"total duration {timeline['format']['total_duration_sec']:.2f}s -> {args.output}"
    )


if __name__ == "__main__":
    main()

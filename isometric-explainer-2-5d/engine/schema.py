"""Data contract and constants for the Muse Wulan Animation Engine.

Designed to upgrade only the animation layer (storyboard mapping, action sync,
camera direction, character animation, scene continuity, story-driven editing,
and automatic pre-render validation) without altering Muse Wulan's main workflow.
"""

from __future__ import annotations

from typing import Dict, List, Set

ENGINE_VERSION = "2.0.0"

# Supported articulated character action verbs.
ACTION_VERBS: Set[str] = {
    "idle_breathe",
    "walk_to",
    "run_to",
    "point_at",
    "wave",
    "nod",
    "head_shake",
    "open_door",
    "pick_up",
    "hold",
    "carry_to",
    "put_down",
    "pour",
    "inspect",
    "fix",
    "hand_over",
    "sip_drink",
    "react_surprised",
    "react_happy",
    "react_worried",
    "react_relieved",
    "cheer",
    "sit",
    "talk",
}

# Verbs that visibly change character position in world space.
MOVEMENT_VERBS: Set[str] = {"walk_to", "run_to", "carry_to"}

# Verbs that interact with a prop and require a valid target_prop_id.
PROP_REQUIRED_VERBS: Set[str] = {
    "pick_up",
    "hold",
    "carry_to",
    "put_down",
    "pour",
    "fix",
    "hand_over",
    "sip_drink",
}

# Verbs that attach a prop to the character's hand while active.
HOLD_ATTACH_VERBS: Set[str] = {"pick_up", "hold", "carry_to", "pour", "sip_drink"}

# Verbs that release a held prop at the end of the beat.
RELEASE_PROP_VERBS: Set[str] = {"put_down", "hand_over"}

# Verbs that are allowed to be passive only when explicitly supporting another actor.
PASSIVE_VERBS: Set[str] = {"idle_breathe"}

# Supported facial expression states.
EXPRESSIONS: Set[str] = {
    "neutral",
    "happy",
    "excited",
    "surprised",
    "worried",
    "focused",
    "relieved",
    "sad",
    "proud",
}

# Supported story-driven camera framing modes.
CAMERA_FRAMINGS: Set[str] = {
    "wide_establishing",
    "medium_action",
    "closeup_reaction",
    "over_shoulder_prop",
    "cutaway_interior",
    "pan_follow",
}

# Camera zoom ranges (isometric world scale multipliers) per framing.
CAMERA_ZOOM_BY_FRAMING: Dict[str, float] = {
    "wide_establishing": 0.92,
    "medium_action": 1.18,
    "closeup_reaction": 1.48,
    "over_shoulder_prop": 1.32,
    "cutaway_interior": 1.22,
    "pan_follow": 1.15,
}

# Supported story-driven transition / edit types.
TRANSITIONS: Set[str] = {
    "start",
    "hard_cut_on_action",
    "match_pan",
    "cutaway_reveal",
    "reaction_cut",
    "dissolve_time_skip",
}

# Lighting presets (consistent across continuous scenes).
LIGHTING_PRESETS: Set[str] = {
    "morning_warm",
    "day_clear",
    "golden_afternoon",
    "dusk_amber",
    "night_warm_lamps",
}

# Keyword-to-verb mapping used as fallback/sanity check when validating
# narration text (Indonesian + English common storytelling verbs).
NARRATION_ACTION_HINTS: Dict[str, Set[str]] = {
    "berjalan": {"walk_to", "carry_to"},
    "jalan": {"walk_to", "carry_to"},
    "melangkah": {"walk_to"},
    "datang": {"walk_to", "wave"},
    "menuju": {"walk_to", "carry_to"},
    "berlari": {"run_to"},
    "buka": {"open_door"},
    "membuka": {"open_door"},
    "pintu": {"open_door"},
    "ambil": {"pick_up", "hold"},
    "mengambil": {"pick_up", "hold"},
    "angkat": {"pick_up", "carry_to"},
    "membawa": {"carry_to", "hold"},
    "tuang": {"pour"},
    "menuang": {"pour"},
    "menuangkan": {"pour"},
    "seduh": {"pour"},
    "kaget": {"react_surprised"},
    "terkejut": {"react_surprised"},
    "bocor": {"react_surprised", "inspect", "fix"},
    "periksa": {"inspect"},
    "memeriksa": {"inspect"},
    "mengecek": {"inspect"},
    "lihat": {"inspect", "point_at"},
    "melihat": {"inspect", "point_at"},
    "tunjuk": {"point_at"},
    "menunjuk": {"point_at"},
    "perbaiki": {"fix"},
    "memperbaiki": {"fix"},
    "kencangkan": {"fix"},
    "putar": {"fix"},
    "serahkan": {"hand_over"},
    "memberikan": {"hand_over"},
    "minum": {"sip_drink"},
    "menyeruput": {"sip_drink"},
    "senang": {"react_happy", "cheer", "nod"},
    "lega": {"react_relieved", "react_happy"},
    "tersenyum": {"react_happy", "wave", "nod"},
    "salam": {"wave"},
    "menyapa": {"wave"},
    "melambai": {"wave"},
    "cemas": {"react_worried"},
    "panik": {"react_worried", "react_surprised"},
    "walk": {"walk_to", "carry_to"},
    "open": {"open_door"},
    "pick": {"pick_up"},
    "pour": {"pour"},
    "inspect": {"inspect"},
    "fix": {"fix"},
    "surprised": {"react_surprised"},
    "happy": {"react_happy", "cheer"},
    "wave": {"wave"},
}

# Safe screen margins for active subjects (in normalized 0..1 coordinates).
SAFE_MARGIN_X = 0.10
SAFE_MARGIN_Y_TOP = 0.12
SAFE_MARGIN_Y_BOTTOM = 0.25  # Keep clear of bottom subtitle band.

# Required top-level fields for story input and compiled timeline.
REQUIRED_STORY_KEYS: List[str] = [
    "story_id",
    "title",
    "account_identity",
    "master_environment",
    "characters",
    "props",
    "beats",
]

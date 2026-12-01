import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from vox_transitions import assign


def scene(template, surface=None, span=4.0, transition=None, id="s"):
    config = {"surface": surface} if surface else {}
    return {"id": id, "template": template, "config": config, "span": span, "transition": transition}


def test_surface_change_gets_paper_and_next_cut_stays_hard():
    kinds = assign([scene("title_plate", "dark"), scene("photo_card", "paper"), scene("photo_card", "paper")])
    assert kinds == ["paper", "cut"]


def test_automatic_transitions_never_follow_each_other():
    scenes = [scene("title_plate", "dark")] + [scene("cutout_behind") for _ in range(6)]
    kinds = assign(scenes)
    assert all(not (a != "cut" and b != "cut") for a, b in zip(kinds, kinds[1:]))
    assert kinds.count("cut") >= len(kinds) // 2


def test_picks_by_incoming_scene():
    assert assign([scene("title_plate", "dark"), scene("footage_full")]) == ["flicker"]
    assert assign([scene("footage_full"), scene("badge_stack")] + [scene("outro", "dark")] * 4)[0] == "push"


def test_short_scene_keeps_hard_cut():
    assert assign([scene("title_plate", "dark"), scene("photo_card", "paper", span=0.8)]) == ["cut"]


def test_explicit_choice_wins_and_is_validated():
    kinds = assign([scene("title_plate", "dark"), scene("photo_card", "paper", transition="flash"),
                    scene("title_plate", "dark", transition="push")])
    assert kinds == ["flash", "push"]
    with pytest.raises(ValueError, match="未知转场"):
        assign([scene("title_plate"), scene("outro", transition="zoom")])


def test_paper_sweep_may_follow_another_transition_but_never_repeats():
    kinds = assign([scene("title_plate", "dark"), scene("footage_full"), scene("photo_card", "paper"),
                    scene("title_plate", "dark"), scene("photo_card", "paper")])
    assert kinds == ["flicker", "paper", "cut", "flash"]

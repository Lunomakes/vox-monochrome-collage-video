KINDS = ("cut", "paper", "flash", "push", "flicker")
MIN_SPAN = 1.2
SFX = {"paper": "paper", "flash": "shutter"}
OVERLAY = {"paper", "flash", "flicker"}
PAPER_SCENES = {"question_card", "diagram"}
PERSON_SCENES = {"photo_card", "cutout_behind"}
FOOTAGE_SCENES = {"footage_full", "footage_square"}
PUSH_SCENES = {"title_plate", "badge_stack", "question_card"}


def is_paper(scene):
    return scene["config"].get("surface") == "paper" or scene["template"] in PAPER_SCENES


def candidates(previous, current):
    options = []
    if is_paper(current) and not is_paper(previous):
        options.append("paper")
    if current["template"] in PERSON_SCENES:
        options.append("flash")
    if current["template"] in FOOTAGE_SCENES:
        options.append("flicker")
    if current["template"] in PUSH_SCENES or is_paper(previous) != is_paper(current):
        options.append("push")
    return options


def assign(scenes):
    # Hard cuts stay the majority: apart from the paper sweep onto paper, an automatic transition only follows a hard cut.
    kinds = []
    for i in range(1, len(scenes)):
        previous, current = scenes[i - 1], scenes[i]
        chosen = current.get("transition")
        if chosen is not None:
            if chosen not in KINDS:
                raise ValueError(f"{current['id']}：未知转场 {chosen}，可用 {' / '.join(KINDS)}")
            kinds.append(chosen)
            continue
        used = [kind for kind in kinds if kind != "cut"]
        fresh = [kind for kind in candidates(previous, current) if not used or kind != used[-1]]
        too_short = min(previous["span"], current["span"]) < MIN_SPAN
        if fresh[:1] != ["paper"]:
            fresh = [] if kinds and kinds[-1] != "cut" else fresh
        kinds.append("cut" if too_short or not fresh else fresh[0])
    return kinds

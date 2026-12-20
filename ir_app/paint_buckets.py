def solo_place(place: int) -> int:
    """1 -> +5 ... 6 -> 0, 7 -> -1"""
    if place < 1:
        return 0
    return 6 - place


def team_rank(rank: int) -> int:
    if rank < 1:
        return 0
    return 6 - rank


def box_reward(last_place: int | None, knockout_king: bool) -> int:
    total = 0
    if last_place is not None:
        total += solo_place(last_place)
    if knockout_king:
        total += 6
    return total


BOT_NAMES = [
    "NeonFox", "CubePunch", "PixelKai", "GlowBear", "VoidNova",
    "TurboMiz", "RumbleX", "ChromeJay", "BlitzOrb", "ShadowPip",
]

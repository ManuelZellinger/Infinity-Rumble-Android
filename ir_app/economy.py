"""Economy parity with Swift — Star Drop / Big Box / rarities."""
from __future__ import annotations

import hashlib
import random
from dataclasses import dataclass
from typing import List, Optional

RARITY_NAMES = ["common", "rare", "epic", "mythic", "legendary"]


def roll_rarity(luck: int = 0) -> int:
    """luck 0..4 shifts weights toward higher tiers."""
    w = [50, 28, 14, 6, 2]
    for i in range(5):
        if i >= luck:
            w[i] += 4 * luck
        else:
            w[i] = max(2, w[i] - 3 * luck)
    total = sum(w)
    r = random.randrange(total)
    for i, wi in enumerate(w):
        r -= wi
        if r < 0:
            return i
    return 0


@dataclass
class LootReward:
    kind: str
    rarity: int
    amount: int
    item_id: Optional[str]
    label: str


def roll_item(rarity: int, de: bool = True) -> LootReward:
    kind_roll = random.randint(0, 100)
    if kind_roll < 40:
        coins = 15 + rarity * 35 + random.randint(0, 20)
        return LootReward("coins", rarity, coins, None, f"{coins} Münzen" if de else f"{coins} coins")
    if kind_roll < 60:
        return LootReward("weapon", rarity, 1, f"w_{rarity}", "Waffe" if de else "Weapon")
    if kind_roll < 75:
        return LootReward("glove", rarity, 1, f"g_{rarity}", "Handschuhe" if de else "Gloves")
    if kind_roll < 90:
        return LootReward("skin", rarity, 1, f"s_{rarity}", "Skin")
    return LootReward("shield", rarity, 1, f"sh_{rarity}", "Schild" if de else "Shield")


def open_star(luck: int = 0, de: bool = True) -> LootReward:
    return roll_item(roll_rarity(luck), de)


def open_big(luck: int = 0, de: bool = True) -> List[LootReward]:
    """1–20 items; count independent of rarity."""
    n = random.randint(1, 20)
    return [roll_item(roll_rarity(luck), de) for _ in range(n)]


def star_available(buckets: int, claimed: int) -> int:
    return max(0, buckets // 10 - claimed)


def big_available(buckets: int, claimed: int) -> int:
    return max(0, buckets // 100 - claimed)


def seal(player_id: str, coins: int, buckets: int, star_c: int, big_c: int) -> str:
    raw = f"{player_id}|{coins}|{buckets}|{star_c}|{big_c}|IR.v1"
    return hashlib.sha256(raw.encode()).hexdigest()

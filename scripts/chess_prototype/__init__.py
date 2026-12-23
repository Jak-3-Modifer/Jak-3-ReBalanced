"""Zero-dependency chess engine and configurable 100-200 Elo AI prototype."""

from .ai import (
    MAX_NOVICE_ELO,
    MIN_NOVICE_ELO,
    Elo175Bot,
    Greedy1PlyBot,
    MinimaxBot,
    Novice400Bot,
    NoviceBot,
    NoviceConfig,
    RandomBot,
    config_for_elo,
)
from .engine import Board, Move

__all__ = [
    "Board",
    "Move",
    "MIN_NOVICE_ELO",
    "MAX_NOVICE_ELO",
    "NoviceConfig",
    "NoviceBot",
    "config_for_elo",
    "RandomBot",
    "Elo175Bot",
    "Novice400Bot",
    "Greedy1PlyBot",
    "MinimaxBot",
]

"""💡 「もしかして」候補の判定をまとめる。"""

import difflib
from collections.abc import Iterable

# 📌 キーワードの打ち間違いにも候補を出せるよう一覧を持つ
KEYWORDS = (
    "say", "add", "if", "else", "repeat", "recipe", "serve", "ask",
    "try", "rescue", "while", "break", "continue", "import",
    "true", "false",
)


def _normalize(name: str) -> str:
    # 💡 大文字小文字と下線の有無だけの違いは同じ名前として比べる
    return name.lower().replace("_", "")


def _distance(left: str, right: str) -> int:
    # 💡 短い名前では編集距離のほうが類似度より素直に効く
    previous = list(range(len(right) + 1))
    before_previous: list[int] = []
    for i, a in enumerate(left, 1):
        current = [i]
        for j, b in enumerate(right, 1):
            best = min(
                previous[j] + 1, current[j - 1] + 1,
                previous[j - 1] + (a != b),
            )
            # 💡 隣り合う文字の入れ替え（sya → say）は 1 手として数える
            if (
                i > 1 and j > 1
                and a == right[j - 2] and left[i - 2] == b
            ):
                best = min(best, before_previous[j - 2] + 1)
            current.append(best)
        before_previous, previous = previous, current
    return previous[-1]


def close_names(name: str, candidates: Iterable[str], limit: int = 3) -> list[str]:
    """💡 近い名前を、近い順に最大 limit 件返す。"""
    pool = sorted({c for c in candidates if c and c != name})
    scored: list[tuple[int, float, str]] = []
    target = _normalize(name)
    for candidate in pool:
        normalized = _normalize(candidate)
        if normalized == target:
            scored.append((0, 1.0, candidate))
            continue
        distance = _distance(target, normalized)
        ratio = difflib.SequenceMatcher(None, target, normalized).ratio()
        prefix = normalized.startswith(target) or target.startswith(normalized)
        # 💡 1〜2 文字違い、前方一致、類似度が高いものを候補にする。
        # 短い名前は 1 文字違いまで（砂糖と卵のような無関係を出さない）
        limit = 1 if min(len(target), len(normalized)) <= 3 else 2
        if distance <= limit or (
            prefix and min(len(target), len(normalized)) >= 3
        ) or ratio >= 0.72:
            scored.append((distance, -ratio, candidate))
    scored.sort(key=lambda item: (item[0], item[1], item[2]))
    return [candidate for _, _, candidate in scored[:limit]]


def suggestion(name: str, candidates: Iterable[str]) -> str:
    """💡 エラーメッセージへ添える候補文を作る。"""
    close = close_names(name, candidates)
    if not close:
        return ""
    joined = "、".join(f"'{candidate}'" for candidate in close)
    return f"（もしかして {joined} ですか）"

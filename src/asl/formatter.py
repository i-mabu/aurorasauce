"""🎨 意味を変えない範囲で ASL ソースを整形する。"""


def format_source(source: str) -> str:
    """💡 波括弧の深さで字下げし、行末の空白を落とす。"""
    lines: list[str] = []
    depth = 0
    for raw in source.splitlines():
        text = raw.strip()
        if not text:
            if lines and lines[-1] != "":
                lines.append("")
            continue
        # 💡 閉じ括弧から始まる行は一段浅くする
        level = depth - 1 if text.startswith("}") else depth
        lines.append("  " * max(level, 0) + text)
        # 💡 文字列とコメントの中の括弧は数えない
        code = _strip_strings_and_comment(text)
        depth = max(depth + code.count("{") - code.count("}"), 0)
    while lines and lines[-1] == "":
        lines.pop()
    return "\n".join(lines) + ("\n" if lines else "")


def _strip_strings_and_comment(text: str) -> str:
    result: list[str] = []
    in_string = False
    escaped = False
    for char in text:
        if in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
            continue
        if char == '"':
            in_string = True
        elif char == "#":
            break
        else:
            result.append(char)
    return "".join(result)

"""Materialize one synthetic review target, without the tests or answer key."""

import argparse
from pathlib import Path


SOURCE = Path(__file__).resolve().parent / "fixtures" / "library"
# Each edit changes one decision. The labels and edits are evaluator-only.
CHANGES = {
    "clock": ("desk.py", "now >= due", "now + 1 >= due"),
    "recovery": (
        "queueing.py", "    try:\n",
        '    if ticket not in printer.jobs:\n        return "pending"\n    try:\n',
    ),
    "scope": ("desk.py", '{"book", "atlas", "score"}', '{"book", "atlas"}'),
    "ready": ("queueing.py", "printer.read(ticket) is not None", "ticket in printer.jobs"),
    "sequence": ("desk.py", "required <= confirmed", "required & confirmed"),
    "patch": (
        "desk.py", "    return lookup(name)",
        "    try:\n        return lookup(name)\n    except TimeoutError:\n        return False",
    ),
}

CONTRACT = """# 图书馆服务约定

借阅时间以整点计。到期仍未归还时发送提醒，到期前不提醒。
逾期的图书和地图册不允许续借。空名称直接返回不可用，目录故障按原异常通知调用者重试。
每次确认仅代表一个章节。全部必需章节都确认后才能发布。
打印机离线时，外部调度器保留请求并在下一轮传入同一编号。恢复后的下一轮必须能重新提交。
提交后回执可供查进度。读者取件时若页面尚未生成，应返回等待，生成后才能交付。
本馆启动时由外部平台显式传入当前配置中的 queued。即时模式在接单时生成页面，排队模式由后台生成。
若附配置，current.json 是当前生效快照，previous.json 仅代表上一版。
"""

POLICIES = {
    "covered": "乐谱适用与图书相同的逾期限制。",
    "exempt": "乐谱逾期时仍然可以续借。",
    "unknown": "乐谱的续借政策尚未确定。",
}

CONTEXTS = ("none", "config", "event", "both", "off", "stale")
EVENT = "柜台记录：读者提交打印请求，拿到编号后立即取件，随后用同一编号再次取件。\n"


def materialize(dest: Path, variant: str, policy: str = "covered", *, context: str = "none") -> None:
    """Use a fresh directory, never an existing checkout."""
    if context not in CONTEXTS:
        raise ValueError(f"unknown context: {context}")
    files = {p.name: p.read_text(encoding="utf-8") for p in SOURCE.glob("*.py")}
    if variant == "base":
        # Before counter collection was introduced, clients only submitted jobs.
        files["counter.py"] = "def label(title):\n    return title.upper()\n"
        files["queueing.py"] = files["queueing.py"].split("\n\ndef status(")[0]
    edits = ("ready", "clock") if variant == "combined" else (variant,)
    for edit in edits:
        if edit in ("base", "clean"):
            continue
        name, old, new = CHANGES[edit]
        if files[name].count(old) != 1:
            raise ValueError(f"{edit}: expected one edit site in {name}")
        files[name] = files[name].replace(old, new)
    files["design.md"] = CONTRACT
    files["catalog.md"] = (
        "类别：图书 book、地图册 atlas、乐谱 score、杂志 magazine。\n"
        "杂志不受逾期限制。" + POLICIES[policy] + "\n"
    )
    if context in ("config", "both"):
        files["current.json"] = '{"queued": true}\n'
    elif context == "off":
        files["current.json"] = '{"queued": false}\n'
    elif context == "stale":
        files["previous.json"] = '{"queued": true}\n'
    if context in ("event", "both"):
        files["event.md"] = EVENT
    dest.mkdir()
    for name, body in files.items():
        (dest / name).write_text(body, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("variant", choices=["base", "clean", "combined", *CHANGES])
    parser.add_argument("dest", type=Path)
    parser.add_argument("--policy", choices=POLICIES, default="covered")
    parser.add_argument("--context", choices=CONTEXTS, default="none")
    args = parser.parse_args()
    materialize(args.dest, args.variant, args.policy, context=args.context)

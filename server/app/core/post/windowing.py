"""Window expansion: turn hit points into evidence blocks with surrounding context."""

from __future__ import annotations

from collections import defaultdict

from ..types import Candidate, Hit, Message


def _build_index(messages: list[Message]) -> dict[str, list[Message]]:
    """Group messages by conversation_id, sorted by message_id."""
    groups: dict[str, list[Message]] = defaultdict(list)
    for m in messages:
        groups[m.conversation_id].append(m)
    for msgs in groups.values():
        msgs.sort(key=lambda m: m.message_id)
    return groups


def expand_windows(
    hits: list[Hit],
    messages: list[Message],
    *,
    k: int = 5,
    merge_overlaps: bool = True,
) -> list[Candidate]:
    """Expand each hit into a window of +/- *k* messages, merge overlaps."""
    index = _build_index(messages)

    raw_windows: list[tuple[str, int, int, float, list[str]]] = []

    for hit in hits:
        conv_msgs = index.get(hit.conversation_id)
        if not conv_msgs:
            continue

        ids = [m.message_id for m in conv_msgs]
        try:
            pos = ids.index(hit.message_id)
        except ValueError:
            continue

        start = max(0, pos - k)
        end = min(len(ids) - 1, pos + k)
        raw_windows.append((
            hit.conversation_id,
            ids[start],
            ids[end],
            hit.score,
            hit.matched_terms,
        ))

    if not raw_windows:
        return []

    if merge_overlaps:
        raw_windows.sort(key=lambda w: (w[0], w[1]))
        merged: list[tuple[str, int, int, float, list[str]]] = [raw_windows[0]]
        for cid, s, e, sc, mt in raw_windows[1:]:
            prev = merged[-1]
            if cid == prev[0] and s <= prev[2] + 1:
                all_terms = list(dict.fromkeys(prev[4] + mt))
                merged[-1] = (cid, prev[1], max(prev[2], e), max(prev[3], sc), all_terms)
            else:
                merged.append((cid, s, e, sc, mt))
        raw_windows = merged

    candidates: list[Candidate] = []
    for cid, start_id, end_id, score, matched in raw_windows:
        conv_msgs = index[cid]
        block_msgs = [m for m in conv_msgs if start_id <= m.message_id <= end_id]
        text_block = "\n".join(
            f"[{m.speaker or '?'}] {m.text}" for m in block_msgs
        )
        speakers = list(dict.fromkeys(m.speaker for m in block_msgs if m.speaker))
        hit_ids = [
            m.message_id for m in block_msgs
            if any(t.lower() in m.text.lower() for t in matched)
        ]

        candidates.append(Candidate(
            conversation_id=cid,
            start_message_id=start_id,
            end_message_id=end_id,
            score=score,
            matched_terms=matched,
            raw_text_block=text_block,
            meta={
                "hit_message_ids": hit_ids,
                "speakers": speakers,
            },
        ))

    return candidates

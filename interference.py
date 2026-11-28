"""Parte a implementar pelo grupo. Consulte ENUNCIADO.pdf."""
import ir
from backend_api import REGISTERS, CFG, BasicBlock, Liveness


def _defs(instr):
    return list(ir.defs(instr))


def _move_src(instr):
    """Se for Move(dst, src), devolve src; senão None."""
    return instr.src if isinstance(instr, ir.Move) else None


def _add_edge(graph, a, b):
    if a != b:
        graph[a].add(b)
        graph[b].add(a)


def build_interference(cfg, points, ranges):
    instructions = cfg.function.instructions

    graph = {lr: set() for lr in ranges.values()}

    if cfg.entry is not None and instructions:
        first = cfg.blocks[cfg.entry].start
        entry_lrs = list({ranges[(first, "before", v)] for v in points.before[first]})
        for a in range(len(entry_lrs)):
            for b in range(a + 1, len(entry_lrs)):
                _add_edge(graph, entry_lrs[a], entry_lrs[b])

    for i, instr in enumerate(instructions):
        src = _move_src(instr)
        excluded = None
        if src is not None and src in points.before[i]:
            excluded = ranges[(i, "before", src)]

        for d in _defs(instr):
            lr_d = ranges[(i, "after", d)]
            for v in points.after[i]:
                lr_v = ranges[(i, "after", v)]
                if lr_v == lr_d or lr_v == excluded:
                    continue
                _add_edge(graph, lr_d, lr_v)

    return graph
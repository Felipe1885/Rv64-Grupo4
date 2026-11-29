"""Parte a implementar pelo grupo. Consulte ENUNCIADO.pdf."""
from ir import defs, Move
from backend_api import REGISTERS, CFG, BasicBlock, Liveness


def _add_edge(graph, a, b):
    if a != b:
        graph[a].add(b)
        graph[b].add(a)


def build_interference(cfg, points, ranges):
    """Retorna o grafo de interferência da função."""
    instructions = cfg.function.instructions

    graph = {lr: set() for lr in ranges.values()}

    # Adiciona arestas para os LRs que interferem no início da função
    if cfg.entry is not None and instructions:
        first = cfg.blocks[cfg.entry].start
        entry_lrs = list({ranges[(first, "before", v)] for v in points.before[first]})
        for a in range(len(entry_lrs)):
            for b in range(a + 1, len(entry_lrs)):
                _add_edge(graph, entry_lrs[a], entry_lrs[b])

    # Para cada instrução, adiciona arestas entre os LRs definidos e os LRs vivos após a instrução, 
    # exceto o LR definido e o LR da fonte de um Move (se houver)
    for i, instr in enumerate(instructions):
        src = instr.src if isinstance(instr, Move) else None
        excluded = None
        if src is not None and src in points.before[i]:
            excluded = ranges[(i, "before", src)]

        for d in defs(instr):
            lr_d = ranges[(i, "after", d)]
            for v in points.after[i]:
                lr_v = ranges[(i, "after", v)]
                if lr_v == lr_d or lr_v == excluded:
                    continue
                _add_edge(graph, lr_d, lr_v)

    return graph
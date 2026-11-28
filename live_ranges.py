"""Construa os LRs globais da função. Consulte ENUNCIADO.pdf."""
import ir
from ir import VReg


def _defs(instr):
    """VRegs definidos pela instrução"""
    return list(ir.defs(instr))


def _make_vreg(cfg, lr_id):
    """VReg que representa um LR: VReg(owner, id), owner = símbolo da função"""
    return VReg(cfg.function.function, lr_id)


class _UnionFind:
    def __init__(self):
        self.parent = {}

    def add(self, x):
        self.parent.setdefault(x, x)

    def find(self, x):
        root = x
        while self.parent[root] != root:
            root = self.parent[root]
        while self.parent[x] != root: 
            self.parent[x], x = root, self.parent[x]
        return root

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[ra] = rb


def build_live_ranges(cfg, points):
    instructions = cfg.function.instructions
    uf = _UnionFind()

    for i, instr in enumerate(instructions):
        for v in points.before[i]:
            uf.add((i, "before", v))
        for v in points.after[i]:
            uf.add((i, "after", v))
        for d in _defs(instr):
            uf.add((i, "after", d))

    for i, instr in enumerate(instructions):
        defined = set(_defs(instr))
        for v in points.before[i] & points.after[i]:
            if v not in defined:
                uf.union((i, "before", v), (i, "after", v))

    for start, block in cfg.blocks.items():
        for i in range(block.start, block.stop - 1):
            for v in points.after[i] & points.before[i + 1]:
                uf.union((i, "after", v), (i + 1, "before", v))
        last = block.stop - 1
        for s in block.successors:
            for v in points.after[last] & points.before[s]:
                uf.union((last, "after", v), (s, "before", v))

    root_to_lr = {}
    ranges = {}
    for p in uf.parent:
        r = uf.find(p)
        if r not in root_to_lr:
            root_to_lr[r] = _make_vreg(cfg, len(root_to_lr))
        ranges[p] = root_to_lr[r]
    return ranges
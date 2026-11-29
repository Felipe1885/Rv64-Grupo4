"""Construa os LRs globais da função. Consulte ENUNCIADO.pdf."""
from ir import VReg, defs


# Classe auxiliar para representar as partições de um conjunto de elementos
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
    """Retorna um dicionário que mapeia cada ponto de vida para o LR correspondente."""
    instructions = cfg.function.instructions
    uf = _UnionFind()

    # Adiciona todos os pontos de vida como elementos do Union-Find
    for i, instr in enumerate(instructions):
        for v in points.before[i]:
            uf.add((i, "before", v))
        for v in points.after[i]:
            uf.add((i, "after", v))
        for d in defs(instr):
            uf.add((i, "after", d))

    # Para cada instrução, une os pontos de vida que representam o mesmo LR (vivo antes e depois da instrução, exceto se definido na instrução)
    for i, instr in enumerate(instructions):
        defined = set(defs(instr))
        for v in points.before[i] & points.after[i]:
            if v not in defined:
                uf.union((i, "before", v), (i, "after", v))

    # Para cada bloco, une os pontos de vida que representam o mesmo LR entre instruções consecutivas e entre o final de um bloco e o início de seus sucessores
    for start, block in cfg.blocks.items():
        for i in range(block.start, block.stop - 1):
            for v in points.after[i] & points.before[i + 1]:
                uf.union((i, "after", v), (i + 1, "before", v))
        last = block.stop - 1
        for s in block.successors:
            for v in points.after[last] & points.before[s]:
                uf.union((last, "after", v), (s, "before", v))

    # Cria um LR para cada conjunto de pontos de vida unidos e mapeia cada ponto de vida para o LR correspondente
    root_to_lr = {}
    ranges = {}
    for p in uf.parent:
        r = uf.find(p)
        if r not in root_to_lr:
            root_to_lr[r] = VReg(cfg.function.function, len(root_to_lr))
        ranges[p] = root_to_lr[r]
    return ranges
"""Parte a implementar pelo grupo. Consulte ENUNCIADO.pdf."""
from backend_api import REGISTERS, CFG, BasicBlock, InstructionLiveness, Liveness
from ir import defs, uses

def solve_liveness(cfg):
    """Retorna os conjuntos de VRegs vivos no início e no final de cada bloco."""
    # Para cada bloco, calcula USE e DEF
    block_use = {}
    block_def = {}
    for block in cfg.blocks.values():
        block_use[block.start] = set()
        block_def[block.start] = set()
        for instruction in cfg.function.instructions[block.start:block.stop]:
            block_use[block.start] |= uses(instruction) - block_def.get(block.start, set())
            block_def[block.start] |= defs(instruction)
    
    # Itera até que os conjuntos de live_in e live_out não mudem mais
    live_in = {start: set() for start in cfg.blocks}
    live_out = {start: set() for start in cfg.blocks}
    while True:
        old_live_in = live_in.copy()
        old_live_out = live_out.copy()
        for block in cfg.blocks.values():
            live_out[block.start] = set()
            for successor in block.successors:
                live_out[block.start] = live_out[block.start] | live_in[successor]
            live_in[block.start] = block_use[block.start] | (live_out[block.start] - block_def[block.start])
        
        if live_in == old_live_in and live_out == old_live_out:
            break
    
    return Liveness(live_in, live_out)


def solve_instruction_liveness(cfg, liveness):
    """Retorna os conjuntos antes e depois de cada instrução."""
    # Para cada bloco, percorre as instruções de trás para frente salvando os VRegs vivos antes e depois de cada instrução
    before = {}
    after = {}
    for block in cfg.blocks.values():
        live = liveness.live_out[block.start].copy()
        for i in range(block.stop - 1, block.start - 1, -1):
            after[i] = live.copy()
            live -= defs(cfg.function.instructions[i])
            live |= uses(cfg.function.instructions[i])
            before[i] = live.copy()
            
            
    return InstructionLiveness(before, after)

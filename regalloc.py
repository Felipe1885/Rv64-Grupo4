"""Parte a implementar pelo grupo. Consulte ENUNCIADO.pdf."""
from backend_api import REGISTERS, CFG, BasicBlock, Liveness


def allocate(graph, registers=REGISTERS, *, trace=None):
    """Retorna um dicionário que mapeia cada LR para o registrador alocado ou None se não houver registrador disponível (spill)."""
    k = len(registers)

    degree = {node: len(neighbors) for node, neighbors in graph.items()}
    remaining = list(graph)
    removed = set()
    stack = []

    # Simplify: Enquanto houver nós restantes, remove um nó de grau menor que k (se houver) ou o nó de maior grau (potencial spill)
    while remaining:
        low = next((n for n in remaining if degree[n] < k), None)
        if low is not None:
            node, potential = low, False
        else:
            node = max(remaining, key=lambda n: degree[n])
            potential = True

        remaining.remove(node)
        removed.add(node)
        stack.append(node)
        if trace is not None:
            trace.append((node, potential))

        # Atualiza os graus dos vizinhos do nó removido
        for neighbor in graph[node]:
            if neighbor not in removed:
                degree[neighbor] -= 1

    # Select: Atribue registradores aos nós removidos na ordem inversa, evitando conflitos com os vizinhos já alocados
    allocation = {}
    while stack:
        node = stack.pop()
        used = {
            allocation[n]
            for n in graph[node]
            if n in allocation and allocation[n] is not None
        }
        allocation[node] = next((r for r in registers if r not in used), None)

    return allocation
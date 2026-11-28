"""Parte a implementar pelo grupo. Consulte ENUNCIADO.pdf."""
from backend_api import REGISTERS, CFG, BasicBlock, Liveness


def allocate(graph, registers=REGISTERS, *, trace=None):
    k = len(registers)

    degree = {node: len(neighbors) for node, neighbors in graph.items()}
    remaining = list(graph)
    removed = set()
    stack = []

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

        for neighbor in graph[node]:
            if neighbor not in removed:
                degree[neighbor] -= 1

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
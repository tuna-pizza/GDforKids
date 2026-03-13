from dataclasses import dataclass


@dataclass
class Node:
    id: int
    color: str


@dataclass
class Edge:
    src: int
    dst: int


class Graph:
    def __init__(self, nodes, edges):
        self.nodes = nodes
        self.edges = edges

    @property
    def n(self):
        return len(self.nodes)
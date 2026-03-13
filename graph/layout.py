import random


class Layout:

    def __init__(self, graph, pointset):

        self.graph = graph
        self.pointset = pointset

        n = graph.n

        # permutation for internal vertices (1..n-2)
        self.assignment = list(range(n-2))

        random.shuffle(self.assignment)

    def pos(self, vertex):

        if vertex == 0:
            return self.pointset.source

        if vertex == self.graph.n - 1:
            return self.pointset.sink

        # internal vertices
        return self.pointset.points[self.assignment[vertex - 1]]

    def copy(self):

        new = Layout(self.graph, self.pointset)

        new.assignment = self.assignment.copy()

        return new
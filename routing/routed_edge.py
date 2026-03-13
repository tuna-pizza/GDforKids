class RoutedEdge:

    def __init__(self, src, dst, controls):

        self.src = src
        self.dst = dst

        # always store controls as a list
        if controls is None:
            self.controls = []
        else:
            self.controls = list(controls)
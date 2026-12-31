from collections import deque


def shortest_path(graph, start, goal):
    """Return a shortest list of nodes from start to goal, or None."""
    previous = {start: None}
    queue = deque([start])
    while queue:
        node = queue.popleft()
        if node == goal:
            path = []
            while node is not None:
                path.append(node)
                node = previous[node]
            return path[::-1]
        for neighbor in graph.get(node, ()):
            if neighbor not in previous:
                previous[neighbor] = node
                queue.append(neighbor)
    return None

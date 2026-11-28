class DSU: # Disjoint Set Union
    def __init__(self, vertices): # Constructor
        self.parent = {}
        self.rank = {}

        for v in vertices:
            self.parent[v] = v
            self.rank[v] = 0
    def find(self, x): # Find the vertex to use in union
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])
        return self.parent[x]
    
    def union(self, x, y): # Check if the vertices are connected
        found_x = self.find(x)
        found_y = self.find(y)

        if found_x == found_y:
            return

        if self.rank[found_x] < self.rank[found_y]:
            self.parent[found_x] = found_y
        elif self.rank[found_x] > self.rank[found_y]:
            self.parent[found_y] = found_x
        else:
            self.parent[found_y] = found_x
            self.rank[found_x] = self.rank[found_x] + 1

def _reaches_all_vertices(vertices, edges):
    """Check whether the given edges connect every vertex using DFS."""
    if not vertices:
        return True

    adjacency = {vertex: [] for vertex in vertices}
    for u, v, _ in edges:
        adjacency[u].append(v)
        adjacency[v].append(u)

    visited = set()
    stack = [vertices[0]]
    while stack:
        vertex = stack.pop()
        if vertex in visited:
            continue
        visited.add(vertex)
        stack.extend(
            neighbor for neighbor in adjacency[vertex] if neighbor not in visited
        )

    return len(visited) == len(vertices)


def underwaterCablesBaseline(G):
    """Find an MST by checking every possible set of n - 1 edges."""
    vertices, edges = G
    if len(vertices) <= 1:
        return [], 0

    best_edges = None
    best_cost = None
    chosen = []

    def search(edge_index):
        nonlocal best_edges, best_cost
        needed = len(vertices) - 1 - len(chosen)

        if needed == 0:
            # A connected set of n - 1 edges is a spanning tree.
            if _reaches_all_vertices(vertices, chosen):
                cost = sum(edge[2] for edge in chosen)
                if best_cost is None or cost < best_cost:
                    best_edges = chosen.copy()
                    best_cost = cost
            return

        if len(edges) - edge_index < needed:
            return

        # Try both choices for this edge: include it, or leave it out.
        chosen.append(edges[edge_index])
        search(edge_index + 1)
        chosen.pop()
        search(edge_index + 1)

    search(0)
    if best_edges is None:
        return "No spanning tree exists"

    return best_edges, best_cost


def underwaterCablesPrim(G):
    """Find an MST by repeatedly scanning for the cheapest crossing edge."""
    vertices, edges = G
    selected = []
    total_cost = 0

    if not vertices:
        return selected, total_cost

    reached = {vertices[0]}

    while len(reached) < len(vertices):
        cheapest = None

        for u, v, cost in edges:
            # A crossing edge has exactly one endpoint in the current tree.
            if (u in reached) != (v in reached):
                if cheapest is None or cost < cheapest[2]:
                    cheapest = (u, v, cost)

        if cheapest is None:
            return "No spanning tree exists"

        u, v, cost = cheapest
        selected.append(cheapest)
        total_cost += cost
        reached.add(v if u in reached else u)

    return selected, total_cost

def underwaterCablesGreedy(G):
    V, E = G # Split the Graph into Vertices and Edges
    MST = [] # Establish the MST
    total_cost = 0

    if len(V) <= 1: # Base case
        return MST, total_cost

    dsu = DSU(V)
    sorted_edges = sorted(E, key=lambda edge: edge[2]) # Sort edges in ascending cost order

    for u, v, cost in sorted_edges: # For every edge starting with the cheapest, check if the vertices are connected already. If not connected, connect.
        if dsu.find(u) != dsu.find(v):
            MST.append((u, v, cost))
            total_cost = total_cost + cost
            dsu.union(u, v)

            if len(MST) == len(V) - 1: # Once there are V - 1 edges, then the MST is completed
                return MST, total_cost

    return "No spanning tree exists" # If edges cannot get to V - 1, then it cannot become a MST


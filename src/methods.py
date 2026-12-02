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

# DFS function used for Kruskals Alg

def DFS(start, target, graph): # Depth-First Search Function
    stack = [start] # Starts a stack that will be used to figure out which vertices to visit. Starts with the starting vertex.
    visted_list = [] # This list stores vertices that this function has already visited

    while stack: # While there are vertices to explore, continue
        current = stack.pop() # Explores the most recently added vertex first
        if current == target: # If the stack contains the target then a cycle would be made if the edge is implemented
            return True
        if current not in visted_list: # Check if the vertex has been visited before or not
            visted_list.append(current) # Add the newly visted vertex to the list so the function does not have to check again 
            for x, y, cost in graph: # Checks every edge in the MST and checks which direction the edge is going
                if x == current and y not in visted_list: # Check if its the first vertex
                    stack.append(y) # Start at y now
                elif y == current and x not in visted_list: # Check if its the other vertex
                    stack.append(x) # Start at x now
    return False

def kruskals_DFS(n, edges):
    # n = number of vertices
    # edges = list that contains the two vertices connected by an edge and then the cost [vertex1, vertex2, cost]
    mst = [] # The MST graph
    total_cost = 0

    sorted_edges = sorted(edges, key=lambda x: x[2]) # Sorts edges in ascending order of cost/weight
    
    for x, y, cost in sorted_edges:

        # Check if adding the edge creates a cycle using Depth-First Search
        if not DFS(x, y, mst):

            mst.append((x, y, cost))
            total_cost += cost

        if len(mst) == n - 1: # a MST contains the number of (vertices - 1) edges. So if this is reached, end algorithm
            break

    if len(mst) != n - 1: # If a MST cannot be created return nothing. Also used for error handling.
        print("Unable to create MST")
        return None, None

    return mst, total_cost


<h1 align="center">Planning and Analysis </h1>
<h3 align="center">Team Members: Ritesh Ojha, Rivan Deets, Tyler Biss, Krish Yendluri </h3>

## Problem Formulation

The objective of the Underwater Cables problem is to connect all $n$ island data centers while minimizing the total cost of laying fiber-optic cables. We are given a weighted, undirected graph $G = (V, E)$, where each vertex represents an island, each edge represents a possible cable route between two islands, and the weight of an edge is the cost of installing that route. We need to choose a set of edges that connects every island, possibly through other islands, at the smallest possible total cost.

This is a Minimum Spanning Tree (MST) problem. A spanning tree connects every vertex without forming a cycle and contains exactly $n - 1$ edges. We assume the input graph is connected; otherwise, no solution can connect all islands using the available routes.

For edge weights $w(e)$, the optimization problem is

$$
\min_{T \subseteq E} \sum_{e \in T} w(e)
$$

subject to $T$ being acyclic and connecting all vertices in $V$.

## Baseline Solution

For our baseline we will use brute force to find the cheapest set of cables that connects all islands. We chose brute force as our baseline because it gives us an exact answer on small graphs. We can compare that cost with the results from Prim’s and Kruskal’s to check our implementations. A spanning tree on $n$ islands has exactly $n - 1$ cables, so we check every combination of that size.

We go through the cables one at a time, taking or skipping each, until
$n - 1$ are picked. Then we run depth-first search (DFS) on just those
cables following them from one island as far as they go to see if all
$n$ islands are reachable. If so, we add up the cost and keep the cheapest
tree found; if no combination connects every island, we report that no
spanning tree exists.

For example, with 4 islands and 5 possible cables, we check all
$\binom{5}{3} = 10$ combinations of 3 cables. This guarantees that we find a
minimum spanning tree because we check every possible spanning tree.


```text
Algorithm BruteForceMST(islands, cables):
    n = number of islands
    m = number of cables

    if n <= 1:
        return empty list, 0

    best_cables = NONE
    best_cost = infinity
    chosen = empty list

    procedure Search(i):
        needed = (n - 1) - length(chosen)

        if needed == 0:
            Build an adjacency list using all islands and only the chosen cables
            Run DFS from the first island

            if DFS reaches all n islands:
                cost = sum of the costs of the chosen cables
                if cost < best_cost:
                    best_cost = cost
                    best_cables = a copy of chosen
            return

        if m - i < needed:
            return

        Append cables[i] to chosen
        Search(i + 1)
        Remove the last cable from chosen

        Search(i + 1)

    Search(0)

    if best_cables is NONE:
        return "No spanning tree exists"

    return best_cables, best_cost
```

## Algorithmic Strategies

---

### Prim’s algorithm

We will be using Prim's Algorithm as one of our two algorithmic strategy to compare with the baseline brute force approach. Prim’s starts at any island and grows one connected tree. In each round, we scan all cable routes and pick the cheapest one with exactly one endpoint already in the tree. We add that cable and its other endpoint. If no cable can reach a new island, the graph is disconnected.

We chose this implementation because it follows Prim’s rule directly and lets us compare a greedy choice with brute force. Each cable adds a new island, so it cannot create a cycle. The MST cut property tells us that the cheapest cable between the islands in the tree and the remaining islands is safe to add.

```text
Algorithm underwaterCablesPrim(islands, cables):
    selected = empty list
    total_cost = 0

    if islands is empty:
        return selected, total_cost

    reached = set containing the first island

    while size(reached) < size(islands):
        cheapest = NONE

        for each cable (u, v, cost) in cables:
            if exactly one of u and v is in reached:
                if cheapest is NONE or cost < cost of cheapest:
                    cheapest = (u, v, cost)

        if cheapest is NONE:
            return "No spanning tree exists"

        (u, v, cost) = cheapest
        Add cheapest to selected
        total_cost = total_cost + cost

        if u is in reached:
            Add v to reached
        else:
            Add u to reached

    return selected, total_cost
```

For example, suppose we have four islands with these possible cable routes:

| Cable Route | Installation Cost |
| ----------- | ----------------: |
| A–B         |                 2 |
| A–C         |                 5 |
| B–C         |                 1 |
| B–D         |                 4 |
| C–D         |                 3 |

Starting at island A, Prim’s selects A–B for 2. With A and B connected, it
selects B–C for 1. Finally, it selects C–D for 3 to reach D. These three
cables connect all four islands at a minimum total cost of **6**.

This version of Prim’s scans every route each round, so it does more work
as the number of islands and possible cable routes grows.

---

### Kruskal's Algorithm

To efficiently find the smallest possible total cost of connecting all islands, we will use a different greedy approach based on **Kruskal’s algorithm**. The algorithm sorts all available cable routes by increasing installation cost and repeatedly chooses the cheapest edge that does not create a cycle. A cycle would add an unnecessary cable because its endpoints already have a path connecting them.

For the algorithm to work efficiently, we use a **Disjoint Set Union (DSU)** data structure. DSU initially places each island in its own component. The `find` operation identifies the component an island belongs to, while `union` merges two components after we select a cable connecting them. If two islands already belong to the same component, adding a cable between them would create a cycle.

Our DSU uses path compression in `find` and union by rank in `union` to keep these operations efficient. The class includes:

```text
class DSU:
    initialize(vertices):
        parent = empty map
        rank = empty map

        for each vertex v in vertices:
            parent[v] = v
            rank[v] = 0

    find(x):
        if parent[x] != x:
            parent[x] = find(parent[x])
        return parent[x]

    union(x, y):
        found_x = find(x)
        found_y = find(y)

        if found_x == found_y:
            return

        if rank[found_x] < rank[found_y]:
            parent[found_x] = found_y
        else if rank[found_x] > rank[found_y]:
            parent[found_y] = found_x
        else:
            parent[found_y] = found_x
            rank[found_x] = rank[found_x] + 1
```

To find the MST, the algorithm starts with an empty set of selected edges and initializes DSU so that each island belongs to its own component. It then sorts all edges in ascending order of cost. For each edge, it checks whether the endpoints belong to different components. If they do, the algorithm adds the edge to the MST, updates the total cost, and merges the components. Otherwise, it skips the edge. The algorithm stops after selecting exactly $|V| - 1$ edges. If all edges have been considered without reaching this count, no spanning tree exists.

This greedy choice is justified by the **MST cut property**. Each selected edge is a cheapest edge leaving one of the current components, so it can safely be added while preserving the possibility of completing a minimum spanning tree. Repeating these safe choices connects all islands at the minimum total installation cost.

```text
Algorithm underwaterCablesGreedy(G):
    input: Weighted, undirected graph G = (V, E)
    output: MST and its total cost, or failure if disconnected

    MST = empty set
    total_cost = 0

    if size(V) <= 1:
        return MST, total_cost

    dsu = DSU(V)
    sorted_edges = sort E by increasing cost

    for each edge (u, v, cost) in sorted_edges:
        if dsu.find(u) != dsu.find(v):
            Add (u, v, cost) to MST
            total_cost = total_cost + cost
            dsu.union(u, v)

            if size(MST) == size(V) - 1:
                return MST, total_cost

    return "No spanning tree exists"
```

## Complexity Analysis
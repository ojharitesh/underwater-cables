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

This implementation of **Kruskal's Algorithm** uses a depth-first search function to determine whether adding an edge would create a cycle in the mst graph. The goal of Kruskal's Algorithm is to take a graph with edges connecting the vertices, go through all the edges from ascending price order, and create a minimum spanning tree graph that costs the least amount in edge cost. 

To start, we implement a DFS function that will use the depth-first search to check whether putting the edge in the mst would create a cycle. It does this by taking the two vertices with the first one being the starting vertex in the function, the second being the target vertex, and then the current mst graph being created. A stack is used to check the most recently added vertices until the entire mst is checked for potential cycles. The while loop will run everytime a new vertex is added to stack. This loop will take the vertex in the stack, remove it, and check whether this vertex is the target. If it is, the edge would create a cycle so the function returns true so the edge won't be made. If not, the current vertex is added to a visted list that will make sure the vertex hasn't been visited before. Then the function checks through all the edges in the mst graph to check which vertex to check next and put that in the stack. In the end, the function will return true if the edge would create a cycle, or false if the edge would be fine to create. 

**Kruskals Algorithm** can now be implemented using this DFS function. The algorithm takes an input of n amount of vertices in the used graph and a list of edges that connect the vertices together currently. The algorithm sorts the edges from ascending order of cost. Then for every edge in the graph until the mst contains $n - 1$ amounts of edges, the algorithm calls the DFS function on the edge to determine whether to put it in the mst. If DFS allows the edge, the edge is added to the mst and the cost is added to the total cost. The algorithm ends when the mst contains $n - 1$ amount of edges. If the mst does not contain $n - 1$ amount of edges at the end of checking all the edges, then the algorithm cannot create an mst and None is returned. 

```
def DFS(start, target, graph): # Depth-First Search Function
    input: start vertex, target vertex, current mst graph
    output: boolean showing whether the two vertices would create a cycle if an edge is made

    stack = list with starting vertex
    visted_list = empty list

    while stack: # While there are vertices to explore, continue
        current vertex = stack.pop() # Explores the most recently added vertex first
        if current vertex is equal to the target vertex : # If the stack contains the target then a cycle would be made if the edge is implemented
            return True
        if current not in visted_list: # Check if the vertex has been visited before or not
            visted_list.append(current) # Add the newly visted vertex to the list so the function does not have to check again 
            for each edge in the current mst graph: # Checks every edge in the MST and checks which direction the edge is going
                if x == current and y not in visted_list: # Check if its the first vertex
                    stack.append(y) # Start at y now
                elif y == current and x not in visted_list: # Check if its the other vertex
                    stack.append(x) # Start at x now
    return False

def kruskals_DFS(n, edges):
    # input: n = number of vertices
    # edges = list that contains the two vertices connected by an edge
    # [vertex1, vertex2, cost]
    mst = empty list # The MST graph
    total_cost = 0

    sorted_edges = Sorts edges in ascending order of cost/weight
    
    for cost and the two vertices being checked in sorted_edges:

        # Check if adding the edge creates a cycle using Depth-First Search
        if not DFS(x, y, mst):

            mst.append((x, y, cost))
            total_cost += cost

        if len(mst) == n - 1: # a MST contains the number of (vertices - 1) edges. So if this is reached, end algorithm
            break

    if len(mst) != n - 1: # If a MST cannot be created return nothing
        return None, None

    return mst, total_cost
```
## Correctness Analysis
**Brute Force**: The brute-force algorithm has to be correct since it examines every single possible combination of $n - 1$ cables. The MST connecting the islands must contain $n - 1$ edges. Checking every single combination of this guarantees that every possible spanning tree is considered. For every combination of spanning tree, the algorithm uses Depth-First search to determine whether every island is reachable from a starting island. If this is true, the selected edges form a connected graph of $n - 1$ edges. This results in a MST, and the algorithm checks for the cheapest one. Therefore, finding the MST every time if one exists. 

**Prim's Algorithm**: Prim's begins with one island and chooses the cheapest cable avaiable from that island with one end (so it does not form a cycle). Due to the cut property being applied at every step, each minimum cost edge crossing a cut is safe to be included in a MST. Additionally, because every edge added must connect to a new island it cannot create a cycle. Once $n - 1$ cables are created, the algorithm will be completed. This results in a correct MST from the algorithm. 

**Kruskal's Algorithm (DFS)**: Kruskal's Algorithm sorts the cables in ascending order of cost. The algorithm starts with the cheapest and checks whether the two islands are already connected in the current MST. If a Depth-First search check can reach the second island from the first, the algorithm will skip it. Otherwise, the cable/edge will be added to the MST. This also follows the cut property and results in Kruskal's being able to safely select the cheapest edge connecting two seperate islands. Since the algorithm starts with the cheapest first, the accepted cables will create a correct MST after $n - 1$ cables are added. 


## Complexity Analysis

Let $n$ be the number of islands and $m$ be the number of possible cable routes.

Our brute-force baseline tries all $\binom{m}{n-1}$ ways to choose $n-1$ cables. For each choice, we use DFS to check whether it connects all the islands, then add up the cable costs if it does. Checking one choice takes $O(n)$ time because it contains only $n-1$ cables. The overall running time is $O\!\left(n\binom{m}{n-1}\right)$. As more routes become available, the number of combinations can grow quickly. That’s why we use brute force to verify the minimum cost on small graphs.

Prim’s starts with one island and adds one more in each of its $n-1$ rounds on a connected graph. It scans all $m$ routes each round to find the cheapest cable that reaches a new island. We store the reached islands in a set, so checking whether an island has been reached takes $O(1)$ time on average. This gives our Prim’s implementation an expected running time of $O(nm)$.

The DFS-based implementation is slower asymptotically than the usual DSU-based Kruskal algorithm. Sorting the $m$ edges costs $O(m\log m)$. For each candidate edge, DFS can visit up to  $n$  vertices, and the implementation scans the current MST edge list (at most $n-1$ edges) for each visited vertex. A cycle check therefore takes up to $O(n^2)$ time, giving a conservative total bound of $O(mn^2 + m\log m)$.

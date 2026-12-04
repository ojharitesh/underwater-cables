# Underwater Cables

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
    # input: n = number of vertices. edges = list that contains the two vertices connected by an edge and then the cost [vertex1, vertex2, cost]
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

Let $n$ be the number of islands and $m$ the number of possible cable routes.

- **Brute-force baseline:** It examines every subset of $n-1$ routes, of which
  there are $\binom{m}{n-1}$. Each candidate takes $O(n)$ time to check
  connectivity and calculate its cost, giving
  $O\!\left(n\binom{m}{n-1}\right)$ time.
- **Prim:** It scans all $m$ routes in each of up to $n-1$ rounds. Reached-set
  membership checks are $O(1)$ on average, giving expected time $O(nm)$.
- **Kruskal (DFS):** Sorting takes $O(m\log m)$. A cycle check can visit up to
  $n$ vertices and scan up to $n-1$ current-tree edges for each, for
  $O(n^2)$ per candidate edge. A conservative total bound is
  $O(mn^2 + m\log m)$. This is the project's DFS-based implementation, not a
  disjoint-set implementation of Kruskal.

## Empirical Evaluation

The benchmark generated connected graphs with integer route costs from 1 to
1,000. For each size, all algorithms received the same graph using seed
`202`. Each reported timing is the mean of five trials following one untimed
warm-up. Result validation is included in the timed interval.

- **Sparse graphs:** 10, 20, 50, 100, and 200 islands, with two extra routes
  beyond the generated spanning tree ($m=n+1$).
- **Dense graphs:** Complete graphs of 4, 5, 6, and 7 islands.

The measurements were collected with Python 3.12.14 on Windows 11 on an
Intel 64-bit system. The unit test suite checks all three algorithms against
brute force on 40 random small graphs and compares Prim with Kruskal on
larger graphs. Run it from the repository root with:

```text
python -m unittest discover -s src -p tests.py
```

To reproduce the benchmarks and charts:

```text
python src/benchmark.py --algorithm all --sizes 10 20 50 100 200 --extra-edges 2 --trials 5 --warmups 1 --output assets/empirical_results.csv --chart assets/benchmark_chart.png --log-chart assets/benchmark_runtime_log.png
python src/benchmark.py --algorithm all --sizes 4 5 6 7 --extra-edges 1000000 --trials 5 --warmups 1 --output assets/empirical_results_dense.csv --chart assets/benchmark_chart_dense.png
```

## Results

All three algorithms returned the same MST cost on every benchmark graph.
The sparse-graph measurements were:

| Islands | Routes | Density | MST cost | Baseline (ms) | Prim (ms) | Kruskal (DFS) (ms) |
|---:|---:|---:|---:|---:|---:|---:|
| 10 | 11 | 24.44% | 3,643 | 1.130880 | 0.026800 | 0.048680 |
| 20 | 21 | 11.05% | 9,837 | 8.852160 | 0.079060 | 0.148880 |
| 50 | 51 | 4.16% | 25,938 | 101.534260 | 0.443480 | 0.510720 |
| 100 | 101 | 2.04% | 52,517 | 838.435260 | 1.432560 | 3.336160 |
| 200 | 201 | 1.01% | 100,790 | 6,597.339080 | 6.229480 | 10.892460 |

![Sparse-graph benchmark](../assets/benchmark_chart.png)

The separate log-scale chart compares Prim and Kruskal without the much
slower baseline obscuring their difference:

![Prim versus Kruskal runtime on a log scale](../assets/benchmark_runtime_log.png)

The complete-graph measurements were:

| Islands | Routes | Density | MST cost | Baseline (ms) | Prim (ms) | Kruskal (DFS) (ms) |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 6 | 100.00% | 865 | 0.157840 | 0.010980 | 0.011900 |
| 5 | 10 | 100.00% | 546 | 2.028440 | 0.015120 | 0.015520 |
| 6 | 15 | 100.00% | 2,094 | 28.571180 | 0.023440 | 0.017680 |
| 7 | 21 | 100.00% | 1,550 | 586.306080 | 0.035520 | 0.039580 |

For these complete graphs, the chart omits its two lower panels (MST cost and
edge density) because they do not add a useful comparison:

![Dense-graph benchmark](../assets/benchmark_chart_dense.png)

At 200 islands in the sparse benchmark, the baseline took about **1,060
times** as long as Prim and **606 times** as long as DFS Kruskal. Prim was
faster than DFS Kruskal in the measured sparse cases. At seven islands in
the dense benchmark, the baseline took about **586 ms**, while Prim and
Kruskal took about **0.036 ms** and **0.040 ms**, respectively. The dense
benchmark is intentionally small because exhaustive enumeration becomes
impractical as the number of routes grows. These measurements are specific
to the machine, Python runtime, and generated inputs; very short timings can
vary with timer overhead and system load.

### Prim's Algorithm Evaluation

Prim's implementation returned the same MST cost as the baseline and
Kruskal's algorithm on every benchmark graph. The test suite also compares
Prim against brute force on random small graphs, supporting the correctness
of its selected edges and total cost.

The implementation scans all routes on each step, so its running time is
$O(nm)$. This was effective on the sparse benchmark graphs: at 200 islands
and 201 routes, Prim took **6.229 ms**, compared with **10.892 ms** for the
DFS-based Kruskal implementation. Prim's measured time increased from
**0.027 ms** at 10 islands to **6.229 ms** at 200 islands. On complete graphs,
the measured times ranged from **0.011 ms** at 4 islands to **0.036 ms** at
7 islands, but these small inputs are not enough to assess large dense graphs.
Since a complete graph has $m=\Theta(n^2)$ routes, this scan-based
implementation has $O(n^3)$ time on dense inputs. The measured timings are
machine- and workload-specific, especially at these very short durations.

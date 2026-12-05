# Underwater Cables

This findings document explains how we find the least expensive way to connect a group
of islands with underwater cables. We compare a brute-force baseline, Prim's
algorithm, and Kruskal's algorithm with depth-first search (DFS). We explain
how each approach works and compare their running times on sparse and complete
graphs.

## Problem Formulation

We are given $n$ islands and $m$ possible cable routes. We represent each island
as a vertex and each route as an undirected edge weighted by its installation
cost. Our goal is to select the lowest-cost set of routes that allows every
island to reach every other island, either directly or through other islands.

If the graph is connected, the solution is a **minimum spanning tree (MST)**.
It connects all $n$ islands using exactly $n-1$ cables with no cycles. The
algorithm returns the selected cables and their total cost. If the available
routes cannot connect all the islands, no spanning tree exists.

## Baseline Solution
To establish a baseline, we use brute force to check every possible selection of \(n-1\) cables from the \(m\) available routes. We generate these selections by deciding whether to include or skip each route. For each selection, we use depth-first search (DFS) to see whether we can reach every island using only the selected cables. If all islands are reachable, we add up the cable costs and keep the cheapest spanning tree found. If no selection connects every island, we report that no spanning tree exists. This approach gives us an exact minimum cost on small graphs that we can use to check our Prim’s and Kruskal’s implementations.

```text
Algorithm BruteForceMST(islands, cables):
    input: n islands and m possible cable routes with costs
    output: Minimum spanning tree and its total cost, or failure

    if n <= 1:
        return empty list, 0

    best_cables = NONE
    best_cost = infinity
    chosen = empty list

    procedure Search(i):
        needed = n - 1 - length(chosen)

        if needed == 0:
            Run DFS from the first island using only the chosen cables
            if DFS reaches every island:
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

## Proposed Algorithmic Strategy

### Prim’s Algorithm
To find a minimum-cost cable network without checking every combination of routes, we use Prim’s algorithm as one of our two greedy strategies. Prim’s starts at any island and grows a single tree. In each round, our implementation scans all available routes and picks the cheapest one that connects an island already in the tree to an island outside it.

We add the chosen cable and mark the new island as reached. Since each cable connects to a new island, it cannot create a cycle. We repeat this process until all islands are reached. If there is no route from a reached island to an unreached one, we report that no spanning tree exists.

```text
Algorithm underwaterCablesPrim(islands, cables):
    input: n islands and m possible cable routes with costs
    output: Minimum spanning tree and its total cost, or failure

    selected = empty list
    total_cost = 0

    if islands is empty:
        return selected, total_cost

    reached = set containing the first island

    while size(reached) < n:
        cheapest = NONE

        for each cable (u, v, cost) in cables:
            if exactly one of u and v is in reached:
                if cheapest is NONE or cost < cost of cheapest:
                    cheapest = (u, v, cost)

        if cheapest is NONE:
            return "No spanning tree exists"

        Add cheapest to selected
        Add the cost of cheapest to total_cost
        Add the unreached endpoint of cheapest to reached

    return selected, total_cost
```

### Step-by-Step Walkthrough

Suppose we have four islands, A, B, C, and D, with five possible cable routes.

| Cable route | Installation cost |
| --- | ---: |
| A–B | 2 |
| A–C | 5 |
| B–C | 1 |
| B–D | 4 |
| C–D | 3 |

**Initialization.** We start at island A. The reached set is `{A}`, no cables have been selected, and the total cost is `0`. In each round, we scan all five routes and consider only those that connect a reached island to an unreached island.

1. **Reach B from A.** We can choose A–B (2) or A–C (5). B–C costs only 1, but neither B nor C has been reached yet, so that route cannot extend the tree. We choose **A–B** for `2`. The reached set becomes `{A, B}`, and the total cost is `2`.

2. **Reach C from B.** We can now choose A–C (5), B–C (1), or B–D (4). Since B is now in the tree, B–C can bring in a new island. We choose **B–C** for `1`. The reached set becomes `{A, B, C}`, and the total cost is `3`.

3. **Reach D from C.** We can choose B–D (4) or C–D (3). We skip A–C because A and C are already connected through B, so adding it would create a cycle. We choose **C–D** for `3`. The reached set becomes `{A, B, C, D}`, and the total cost is `6`.

All four islands are now reached, so Prim’s algorithm stops. The selected routes are **A–B, B–C, and C–D**. They connect every island with three cables and no cycles, forming a minimum spanning tree with a total cost of **6**.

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

### Step-by-Step Walkthrough

We use the same four islands and five cable routes from the Prim’s example. Kruskal’s starts with no cables selected and sorts all available routes by cost.

| Route | Installation cost |
| --- | ---: |
| B–C | 1 |
| A–B | 2 |
| C–D | 3 |
| B–D | 4 |
| A–C | 5 |

Before adding a route, we use depth-first search (DFS) to check whether its endpoints are already connected through the selected cables. If DFS finds a path, adding the route would create a cycle, so we skip it.

1. **Check B–C (1).** We start DFS at B. With no cables selected, DFS cannot reach C. We add **B–C**. The total cost is `1`.
2. **Check A–B (2).** We start DFS at A. The only selected cable is B–C, so there is no path from A to B. We add **A–B**, connecting A to the group that already contains B and C. The total cost is `3`.
3. **Check C–D (3).** We start DFS at C. It can reach B and A through the selected cables, but it cannot reach D. We add **C–D**. The total cost is `6`.

With four islands, we need exactly three cables. We have selected **B–C, A–B, and C–D**, so Kruskal’s stops before checking B–D or A–C. The minimum spanning tree has a total cost of **6**, the same as in the Prim’s example.

If we continued to check B–D, DFS could already reach D from B by following B–C and C–D. Adding B–D would close that path into a cycle, so Kruskal’s would skip it.

## Correctness Analysis
**Brute Force**: The brute-force algorithm has to be correct since it examines every single possible combination of $n - 1$ cables. The MST connecting the islands must contain $n - 1$ edges. Checking every single combination of this guarantees that every possible spanning tree is considered. For every combination of spanning tree, the algorithm uses Depth-First search to determine whether every island is reachable from a starting island. If this is true, the selected edges form a connected graph of $n - 1$ edge, which is a spanning tree. The algorithm keeps the spanning tree with the lowest total cost, so it returns a minimum spanning tree whenever one exists.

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

When we doubled the sparse graph from 100 to 200 islands, the brute-force runtime increased from about 0.84 seconds to 6.60 seconds, nearly eight times as long. Each graph had two more routes than a spanning tree needs, so choosing a set of cables was equivalent to choosing which two routes to leave out. The number of combinations rose from 5,050 to 20,100, roughly four times as many. Each combination also had about twice as many islands and cables to check. Together, that gives about eight times as much work, which is consistent with what we measured.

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

## Reflection

We initially implemented Kruskal’s algorithm with Disjoint Set Union (DSU) because while breaking down the problem we thought that it was an efficient way to check whether adding a cable would create a cycle. At the time, we focused on finding the fastest approach we could also any problem involving MST's included DSU which we thought was appropriate approach to tackle MST related problems. Our professor’s feedback helped us see why the first report was hard to follow. We used concepts such as path compression and union by rank without explaining how they worked, where we learned about them, or why they were appropriate for our project. We also compared an optimized version of Kruskal’s with a version of Prim’s that scanned every route each round, which made it unclear how much of the difference came from our implementation choices.

Based on that feedback, we made brute force our baseline, kept Prim’s as one of our greedy strategies, and rewrote Kruskal’s to use depth-first search (DFS). Brute force gave us a way to verify the minimum cost on small graphs. With DFS, we could explain Kruskal’s cycle check directly in terms of the cable network. If the selected cables already provide a path between two islands, adding another cable between them creates a cycle. In our benchmarks, all three implementations returned the same minimum cost, while Prim’s and Kruskal’s took much less time than brute force on the larger sparse graphs we tested.

The project helped us understand what a minimum spanning tree gives us in this setting. It connects all `n` islands using exactly `n - 1` cables, and its total installation cost is the lowest among all spanning trees. Prim’s reaches that goal by growing one tree from a starting island. Kruskal’s considers routes in order of cost and joins groups of islands until they form one tree. Going forward, when we use a technique we learned outside class, we will cite the source, explain the idea in our own words, and show how it affects the implementation and the results we report.

## Conclusion

Overall, our findings support the theoretical advantage of using greedy algorithms for the Underwater Cables problem. Brute force, Prim’s, and Kruskal’s with DFS all returned the same minimum cable cost on every benchmark graph. On the sparse graph with 200 islands, brute force took about 6.6 seconds, while both greedy implementations finished in under 11 milliseconds. We tested complete graphs with only four to seven islands because the number of cable combinations grows quickly. Those measurements illustrate how quickly brute force slows down and leave its performance on larger complete graphs unmeasured.

**The Real-World Impact.** When planning an underwater cable network, engineers may need to compare many possible routes. A minimum spanning tree identifies the lowest-cost set of cables that connects every island using the available routes and their estimated installation costs. Prim’s and Kruskal’s can find that minimum without checking every possible cable network, making it easier to evaluate larger plans or rerun the analysis when route costs change.

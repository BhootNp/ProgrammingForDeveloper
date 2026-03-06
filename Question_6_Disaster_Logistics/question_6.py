"""
Question 6: Disaster Logistics (Emergency Supply Logistics)

Problem:
1. Safest Path Analysis: Find the path with the maximum product of safety probabilities
   from KTM to other centers. 
   Adapt Dijkstra's by using negative logarithms of probabilities as edge weights.
2. Maximum Throughput Analysis: Find the maximum number of trucks that can travel 
   from KTM to Bhaktapur Shelter (BS) simultaneously using the Edmonds-Karp algorithm.

Logic:
- Safest Path: product(p_i) -> maximize. 
  log(product(p_i)) = sum(log(p_i)). 
  Since p_i <= 1, log(p_i) <= 0. 
  Maximize sum(log(p_i)) is equivalent to minimizing sum(-log(p_i)).
- Max Flow: Use BFS to find augmenting paths (Edmonds-Karp).
"""

import math
import heapq
from collections import deque, defaultdict

class DisasterLogistics:
    def __init__(self):
        # Safety Probabilities (Source, Destination, Probability)
        self.safety_edges = [
            ("KTM", "JA", 0.90), ("KTM", "JB", 0.80),
            ("JA", "KTM", 0.90), ("JA", "PH", 0.95), ("JA", "BS", 0.70),
            ("JB", "KTM", 0.80), ("JB", "JA", 0.60), ("JB", "BS", 0.90),
            ("PH", "JA", 0.95), ("PH", "BS", 0.85),
            ("BS", "JA", 0.70), ("BS", "JB", 0.90), ("BS", "PH", 0.85)
        ]
        
        # Capacities (Source, Destination, Capacity)
        self.capacity_edges = [
            ("KTM", "JA", 10), ("KTM", "JB", 15),
            ("JA", "KTM", 10), ("JA", "PH", 8), ("JA", "BS", 5),
            ("JB", "KTM", 15), ("JB", "JA", 4), ("JB", "BS", 12),
            ("PH", "JA", 8), ("PH", "BS", 6),
            ("BS", "JA", 5), ("BS", "JB", 12), ("BS", "PH", 6)
        ]

    def find_safest_path(self, start_node):
        """
        Uses Dijkstra's algorithm with negative logs to find the safest path.
        """
        # Build adjacency list with -log(p) as weight
        graph = defaultdict(list)
        for u, v, p in self.safety_edges:
            weight = -math.log(p)
            graph[u].append((v, weight, p))

        # Dijkstra
        pq = [(0, start_node, 1.0)] # (cumulative_neg_log, node, actual_prob)
        best_probs = {start_node: 1.0}
        paths = {start_node: [start_node]}

        while pq:
            curr_neg_log, u, curr_p = heapq.heappop(pq)

            if curr_p < best_probs.get(u, 0):
                continue

            for v, weight, p in graph[u]:
                new_p = curr_p * p
                if new_p > best_probs.get(v, 0):
                    best_probs[v] = new_p
                    paths[v] = paths[u] + [v]
                    heapq.heappush(pq, (curr_neg_log + weight, v, new_p))

        return best_probs, paths

    def find_max_flow(self, source, sink):
        """
        Implements Edmonds-Karp algorithm for maximum flow.
        """
        # Create capacity graph
        graph = defaultdict(lambda: defaultdict(int))
        for u, v, c in self.capacity_edges:
            graph[u][v] = c

        max_flow = 0
        parent = {}

        def bfs():
            visited = {source}
            queue = deque([source])
            while queue:
                u = queue.popleft()
                if u == sink:
                    return True
                for v, cap in graph[u].items():
                    if v not in visited and cap > 0:
                        parent[v] = u
                        visited.add(v)
                        queue.append(v)
            return False

        while bfs():
            path_flow = float('inf')
            s = sink
            while s != source:
                path_flow = min(path_flow, graph[parent[s]][s])
                s = parent[s]

            max_flow += path_flow
            v = sink
            while v != source:
                u = parent[v]
                graph[u][v] -= path_flow
                graph[v][u] += path_flow
                v = parent[v]
            parent = {}

        return max_flow

def main():
    print("--- Question 6: Disaster Logistics Analysis ---")
    logistics = DisasterLogistics()

    # 1. Safest Path
    probs, paths = logistics.find_safest_path("KTM")
    print("\n[Safest Paths from KTM]")
    for node in ["PH", "BS"]:
        print(f"To {node}: Probability = {probs[node]:.4f}, Path = {' -> '.join(paths[node])}")

    # 2. Max Flow
    max_trucks = logistics.find_max_flow("KTM", "BS")
    print(f"\n[Maximum Throughput]")
    print(f"Max supply trucks from KTM to Bhaktapur (BS): {max_trucks}")

if __name__ == "__main__":
    main()

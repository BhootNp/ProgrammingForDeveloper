"""
Question 6: Disaster Logistics (Emergency Supply Logistics)

This module provides two distinct analyses for disaster logistics:
1. Safest Path Analysis: Uses Dijkstra's algorithm with a negative log-transform 
   of safety probabilities to find the most reliable path.
2. Maximum Throughput Analysis: Uses the Edmonds-Karp algorithm (Max Flow) 
   to determine the maximum truck capacity from KTM to a shelter.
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

    # --- PART 1: Safest Path (Dijkstra Log-Transform) ---
    def find_safest_path(self, start_node):
        """
        Calculates the safest path using Dijkstra's by minimizing the sum of 
        negative logarithms of probabilities.
        """
        # Build adjacency list with Log-Transform: weight = -log(probability)
        graph = defaultdict(list)
        for u, v, p in self.safety_edges:
            log_weight = -math.log(p)
            graph[u].append((v, log_weight, p))

        # Priority Queue for Dijkstra: (cumulative_log_weight, current_node, current_prob)
        pq = [(0, start_node, 1.0)] 
        best_log_weights = {start_node: 0.0}
        paths = {start_node: [start_node]}
        final_probs = {start_node: 1.0}

        while pq:
            curr_log_w, u, curr_p = heapq.heappop(pq)

            if curr_log_w > best_log_weights.get(u, float('inf')):
                continue

            for v, log_weight, p in graph[u]:
                new_log_w = curr_log_w + log_weight
                if new_log_w < best_log_weights.get(v, float('inf')):
                    best_log_weights[v] = new_log_w
                    final_probs[v] = curr_p * p
                    paths[v] = paths[u] + [v]
                    heapq.heappush(pq, (new_log_w, v, final_probs[v]))

        return final_probs, paths

    # --- PART 2: Maximum Flow (Edmonds-Karp) ---
    def find_max_flow(self, source, sink):
        """
        Calculates the maximum flow using the Edmonds-Karp algorithm (BFS-based).
        """
        # Residual graph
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
                if u == sink: return True
                for v, cap in graph[u].items():
                    if v not in visited and cap > 0:
                        parent[v] = u
                        visited.add(v)
                        queue.append(v)
            return False

        while bfs():
            # Find the bottle-neck capacity in the path found by BFS
            path_flow = float('inf')
            s = sink
            while s != source:
                path_flow = min(path_flow, graph[parent[s]][s])
                s = parent[s]

            # Update residual capacities of edges and reverse edges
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

    # Execution 1: Safest Path
    probs, paths = logistics.find_safest_path("KTM")
    print("\n[PART 1: Safest Path (Dijkstra Log-Transform)]")
    for node in ["PH", "BS"]:
        print(f"To {node}: Path Probability = {probs[node]:.4f}")
        print(f"Path taken: {' -> '.join(paths[node])}")

    # Execution 2: Max Flow
    max_trucks = logistics.find_max_flow("KTM", "BS")
    print(f"\n[PART 2: Maximum Flow (Edmonds-Karp)]")
    print(f"Maximum supply trucks from KTM to Bhaktapur (BS): {max_trucks}")

if __name__ == "__main__":
    main()

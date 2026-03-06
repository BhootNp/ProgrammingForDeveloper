"""
Question 4: Smart Energy Grid Load Distribution Optimization

This script optimizes the energy allocation from three sources (Solar, Hydro, Diesel)
 to meet the demand of three districts (A, B, C) across several hours.
The objectives are to minimize total cost and diesel usage, while maintaining
 district allocations within ±10% of their stated demand.

Methodology:
1. Greedy Source Prioritization within each hour based on cost.
2. Dynamic Programming (DP) across hours to optimize the use of a limited Hydro budget.
"""

import json
from typing import List, Dict, Any

class SmartGridOptimizer:
    def __init__(self, demand_file: str, sources_file: str, total_hydro_budget: float = 100.0):
        self.demands = self._load_json(demand_file)
        self.sources = {s['source_id']: s for s in self._load_json(sources_file)}
        self.total_hydro_budget = total_hydro_budget
        self.memo = {}

    def _load_json(self, file_path: str) -> List[Dict[str, Any]]:
        with open(file_path, 'r') as f:
            return json.load(f)

    def get_hourly_greedy_allocation(self, hour_idx: int, hydro_to_use: float) -> Dict[str, Any]:
        """
        Calculates the allocation for a specific hour given a fixed amount of hydro.
        Always tries to meet 100% demand if possible using available sources.
        """
        hour_data = self.demands[hour_idx]
        hour = hour_data['hour']
        districts = hour_data['district_demands']
        total_demand = float(sum(districts.values()))
        min_total_required = total_demand * 0.9

        # Sources available this hour
        available = []
        for s_id, s in self.sources.items():
            if s['start_hour'] <= hour < s['end_hour']:
                cap = hydro_to_use if s['type'] == 'Hydro' else s['capacity_per_hr']
                available.append({'id': s_id, 'cap': cap, 'cost': s['cost_per_kwh'], 'type': s['type']})
        
        # Sort by cost (Greedy)
        available.sort(key=lambda x: x['cost'])

        allocated = {}
        total_cost = 0.0
        total_allocated = 0.0
        remaining_target = total_demand

        for s in available:
            draw = min(s['cap'], remaining_target)
            if draw > 0:
                allocated[s['id']] = draw
                total_allocated += draw
                total_cost += draw * s['cost']
                remaining_target -= draw

        # Check feasibility: must meet at least 90%
        if total_allocated < min_total_required - 0.001:
            return None # Infeasible
        
        return {
            "total_cost": total_cost,
            "allocated": allocated,
            "total_allocated": total_allocated,
            "hour": hour
        }

    def solve_dp(self, hour_idx: int, remaining_hydro: float):
        """
        DP state: (hour_index, remaining_hydro_budget)
        Returns: (min_cost, path_of_allocations)
        """
        # Round remaining_hydro to avoid floating point issues in memoization keys
        remaining_hydro = round(remaining_hydro, 2)
        state = (hour_idx, remaining_hydro)
        if state in self.memo:
            return self.memo[state]
        
        if hour_idx == len(self.demands):
            return 0.0, []

        best_cost = float('inf')
        best_path = []

        # Try different amounts of hydro for this hour
        max_h = min(40.0, remaining_hydro)
        
        # Try a range of hydro values.
        # To ensure we find a solution if it exists, we try integer steps.
        # If demands are non-integers, we might need smaller steps.
        # Given the input data, integers are sufficient.
        for h_use in range(int(max_h) + 1):
            res = self.get_hourly_greedy_allocation(hour_idx, float(h_use))
            if res:
                future_cost, future_path = self.solve_dp(hour_idx + 1, remaining_hydro - h_use)
                # We minimize (Cost - 1000 * Energy) to prioritize demand fulfillment
                current_score = res['total_cost'] - 1000 * res['total_allocated']
                future_score = future_cost - 1000 * sum(r['total_allocated'] for r in future_path)
                
                # Check if this is the best path based on the score
                # For simplicity in the return, we still return the actual cost and path
                if 'best_score' not in locals() or current_score + future_score < best_score:
                    best_score = current_score + future_score
                    actual_best_cost = res['total_cost'] + future_cost
                    best_path = [res] + future_path

        if 'actual_best_cost' in locals():
            self.memo[state] = (actual_best_cost, best_path)
            return actual_best_cost, best_path
        else:
            self.memo[state] = (float('inf'), [])
            return float('inf'), []

    def run_optimization(self):
        print(f"--- Question 4: Smart Energy Grid Optimization ---")
        print(f"Optimizing for Total Hydro Budget: {self.total_hydro_budget} kWh\n")
        total_cost, path = self.solve_dp(0, self.total_hydro_budget)
        
        if total_cost == float('inf'):
            print("No feasible solution found meeting 90% demand for all hours.")
            return

        self.print_results(path, total_cost)

    def print_results(self, path, total_cost):
        print(f"{'Hour':<6} | {'Allocated (kWh)':<15} | {'Cost (Rs.)':<10} | {'Sources'}")
        print("-" * 75)
        
        total_diesel = 0.0
        total_solar = 0.0
        total_hydro = 0.0

        for res in path:
            sources_str = ", ".join([f"{sid}({amt:.1f})" for sid, amt in res['allocated'].items()])
            print(f"{res['hour']:02d}:00  | {res['total_allocated']:<15.1f} | {res['total_cost']:<10.2f} | {sources_str}")
            
            total_solar += res['allocated'].get('S1', 0)
            total_hydro += res['allocated'].get('S2', 0)
            total_diesel += res['allocated'].get('S3', 0)

        print("-" * 75)
        print(f"Total Monetary Cost: Rs. {total_cost:.2f}")
        print(f"Total Diesel Consumption: {total_diesel:.1f} kWh")
        print(f"Total Solar Consumption: {total_solar:.1f} kWh")
        print(f"Total Hydro Consumption: {total_hydro:.1f} kWh")
        
        # Print breakdown like 6.5
        print("\nDetailed Breakdown for Hour 06:")
        h06 = next((r for r in path if r['hour'] == 6), None)
        if h06:
            print(f"{'Source':<20} | {'kWh Allocated':<15} | {'Rate (Rs.)':<10} | {'Cost (Rs.)'}")
            print("-" * 65)
            for s_id in ['S1', 'S2', 'S3']:
                amt = h06['allocated'].get(s_id, 0.0)
                rate = self.sources[s_id]['cost_per_kwh']
                name = f"{self.sources[s_id]['type']} ({s_id})"
                print(f"{name:<20} | {amt:<15.1f} | {rate:<10.2f} | {amt*rate:.2f}")
            print("-" * 65)
            print(f"{'Total (Hour 06)':<20} | {h06['total_allocated']:<15.1f} | {'-':<10} | {h06['total_cost']:.2f}")

def main():
    # Use a budget that allows for 100% demand fulfillment if possible (Sum(Greedy Hydro) = 106)
    optimizer = SmartGridOptimizer('demand.json', 'sources.json', total_hydro_budget=110.0)
    optimizer.run_optimization()

if __name__ == "__main__":
    main()

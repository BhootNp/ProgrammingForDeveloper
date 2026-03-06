"""
Question 4: Smart Energy Grid Load Distribution Optimization

Problem:
Minimize total energy cost and diesel usage for a smart grid in Nepal (Districts A, B, C).
Constraints:
- Each district's demand must be met within ±10% flexibility.
- Energy sources (Solar, Hydro, Diesel) have limited capacity and availability hours.
- Greedy prioritization: Use cheaper sources (Solar/Hydro) first.

Logic:
1. Load data from JSON files (demand and sources).
2. For each hour:
   - Identify available sources for that hour.
   - Sort sources by cost.
   - For each district in the hour:
     - Attempt to fulfill the demand greedily using available source capacity.
     - Allow for ±10% flexibility if the demand cannot be met exactly.
3. Generate a report with total cost and percentage of renewable energy used.
"""

import json
from typing import List, Dict, Any

class SmartGridOptimizer:
    """
    Class to manage and optimize energy distribution for a smart grid.
    """
    def __init__(self, demand_file: str, sources_file: str):
        self.demands = self._load_json(demand_file)
        self.sources = self._load_json(sources_file)
        self.results = []
        self.total_cost = 0.0
        self.total_energy_provided = 0.0
        self.renewable_energy_provided = 0.0

    def _load_json(self, file_path: str) -> List[Dict[str, Any]]:
        """Loads data from a JSON file."""
        with open(file_path, 'r') as f:
            return json.load(f)

    def optimize_allocation(self):
        """
        Allocates energy sources to meet district demands for each hour.
        """
        # Sort sources by cost (Greedy: cheaper first)
        sorted_sources = sorted(self.sources, key=lambda x: x['cost_per_kwh'])

        for hourly_data in self.demands:
            hour = hourly_data['hour']
            districts = hourly_data['district_demands']

            # Track available capacity for each source for this specific hour
            available_capacity = {}
            for source in sorted_sources:
                if source['start_hour'] <= hour < source['end_hour']:
                    available_capacity[source['source_id']] = source['capacity_per_hr']
                else:
                    available_capacity[source['source_id']] = 0

            for district_name, demand in districts.items():
                allocated_for_district = {}
                remaining_demand = float(demand)
                
                # Minimum demand we MUST meet (90%)
                min_required = demand * 0.9
                # Maximum demand we CAN meet (110%)
                max_allowed = demand * 1.1

                for source in sorted_sources:
                    s_id = source['source_id']
                    if available_capacity[s_id] > 0 and remaining_demand > 0:
                        # Draw as much as possible to meet remaining demand
                        draw = min(available_capacity[s_id], remaining_demand)
                        
                        allocated_for_district[s_id] = draw
                        available_capacity[s_id] -= draw
                        remaining_demand -= draw
                        
                        cost = draw * source['cost_per_kwh']
                        self.total_cost += cost
                        self.total_energy_provided += draw
                        if source['type'] in ['Solar', 'Hydro']:
                            self.renewable_energy_provided += draw

                # Check if we met at least 90% of the demand (±10% flexibility)
                met_amount = demand - remaining_demand
                met_percent = (met_amount / demand) * 100

                self.results.append({
                    "hour": hour,
                    "district": district_name,
                    "demand": demand,
                    "met_amount": met_amount,
                    "met_percent": met_percent,
                    "allocations": allocated_for_district
                })

    def print_report(self):
        """
        Prints a detailed report of the energy allocation.
        """
        print(f"{'Hour':<6} | {'District':<12} | {'Demand':<8} | {'Met':<8} | {'% Met':<8} | {'Sources Used'}")
        print("-" * 70)
        for res in self.results:
            sources_str = ", ".join([f"{sid}: {amt}kWh" for sid, amt in res['allocations'].items()])
            print(f"{res['hour']:02d}:00  | {res['district']:<12} | {res['demand']:<8.1f} | {res['met_amount']:<8.1f} | {res['met_percent']:<8.1f}% | {sources_str}")

        print("\n--- Summary Report ---")
        print(f"Total Cost of Distribution: Rs. {self.total_cost:,.2f}")
        renewable_pct = (self.renewable_energy_provided / self.total_energy_provided * 100) if self.total_energy_provided > 0 else 0
        print(f"Renewable Energy Percentage: {renewable_pct:.1f}%")
        
        # Breakdown of diesel usage
        diesel_used = 0
        for res in self.results:
            if 'S3' in res['allocations']:
                diesel_used += res['allocations']['S3']
        print(f"Total Diesel Energy Used: {diesel_used:.1f} kWh")

def main():
    """Main entry point."""
    print("--- Question 4: Smart Energy Grid Optimization ---\n")
    # Using local file names assuming the user is running from this directory
    optimizer = SmartGridOptimizer(
        'demand.json',
        'sources.json'
    )
    optimizer.optimize_allocation()
    optimizer.print_report()

if __name__ == "__main__":
    main()

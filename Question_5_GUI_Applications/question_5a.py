"""
Question 5a: Tourist Spot Optimizer (Heuristic-Based Itinerary Planner)

Problem:
Develop a GUI application that helps tourists plan an optimal itinerary based on
their budget, time, and interests. The app must implement a heuristic algorithm
(Greedy) and compare it with a Brute-Force solution on small datasets.

Logic:
1. Load tourist spots from a JSON file.
2. Distance calculation: Haversine formula (Earth's curvature).
3. Heuristic: Nearest Neighbor Greedy approach (starting from a default location or first spot).
4. Brute-Force: Check all possible permutations of spots that fit within constraints.
5. GUI: Tkinter-based interactive input fields, data visualization, and results.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import json
import math
import itertools
import time

# --- Algorithm & Utility Logic ---

def calculate_distance(lat1, lon1, lat2, lon2):
    """Calculates the distance between two coordinates in km using Haversine formula."""
    R = 6371  # Earth radius in km
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    return R * c

class ItineraryOptimizer:
    def __init__(self, spots_file):
        with open(spots_file, 'r') as f:
            self.spots = json.load(f)

    def filter_spots(self, interests):
        if not interests:
            return self.spots
        return [s for s in self.spots if any(tag in interests for tag in s['tags'])]

    def solve_greedy(self, budget, time_limit, interests):
        """Heuristic: Nearest Neighbor Greedy search."""
        available_spots = self.filter_spots(interests)
        if not available_spots:
            return [], 0, 0
            
        current_time = 0
        current_cost = 0
        path = []
        visited = set()
        
        # Start at the first available spot for simplicity
        curr_spot = available_spots[0]
        path.append(curr_spot)
        visited.add(curr_spot['name'])
        current_cost += curr_spot['entry_fee']
        current_time += 1.5  # Assume 1.5 hours per visit

        while len(visited) < len(available_spots):
            best_next = None
            min_dist = float('inf')
            
            for s in available_spots:
                if s['name'] not in visited:
                    dist = calculate_distance(curr_spot['latitude'], curr_spot['longitude'], 
                                              s['latitude'], s['longitude'])
                    if dist < min_dist:
                        min_dist = dist
                        best_next = s
            
            if best_next:
                # Travel time: assume average speed 30km/h in city traffic
                travel_time = min_dist / 30 
                if current_cost + best_next['entry_fee'] <= budget and \
                   current_time + travel_time + 1.5 <= time_limit:
                    path.append(best_next)
                    visited.add(best_next['name'])
                    current_cost += best_next['entry_fee']
                    current_time += travel_time + 1.5
                    curr_spot = best_next
                else:
                    break
            else:
                break
                
        return path, current_cost, current_time

    def solve_brute_force(self, budget, time_limit, interests):
        """Brute-Force: Check all permutations (only for small sets)."""
        available_spots = self.filter_spots(interests)
        if not available_spots:
            return [], 0, 0

        best_path = []
        max_spots = 0
        min_cost = float('inf')

        # Limit to 6 spots for safety (permutations of 6 is 720, fast enough)
        spots_to_test = available_spots[:6]

        for r in range(1, len(spots_to_test) + 1):
            for combo in itertools.permutations(spots_to_test, r):
                curr_time = 0
                curr_cost = 0
                valid = True
                
                for i in range(len(combo)):
                    curr_cost += combo[i]['entry_fee']
                    if i > 0:
                        dist = calculate_distance(combo[i-1]['latitude'], combo[i-1]['longitude'],
                                                  combo[i]['latitude'], combo[i]['longitude'])
                        curr_time += (dist / 30) # Travel
                    curr_time += 1.5 # Visit time
                    
                    if curr_cost > budget or curr_time > time_limit:
                        valid = False
                        break
                
                if valid:
                    if len(combo) > max_spots:
                        max_spots = len(combo)
                        best_path = combo
                        min_cost = curr_cost
                    elif len(combo) == max_spots and curr_cost < min_cost:
                        best_path = combo
                        min_cost = curr_cost
                        
        return list(best_path), min_cost, 0 # Time calc omitted for simplicity in return

# --- GUI Logic ---

class TouristApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Nepal Tourist Spot Optimizer")
        self.root.geometry("1000x700")
        # Using local file name assuming the user is running from this directory
        self.optimizer = ItineraryOptimizer('sample_tourist_spots.json')
        
        self.setup_ui()

    def setup_ui(self):
        # Input Panel
        input_frame = ttk.LabelFrame(self.root, text="Plan Your Trip", padding=10)
        input_frame.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)

        ttk.Label(input_frame, text="Max Budget (Rs):").pack(pady=5)
        self.budget_entry = ttk.Entry(input_frame)
        self.budget_entry.pack(fill=tk.X)
        self.budget_entry.insert(0, "2000")

        ttk.Label(input_frame, text="Time Available (Hours):").pack(pady=5)
        self.time_entry = ttk.Entry(input_frame)
        self.time_entry.pack(fill=tk.X)
        self.time_entry.insert(0, "8")

        ttk.Label(input_frame, text="Interests (comma separated):").pack(pady=5)
        self.interest_entry = ttk.Entry(input_frame)
        self.interest_entry.pack(fill=tk.X)
        self.interest_entry.insert(0, "culture, nature")

        self.btn_optimize = ttk.Button(input_frame, text="Optimize Itinerary", command=self.handle_optimize)
        self.btn_optimize.pack(pady=20)

        # Output / Comparison Panel
        self.output_text = tk.Text(input_frame, width=40, height=20, font=("Helvetica", 10))
        self.output_text.pack(pady=10)

        # Visualization Panel
        self.canvas_frame = ttk.LabelFrame(self.root, text="Itinerary Map", padding=10)
        self.canvas_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.canvas = tk.Canvas(self.canvas_frame, bg="white")
        self.canvas.pack(fill=tk.BOTH, expand=True)

    def validate_inputs(self):
        try:
            budget = float(self.budget_entry.get())
            if budget <= 0: raise ValueError
        except ValueError:
            messagebox.showerror("Invalid Input", "Hey! Please enter a valid positive number for Budget.")
            return None, None, None
            
        try:
            time_avail = float(self.time_entry.get())
            if time_avail <= 0: raise ValueError
        except ValueError:
            messagebox.showerror("Invalid Input", "Oh! Please enter a valid number for Time Available.")
            return None, None, None
            
        interests = [i.strip().lower() for i in self.interest_entry.get().split(',') if i.strip()]
        return budget, time_avail, interests

    def handle_optimize(self):
        budget, time_limit, interests = self.validate_inputs()
        if budget is None: return

        # Measure Performance
        start_h = time.time()
        path_h, cost_h, time_h = self.optimizer.solve_greedy(budget, time_limit, interests)
        end_h = time.time()
        
        start_b = time.time()
        path_b, cost_b, _ = self.optimizer.solve_brute_force(budget, time_limit, interests)
        end_b = time.time()

        self.display_results(path_h, cost_h, time_h, (end_h-start_h), (end_b-start_b), len(path_b))
        self.plot_path(path_h)

    def display_results(self, path, cost, total_time, h_perf, b_perf, b_count):
        self.output_text.delete(1.0, tk.END)
        self.output_text.insert(tk.END, "--- Optimal Itinerary (Heuristic) ---\n\n")
        
        if not path:
            self.output_text.insert(tk.END, "No spots found within constraints!")
            return

        for i, spot in enumerate(path):
            self.output_text.insert(tk.END, f"{i+1}. {spot['name']}\n")
            self.output_text.insert(tk.END, f"   Fee: Rs.{spot['entry_fee']}\n")

        self.output_text.insert(tk.END, f"\nTotal Cost: Rs.{cost}\n")
        self.output_text.insert(tk.END, f"Total Time: {total_time:.1f} hours\n")
        self.output_text.insert(tk.END, f"\n--- Algorithm Performance ---\n")
        self.output_text.insert(tk.END, f"Heuristic: {h_perf*1000:.3f}ms\n")
        self.output_text.insert(tk.END, f"Brute Force: {b_perf*1000:.3f}ms\n")
        self.output_text.insert(tk.END, f"Brute Force found: {b_count} spots\n")

    def plot_path(self, path):
        self.canvas.delete("all")
        if not path: return

        # Scale coordinates to canvas
        padding = 50
        w = self.canvas.winfo_width() - 2 * padding
        h = self.canvas.winfo_height() - 2 * padding
        
        lats = [s['latitude'] for s in self.optimizer.spots]
        lons = [s['longitude'] for s in self.optimizer.spots]
        
        min_lat, max_lat = min(lats), max(lats)
        min_lon, max_lon = min(lons), max(lons)
        
        def to_screen(lat, lon):
            x = padding + (lon - min_lon) / (max_lon - min_lon or 1) * w
            y = padding + (1 - (lat - min_lat) / (max_lat - min_lat or 1)) * h
            return x, y

        # Plot all spots
        for spot in self.optimizer.spots:
            sx, sy = to_screen(spot['latitude'], spot['longitude'])
            color = "blue" if spot in path else "#ddd"
            self.canvas.create_oval(sx-5, sy-5, sx+5, sy+5, fill=color, outline="black")
            self.canvas.create_text(sx, sy+15, text=spot['name'][:10], font=("Arial", 8))

        # Plot path
        for i in range(len(path) - 1):
            x1, y1 = to_screen(path[i]['latitude'], path[i]['longitude'])
            x2, y2 = to_screen(path[i+1]['latitude'], path[i+1]['longitude'])
            self.canvas.create_line(x1, y1, x2, y2, fill="red", arrow=tk.LAST, width=2)

if __name__ == "__main__":
    root = tk.Tk()
    app = TouristApp(root)
    root.mainloop()

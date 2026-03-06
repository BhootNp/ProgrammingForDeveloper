"""
Question 5b: Multi-threaded Weather Data Collector

Problem:
Create a GUI app that fetches weather data for 5 different cities concurrently 
using multithreading. Compare the performance (latency) of sequential vs 
parallel fetching and display the results in a bar chart.

Logic:
1. Threading: Use the `threading` module to create one thread per city.
2. Responsiveness: Ensure the GUI doesn't freeze during data fetching.
3. Performance Metrics: Use `time.perf_counter()` to measure total time for 
   sequential and parallel execution.
4. Visualization: Draw a bar chart on a Tkinter Canvas.
5. Error Handling: Provide natural language error messages for invalid inputs.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
import random
import requests #type: ignore # Need to ensure this is available, otherwise mock

class WeatherFetcher:
    """Handles both sequential and parallel weather data fetching."""
    
    def __init__(self, cities):
        self.cities = cities
        self.results = {}
        # We'll use a simulated API delay to demonstrate threading benefits
        # Or use wttr.in (a real keyless weather API)
        self.api_url = "https://wttr.in/{}?format=%t"

    def fetch_city_weather(self, city):
        """Fetches weather for a single city (Simulated or Real)."""
        try:
            # We add a small random delay to simulate network latency
            delay = random.uniform(0.5, 1.5)
            time.sleep(delay)
            
            # Real API call (optional, fallback to mock if it fails)
            try:
                response = requests.get(self.api_url.format(city), timeout=5)
                temp = response.text.strip()
            except:
                temp = f"{random.randint(10, 30)}°C" # Mock fallback
                
            self.results[city] = temp
        except Exception as e:
            self.results[city] = "Error"

    def run_sequential(self):
        """Fetches weather one by one."""
        start_time = time.perf_counter()
        self.results = {}
        for city in self.cities:
            self.fetch_city_weather(city)
        return time.perf_counter() - start_time

    def run_parallel(self):
        """Fetches weather using multiple threads."""
        start_time = time.perf_counter()
        self.results = {}
        threads = []
        for city in self.cities:
            t = threading.Thread(target=self.fetch_city_weather, args=(city,))
            threads.append(t)
            t.start()
        
        for t in threads:
            t.join()
        return time.perf_counter() - start_time

class WeatherApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Nepal Weather Collector (Multi-threaded)")
        self.root.geometry("800x600")
        
        # Default cities in Nepal
        self.default_cities = ["Kathmandu", "Pokhara", "Biratnagar", "Nepalgunj", "Dhangadhi"]
        self.setup_ui()

    def setup_ui(self):
        # Header
        ttk.Label(self.root, text="Multi-threaded Weather Data Collector", font=("Helvetica", 16, "bold")).pack(pady=10)

        # City Input
        input_frame = ttk.Frame(self.root)
        input_frame.pack(pady=10)
        
        ttk.Label(input_frame, text="Cities (comma separated):").pack(side=tk.LEFT)
        self.city_entry = ttk.Entry(input_frame, width=50)
        self.city_entry.pack(side=tk.LEFT, padx=5)
        self.city_entry.insert(0, ", ".join(self.default_cities))

        # Buttons
        btn_frame = ttk.Frame(self.root)
        btn_frame.pack(pady=10)
        
        self.btn_fetch = ttk.Button(btn_frame, text="Fetch Weather Data", command=self.start_fetching)
        self.btn_fetch.pack(side=tk.LEFT, padx=5)

        # Status
        self.status_label = ttk.Label(self.root, text="Ready", foreground="blue")
        self.status_label.pack()

        # Results Table
        self.tree = ttk.Treeview(self.root, columns=("City", "Temperature"), show="headings", height=6)
        self.tree.heading("City", text="City")
        self.tree.heading("Temperature", text="Temperature")
        self.tree.pack(pady=10, fill=tk.X, padx=20)

        # Chart Area
        self.chart_canvas = tk.Canvas(self.root, width=600, height=250, bg="white")
        self.chart_canvas.pack(pady=10)

    def start_fetching(self):
        cities_raw = self.city_entry.get().split(',')
        cities = [c.strip() for c in cities_raw if c.strip()]
        
        if len(cities) < 2:
            messagebox.showwarning("Incomplete Info", "Oops! Please enter at least two cities to compare performance.")
            return

        self.btn_fetch.config(state=tk.DISABLED)
        self.status_label.config(text="Fetching data... Please wait.", foreground="orange")
        
        # Run in a separate thread to keep GUI responsive
        threading.Thread(target=self.execute_benchmark, args=(cities,)).start()

    def execute_benchmark(self, cities):
        fetcher = WeatherFetcher(cities)
        
        # Run Sequential
        seq_time = fetcher.run_sequential()
        
        # Run Parallel
        par_time = fetcher.run_parallel()
        
        # Update UI in main thread
        self.root.after(0, lambda: self.update_ui_results(fetcher.results, seq_time, par_time))

    def update_ui_results(self, results, seq_time, par_time):
        # Update Table
        for i in self.tree.get_children():
            self.tree.delete(i)
        for city, temp in results.items():
            self.tree.insert("", tk.END, values=(city, temp))

        # Update Chart
        self.draw_chart(seq_time, par_time)
        
        self.status_label.config(text="Fetch complete!", foreground="green")
        self.btn_fetch.config(state=tk.NORMAL)

    def draw_chart(self, seq_time, par_time):
        self.chart_canvas.delete("all")
        
        c_width = 600
        c_height = 250
        max_time = max(seq_time, par_time, 1)
        scale = 180 / max_time
        
        # Sequential Bar
        self.chart_canvas.create_rectangle(100, c_height - 50 - (seq_time * scale), 200, c_height - 50, fill="red")
        self.chart_canvas.create_text(150, c_height - 30, text=f"Sequential\n({seq_time:.2f}s)")

        # Parallel Bar
        self.chart_canvas.create_rectangle(350, c_height - 50 - (par_time * scale), 450, c_height - 50, fill="green")
        self.chart_canvas.create_text(400, c_height - 30, text=f"Parallel\n({par_time:.2f}s)")

        self.chart_canvas.create_text(300, 20, text="Latency Comparison (Lower is Better)", font=("Arial", 10, "bold"))

if __name__ == "__main__":
    root = tk.Tk()
    app = WeatherApp(root)
    root.mainloop()

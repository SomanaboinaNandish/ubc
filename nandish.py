import tkinter as tk
from tkinter import ttk, messagebox
import networkx as nx
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import random

class NetworkRoutingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Routing Visualizer Pro")
        self.root.geometry("1100x850")
        self.root.configure(bg="#0f172a")

        # Setup modern dark theme styles
        style = ttk.Style()
        try:
            style.theme_use('clam')
        except tk.TclError:
            pass
            
        # Global widget configuration
        style.configure(".", font=("Inter", 10), background="#0f172a", foreground="#f8fafc")
        
        style.configure("TFrame", background="#0f172a")
        style.configure("Sidebar.TFrame", background="#1e293b")
        style.configure("TLabel", background="#0f172a", foreground="#94a3b8")
        style.configure("Header.TLabel", font=("Inter SemiBold", 12), foreground="#38bdf8", background="#0f172a")
        
        # Notebook & Tab styling
        style.configure("TNotebook", background="#0f172a", borderwidth=0)
        style.configure("TNotebook.Tab", background="#1e293b", foreground="#cbd5e1", padding=[15, 5], font=("Inter Semibold", 10))
        style.map("TNotebook.Tab", background=[("selected", "#38bdf8")], foreground=[("selected", "#0f172a")])
        
        style.configure("TEntry", fieldbackground="#0f172a", foreground="#f8fafc", bordercolor="#334155")
        style.configure("TButton", font=("Inter", 10, "bold"), padding=8)
        
        style.configure("Primary.TButton", background="#38bdf8", foreground="#0f172a")
        style.map("Primary.TButton", background=[("active", "#0ea5e9")])
        
        style.configure("Success.TButton", background="#22c55e", foreground="#ffffff")
        style.map("Success.TButton", background=[("active", "#16a34a")])
        
        style.configure("Danger.TButton", background="#ef4444", foreground="#ffffff")
        style.map("Danger.TButton", background=[("active", "#dc2626")])

        # Combobox styling
        style.configure("TCombobox", fieldbackground="#1e293b", background="#38bdf8", foreground="#f8fafc")

        self.G = nx.Graph()
        self.pos = None
        self.node_count = 1

        self.setup_ui()

    def setup_ui(self):
        # Top Panel for Algorithm Selection
        top_frame = ttk.Frame(self.root, padding="20 20 20 10")
        top_frame.pack(side=tk.TOP, fill=tk.X)
        
        ttk.Label(top_frame, text="Network Protocol:", style="Header.TLabel").pack(side=tk.LEFT, padx=(0, 15))
        self.algo_var = tk.StringVar(value="Dijkstra")
        self.algo_combo = ttk.Combobox(top_frame, textvariable=self.algo_var, values=["Dijkstra", "Bellman-Ford"], state="readonly", width=25)
        self.algo_combo.pack(side=tk.LEFT)
        self.algo_combo.bind("<<ComboboxSelected>>", self.on_algo_change)

        # Content Container
        content_frame = ttk.Frame(self.root, padding="10 0 10 10")
        content_frame.pack(fill=tk.BOTH, expand=True)

        # Left Sidebar with Tabs
        self.sidebar = ttk.Frame(content_frame, width=320, style="Sidebar.TFrame")
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        self.sidebar.pack_propagate(False)

        self.notebook = ttk.Notebook(self.sidebar)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        cf_net = ttk.Frame(self.notebook, padding="15", style="Sidebar.TFrame")
        self.notebook.add(cf_net, text="Network Builder")
        
        cf_route = ttk.Frame(self.notebook, padding="15", style="Sidebar.TFrame")
        self.notebook.add(cf_route, text="Routing Tools")

        # Matplotlib Canvas Frame
        self.canvas_frame = tk.Frame(content_frame, bg="#0f172a", highlightthickness=0)
        self.canvas_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.figure, self.ax = plt.subplots(figsize=(6, 6))
        self.figure.patch.set_facecolor('#0f172a')
        self.canvas = FigureCanvasTkAgg(self.figure, self.canvas_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        self.canvas.get_tk_widget().configure(bg='#0f172a', highlightthickness=0)

        # ======== TAB 1: BUILD NETWORK ========
        ttk.Label(cf_net, text="Topology Generator", font=("Inter Bold", 10), background="#1e293b", foreground="#38bdf8").pack(anchor="w", pady=(5, 10))
        
        ttk.Label(cf_net, text="Number of Nodes:", background="#1e293b", foreground="#cbd5e1").pack(anchor="w")
        self.num_nodes_entry = ttk.Entry(cf_net)
        self.num_nodes_entry.insert(0, "10")
        self.num_nodes_entry.pack(fill=tk.X, pady=(0, 10))
        ttk.Button(cf_net, text="Batch Generate Nodes", command=self.create_nodes, style="Primary.TButton").pack(fill=tk.X)
        
        ttk.Separator(cf_net, orient='horizontal').pack(fill='x', pady=15)

        ttk.Label(cf_net, text="Add Targeted Node", font=("Inter Bold", 10), background="#1e293b", foreground="#cbd5e1").pack(anchor="w", pady=(0, 5))
        ttk.Label(cf_net, text="Attach to Node (e.g. 1)", background="#1e293b", foreground="#cbd5e1").pack(anchor="w")
        self.extra_attach_entry = ttk.Entry(cf_net)
        self.extra_attach_entry.pack(fill=tk.X, pady=(0, 5))
        ttk.Label(cf_net, text="Connection Distance", background="#1e293b", foreground="#cbd5e1").pack(anchor="w")
        self.extra_dist_entry = ttk.Entry(cf_net)
        self.extra_dist_entry.pack(fill=tk.X, pady=(0, 10))
        ttk.Button(cf_net, text="Add Extra Node", command=self.add_extra_node).pack(fill=tk.X)

        ttk.Separator(cf_net, orient='horizontal').pack(fill='x', pady=15)

        ttk.Label(cf_net, text="Manual Connections", font=("Inter Bold", 10), background="#1e293b", foreground="#cbd5e1").pack(anchor="w", pady=(0, 5))
        
        row_adj = ttk.Frame(cf_net, style="Sidebar.TFrame")
        row_adj.pack(fill=tk.X)
        self.src_entry = ttk.Entry(row_adj, width=12)
        self.src_entry.grid(row=0, column=0, sticky="ew", padx=(0, 5), pady=(0, 5))
        self.dest_entry = ttk.Entry(row_adj, width=12)
        self.dest_entry.grid(row=0, column=1, sticky="ew", pady=(0, 5))
        row_adj.columnconfigure(0, weight=1)
        row_adj.columnconfigure(1, weight=1)

        self.weight_entry = ttk.Entry(cf_net)
        self.weight_entry.pack(fill=tk.X, pady=(0, 10))
        ttk.Button(cf_net, text="Update Connection", command=self.add_edge).pack(fill=tk.X, pady=(0, 5))
        ttk.Button(cf_net, text="Delete Connection", command=self.delete_edge, style="Danger.TButton").pack(fill=tk.X)

        ttk.Button(cf_net, text="Reset Graph", command=self.clear_graph, style="Danger.TButton").pack(fill=tk.X, side=tk.BOTTOM, pady=10)

        # ======== TAB 2: ROUTING TOOLS ========
        ttk.Label(cf_route, text="Path Planning", font=("Inter Bold", 10), background="#1e293b", foreground="#22c55e").pack(anchor="w", pady=(5, 10))
        
        ttk.Label(cf_route, text="Source Node:", background="#1e293b", foreground="#cbd5e1").pack(anchor="w")
        self.start_entry = ttk.Entry(cf_route)
        self.start_entry.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(cf_route, text="Destination Node:", background="#1e293b", foreground="#cbd5e1").pack(anchor="w")
        self.end_entry = ttk.Entry(cf_route)
        self.end_entry.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(cf_route, text="Compute Shortest Route", command=self.find_path, style="Success.TButton").pack(fill=tk.X, pady=10)

        self.result_var = tk.StringVar()
        self.result_label = tk.Label(cf_route, textvariable=self.result_var, bg="#0f172a", fg="#38bdf8", wraplength=260, justify="left", font=("Inter", 9), padx=10, pady=10, borderwidth=1, relief="flat")
        self.result_label.pack(fill=tk.X, pady=10)

        ttk.Separator(cf_route, orient='horizontal').pack(fill='x', pady=15)
        
        ttk.Label(cf_route, text="Advanced Analytics", font=("Inter Bold", 10), background="#1e293b", foreground="#cbd5e1").pack(anchor="w", pady=(5, 10))
        ttk.Button(cf_route, text="Forwarding Look-up Tables", command=self.view_distance_table, style="Primary.TButton").pack(fill=tk.X, pady=10)

        self.draw_graph()
        self.prefill_random_edge()

    def on_algo_change(self, event=None):
        algo = self.algo_var.get()
        if algo == "Dijkstra":
            has_negative = any(data.get('weight', 0) < 0 for u, v, data in self.G.edges(data=True))
            if has_negative:
                messagebox.showwarning("Warning", "The current graph contains negative weights. Dijkstra's algorithm does not support them!")
        self.draw_graph()

    def prefill_random_edge(self):
        self.src_entry.delete(0, tk.END)
        self.dest_entry.delete(0, tk.END)
        self.weight_entry.delete(0, tk.END)
        
        try:
            self.extra_attach_entry.delete(0, tk.END)
            self.extra_dist_entry.delete(0, tk.END)
        except AttributeError:
            pass
            
        nodes = list(self.G.nodes)
        if len(nodes) >= 2:
            src, dest = random.sample(nodes, 2)
            self.src_entry.insert(0, src)
            self.dest_entry.insert(0, dest)
            try:
                self.extra_attach_entry.insert(0, src)
                self.extra_dist_entry.insert(0, str(random.randint(1, 30)))
            except AttributeError:
                pass
            
        self.weight_entry.insert(0, str(random.randint(1, 30)))

    def add_extra_node(self):
        target = self.extra_attach_entry.get().strip()
        dist_str = self.extra_dist_entry.get().strip()

        if not target or not dist_str:
            messagebox.showerror("Validation Error", "Target Node and Distance are required to add an extra node.")
            return

        if target not in self.G.nodes:
            messagebox.showerror("Node Not Found", f"Ensure the target node exists.")
            return

        try:
            dist = float(dist_str)
            if self.algo_var.get() == "Dijkstra" and dist < 0:
                messagebox.showerror("Invalid Weight", "Dijkstra's algorithm requires non-negative distances. Switch to Bellman-Ford to use negative weights.")
                return
        except ValueError:
            messagebox.showerror("Invalid Input", "Distance must be a number.")
            return

        node_name = str(self.node_count)
        self.G.add_node(node_name)
        self.node_count += 1
        
        self.G.add_edge(node_name, target, weight=dist)

        self.draw_graph()
        self.prefill_random_edge()
        messagebox.showinfo("Success", f"Extra node {node_name} added and attached to {target}.")

    def create_nodes(self):
        num_str = self.num_nodes_entry.get().strip()
        if not num_str.isdigit():
            messagebox.showerror("Error", "Please enter a valid positive integer.")
            return

        num = int(num_str)
        if num <= 0:
            messagebox.showerror("Error", "Number of nodes must be > 0.")
            return

        new_nodes = []
        for _ in range(num):
            node_name = str(self.node_count)
            self.G.add_node(node_name)
            new_nodes.append(node_name)
            self.node_count += 1
            
        # Automatically generate random paths for newly created nodes
        all_nodes = list(self.G.nodes)
        for new_node in new_nodes:
            # Connect each new node to 1 or 2 existing/new nodes randomly
            num_edges = random.randint(1, min(2, len(all_nodes)-1)) if len(all_nodes) > 1 else 0
            if num_edges > 0:
                potential_targets = [n for n in all_nodes if n != new_node]
                targets = random.sample(potential_targets, min(num_edges, len(potential_targets)))
                for target in targets:
                    if not self.G.has_edge(new_node, target):
                        self.G.add_edge(new_node, target, weight=random.randint(1, 30))

        self.num_nodes_entry.delete(0, tk.END)
        self.draw_graph()
        self.prefill_random_edge()
        messagebox.showinfo("Success", f"Generated {num} new nodes.")

    def add_edge(self):
        src = self.src_entry.get().strip()
        dest = self.dest_entry.get().strip()
        weight_str = self.weight_entry.get().strip()

        if not src or not dest or not weight_str:
            messagebox.showerror("Validation Error", "All fields are required to add an edge.")
            return

        if src not in self.G.nodes or dest not in self.G.nodes:
            messagebox.showerror("Node Not Found", f"Ensure both nodes exist. Format is EXACT (e.g. '1').")
            return

        try:
            weight = float(weight_str)
            if self.algo_var.get() == "Dijkstra" and weight < 0:
                messagebox.showerror("Invalid Weight", "Dijkstra's algorithm requires non-negative distances. Switch to Bellman-Ford to use negative weights.")
                return
        except ValueError:
            messagebox.showerror("Invalid Input", "Weight must be a number.")
            return

        if self.G.has_edge(src, dest):
            messagebox.showinfo("Updated", "Edge updated with the new distance.")

        self.G.add_edge(src, dest, weight=weight)
        
        self.draw_graph()
        self.prefill_random_edge()

    def delete_edge(self):
        src = self.src_entry.get().strip()
        dest = self.dest_entry.get().strip()

        if not src or not dest:
            messagebox.showerror("Error", "Source and Destination nodes are required to delete a connection.")
            return

        if self.G.has_edge(src, dest):
            self.G.remove_edge(src, dest)
            self.draw_graph()
            self.prefill_random_edge()
            messagebox.showinfo("Success", f"Connection between {src} and {dest} removed.")
        else:
            messagebox.showerror("Error", f"No connection exists between {src} and {dest}.")

    def find_path(self):
        start = self.start_entry.get().strip()
        end = self.end_entry.get().strip()
        algo = self.algo_var.get()

        if not start or not end:
            messagebox.showerror("Input Error", "Start and End nodes are required.")
            return

        if start not in self.G.nodes or end not in self.G.nodes:
            messagebox.showerror("Node Not Found", "Start and End nodes must exist in the network.")
            return

        method = 'dijkstra' if algo == "Dijkstra" else 'bellman-ford'

        if method == 'dijkstra':
            has_negative = any(data.get('weight', 0) < 0 for u, v, data in self.G.edges(data=True))
            if has_negative:
                messagebox.showerror("Algorithm Error", "Dijkstra's algorithm does not support negative edge weights. Please select Bellman-Ford or remove negative weights.")
                return

        try:
            path = nx.shortest_path(self.G, source=start, target=end, weight='weight', method=method)
            distance = nx.shortest_path_length(self.G, source=start, target=end, weight='weight', method=method)

            path_str = " -> ".join(path)
            result_text = f"--- Shortest Path ({algo}) ---\n{path_str}\n\nTotal Distance: {distance}"
            self.result_var.set(result_text)

            print(f"\n[{algo} Shortest Path Result]")
            print(f"Path taken: {path_str}")
            print(f"Total Distance/Weight: {distance}")

            self.draw_graph(highlight_path=path)
            self.show_algorithm_table(start)

        except nx.NetworkXNoPath:
            messagebox.showerror("No Route", f"There is no path connecting {start} and {end}.")
            self.result_var.set(f"No valid path discovered between {start} and {end}.")
            self.draw_graph()
        except nx.NetworkXUnbounded:
            messagebox.showerror("Negative Cycle", "Failure: Graph contains a negative-weight cycle!")
            self.result_var.set("Negative weight cycle detected.")
            self.draw_graph()

    def show_algorithm_table(self, start_node):
        algo = self.algo_var.get()
        method = 'dijkstra' if algo == "Dijkstra" else 'bellman-ford'

        top = tk.Toplevel(self.root)
        top.title(f"{algo} Distances from Node {start_node}")
        top.geometry("350x400")
        
        tk.Label(top, text=f"Shortest Distances from Node {start_node}\n(Method: {algo})", font=("Arial", 11, "bold")).pack(pady=10)
        
        text_area = tk.Text(top, wrap=tk.WORD, font=("Consolas", 10))
        text_area.pack(expand=True, fill=tk.BOTH, padx=10, pady=10)
        
        try:
            if method == 'dijkstra':
                distances = nx.single_source_dijkstra_path_length(self.G, start_node, weight='weight')
            else:
                distances = nx.single_source_bellman_ford_path_length(self.G, start_node, weight='weight')
        except nx.NetworkXNoPath:
            distances = {start_node: 0}
        except nx.NetworkXUnbounded:
            text_area.insert(tk.END, "Negative weight cycle detected in the graph.\nCannot compute shortest distances.")
            text_area.config(state=tk.DISABLED)
            return
            
        text_area.insert(tk.END, f"{'Source':<10} {'Destination':<15} {'Distance'}\n")
        text_area.insert(tk.END, "-"*45 + "\n")
        
        for node in sorted(self.G.nodes, key=lambda x: int(x) if x.isdigit() else x):
            if node in distances:
                dist = distances[node]
                text_area.insert(tk.END, f"{start_node:<10} {node:<15} {dist}\n")
            else:
                text_area.insert(tk.END, f"{start_node:<10} {node:<15} ∞ (Infinity)\n")
                
        text_area.config(state=tk.DISABLED)

    def clear_graph(self):
        self.G.clear()
        self.node_count = 1
        self.pos = None
        self.result_var.set("")
        self.draw_graph()
        self.prefill_random_edge()

    def delete_node(self):
        node = self.del_node_entry.get().strip()
        if not node:
            messagebox.showerror("Error", "Please enter a node to delete.")
            return
        if node not in self.G.nodes:
            messagebox.showerror("Error", f"Node '{node}' does not exist.")
            return
        self.G.remove_node(node)
        self.del_node_entry.delete(0, tk.END)
        self.draw_graph()
        self.prefill_random_edge()
        messagebox.showinfo("Success", f"Node '{node}' deleted securely.")

    def view_distance_table(self):
        algo = self.algo_var.get()
        method = 'dijkstra' if algo == "Dijkstra" else 'bellman-ford'

        if method == 'dijkstra':
            has_negative = any(data.get('weight', 0) < 0 for u, v, data in self.G.edges(data=True))
            if has_negative:
                messagebox.showerror("Algorithm Error", "Dijkstra's algorithm does not support negative edge weights. Switch to Bellman-Ford or remove negative weights first.")
                return

        top = tk.Toplevel(self.root)
        top.title("Distance Table")
        top.geometry("400x500")
        
        tk.Label(top, text=f"Network Distance Table\n(Computed via {algo})", font=("Arial", 12, "bold")).pack(pady=10)
        
        text_area = tk.Text(top, wrap=tk.WORD, font=("Consolas", 10))
        text_area.pack(expand=True, fill=tk.BOTH, padx=10, pady=10)
        
        if len(self.G.nodes) == 0:
            text_area.insert(tk.END, "No nodes in the network yet.")
        else:
            sorted_nodes = sorted(self.G.nodes, key=lambda x: int(x) if x.isdigit() else x)
            for source_node in sorted_nodes:
                text_area.insert(tk.END, f"=== Forwarding Table for Node {source_node} ===\n")
                text_area.insert(tk.END, f"{'Destination':<15} {'Next Hop':<15} {'Total Cost'}\n")
                text_area.insert(tk.END, "-"*45 + "\n")
                
                try:
                    if method == 'dijkstra':
                        distances, paths = nx.single_source_dijkstra(self.G, source_node, weight='weight')
                    else:
                        distances, paths = nx.single_source_bellman_ford(self.G, source_node, weight='weight')
                    
                    for dest_node in sorted_nodes:
                        if dest_node == source_node:
                            continue
                        if dest_node in distances:
                            cost = distances[dest_node]
                            path = paths[dest_node]
                            next_hop = path[1] if len(path) > 1 else dest_node
                            text_area.insert(tk.END, f"{dest_node:<15} {next_hop:<15} {cost}\n")
                        else:
                            text_area.insert(tk.END, f"{dest_node:<15} {'-':<15} ∞ (Unreachable)\n")
                except nx.NetworkXUnbounded:
                    text_area.insert(tk.END, "Negative weight cycle detected.\nCannot compute forwarding table.\n")
                        
                text_area.insert(tk.END, "\n")
                
        text_area.config(state=tk.DISABLED)

    def draw_graph(self, highlight_path=None):
        self.ax.clear()

        if len(self.G.nodes) == 0:
            self.ax.set_title("Network Topology (Uninitialized)", color='#94a3b8', fontsize=12)
            self.ax.axis('off')
            self.canvas.draw()
            return

        if self.pos is None or len(self.pos) != len(self.G.nodes):
            self.pos = nx.spring_layout(self.G, seed=42)

        # Modern Dark Node Rendering
        nx.draw_networkx_nodes(self.G, self.pos, ax=self.ax, node_color='#1e293b', node_size=1000, edgecolors='#38bdf8', linewidths=2)
        nx.draw_networkx_labels(self.G, self.pos, ax=self.ax, font_size=11, font_family="Inter", font_color="#f8fafc", font_weight="bold")

        all_edges = self.G.edges()
        path_edges = []
        if highlight_path:
            path_edges = list(zip(highlight_path, highlight_path[1:]))
            path_edges = [(u, v) if (u, v) in all_edges else (v, u) for u, v in path_edges]

        regular_edges = [e for e in all_edges if e not in path_edges]
        nx.draw_networkx_edges(self.G, self.pos, ax=self.ax, edgelist=regular_edges, edge_color='#334155', width=1.5, alpha=0.6)

        # Highlighted Path with vibrant "Neon" Green
        if highlight_path:
            nx.draw_networkx_edges(self.G, self.pos, ax=self.ax, edgelist=path_edges, edge_color='#22c55e', width=4)
            nx.draw_networkx_nodes(self.G, self.pos, ax=self.ax, nodelist=highlight_path, node_color='#22c55e', node_size=1100, edgecolors='#4ade80', linewidths=2.5)

        edge_labels = nx.get_edge_attributes(self.G, 'weight')
        nx.draw_networkx_edge_labels(self.G, self.pos, edge_labels=edge_labels, ax=self.ax, font_color='#94a3b8', font_family="Inter", font_weight='normal', bbox=dict(facecolor='#0f172a', edgecolor='none', pad=0.5))

        algo = self.algo_var.get() if hasattr(self, 'algo_var') else "Network Routing"
        self.ax.set_title(f"{algo} Protocol Visualization", fontsize=14, fontweight='bold', color='#38bdf8', pad=20)
        self.ax.axis('off')
        
        self.figure.tight_layout()
        self.canvas.draw()

if __name__ == "__main__":
    root = tk.Tk()
    app = NetworkRoutingApp(root)
    root.mainloop()

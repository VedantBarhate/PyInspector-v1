import networkx as nx
import matplotlib.pyplot as plt
from io import BytesIO
import os

def build_global_dependency_graph(analyses):
    G = nx.DiGraph()

    for data in analyses:
        file_name = os.path.basename(data["file"])
        for imp in data["imports"]:
            for target in analyses:
                tgt_name = os.path.basename(target["file"]).replace(".py", "")
                if tgt_name in imp and tgt_name != file_name:
                    G.add_edge(file_name, os.path.basename(target["file"]))

    return draw_graph(G, "Global File Dependency Graph")

def draw_graph(G, title):
    pos = nx.spring_layout(G, seed=42)
    plt.figure(figsize=(8, 5))  # Reduced size for better fit
    nx.draw(
        G, pos,
        with_labels=True,
        node_size=1200,
        node_color="skyblue",
        edge_color="gray",
        font_size=9
    )
    plt.title(title, fontsize=12)
    plt.tight_layout()  # Ensures layout is nicely compact
    buf = BytesIO()
    plt.savefig(buf, format="png", dpi=150)  # Higher DPI for clarity at smaller size
    plt.close()
    buf.seek(0)
    return buf




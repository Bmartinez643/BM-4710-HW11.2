import networkx as nx

G = nx.DiGraph()
G.add_edge("a", "b", relation="isa", weight=0.9)
G.add_edge("b", "c", relation="couldbe", weight=0.85)
G.add_edge("a", "d", relation="oncewas", weight=0.6)
G.add_edge("d", "c", relation="should", weight=0.4)

def find_inductive_edges(G, max_hops):
    new_edges = []

    for source in G.nodes():
        for target in G.nodes():
            if source != target and not G.has_edge(source, target):
                for path in nx.all_simple_paths(G, source=source, target=target, cutoff=max_hops):  
                    print(f"Unlinked nodes: {source}, {target}")

                    if len(path) == 3:
                        belief = 1.0
                        relationships = set()
                        for i in range(len(path) - 1):
                            u, v = path[i], path[i + 1]
                            edge = G[u][v]
                            belief *= edge["weight"]
                            relationships = set({edge["relation"]}).union(relationships)
                            #rel_label = edge["relation"]
                    
                    if belief >= .5:
                        rel_label = ''.join(relationships)
                        new_edges.append((source, target, round(belief, 3), rel_label, list(path)))
    return new_edges        

def add_inferred_edges(G, inferred_edges):
    for a, c, weight, rel, path in inferred_edges:
        G.add_edge(a, c, relation=rel, weight=weight)
print("Original Full Graph")
for u, v, data in G.edges(data=True):
    print(f"({u})-[{data['relation']}, ({data['weight']})]->({v})")

    
edges = find_inductive_edges(G, 2)
add_inferred_edges(G, edges)
print("New Full Graph")
for u, v, data in G.edges(data=True):
    print(f"({u})-[{data['relation']}, ({data['weight']})]->({v})")
              

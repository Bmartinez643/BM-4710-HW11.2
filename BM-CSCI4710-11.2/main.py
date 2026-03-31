import networkx as nx
import requests
from gradio_client import Client

G = nx.DiGraph()

def get_english_edges(term, limit=25):
    client = Client("cstr/conceptnet_normalized")
    result = client.predict(
        start_node=term,
        start_lang="en",
        relation="",
        end_node="",
        end_lang="en",
        limit=limit,
        api_name="/run_query"
    )

    edges = []
    highest_weight = 0

    for edge in result[0]['data']:
        raw_weight = edge[3]

        if raw_weight > highest_weight:
            highest_weight = raw_weight

        edges.append((edge[0].lower(), edge[1].lower(), edge[2].lower(), raw_weight))

    print(edges)
    return edges, highest_weight

def strongest_belief(subject):
    if subject not in G:
        return None
    best = None
    best_score = 0
    for v in G.successors(subject):
        data = G[subject][v]
        if data["weight"] > best_score:
            best = (subject, data["relation"], v, data["weight"])
            best_score = data["weight"]
    return best

def populate_graph(topics, G):
    for topic in topics:
        edges, highest_weight = get_english_edges(topic)
        for subj, rel, obj, weight in edges:
            G.add_edge(subj, obj, relation=rel, weight=weight)
        print("Full Graph")
        for u, v, data in G.edges(data=True):
            print(f"({u})-[{data['relation']} ({data['weight']})]->({v})")

def find_fact(subject, relation):
    global G
    if subject not in G:
        return []
    return [
        (subject, relation, v, G[subject][v]) for v in G.successors(subject) if G[subject][v]["relation"] == relation
    ]

def find_inductive_edges(G, max_hops):
    new_edges = []

    all_weights = [data["weight"] for u, v, data in G.edges(data=True)]
    highest_weight = max(all_weights) if all_weights else 0
    threshold = highest_weight / 2

    for source in G.nodes():
        for target in G.nodes():
            if source != target and not G.has_edge(source, target):
                for path in nx.all_simple_paths(G, source=source, target=target, cutoff=max_hops):

                    if len(path) == 3:
                        belief = 1.0
                        best_rel = ""
                        best_rel_weight = -1

                        for i in range(len(path) - 1):
                            u, v = path[i], path[i + 1]
                            edge = G[u][v]
                            belief *= edge["weight"]

                            if edge["weight"] > best_rel_weight:
                                best_rel_weight = edge["weight"]
                                best_rel = edge["relation"]

                        if belief >= threshold:
                            new_edges.append((source, target, round(belief, 3), best_rel, list(path)))
    return new_edges

def add_inferred_edges(G, inferred_edges):
    for a, c, weight, rel, path in inferred_edges:
        G.add_edge(a, c, weight=weight, relation=rel)

def print_graph(G):
    for u, v, data in G.edges(data=True):
        print(f"({u})-[{data['relation']}, ({data['weight']})]->({v})")


if __name__ == "__main__":
    causes = ["thought", "knowledge", "truth", "experience"]
    rule = "isa"
    populate_graph(causes, G)
    for cause in causes:
        print(f"\nMost confident belief about '{cause}':")
        best = strongest_belief(cause)
        if best:
            subj, rel, obj, w = best
            print(f"({subj})-[{rel} ({w})]->({obj})")
        else:
            print("No outgoing edges found.")

        print(f"\n\nDeductive query: {cause} {rule}?")
        for subj, rel, obj, weight in find_fact(cause, rule):
            print(f"({subj})-[{rel} ({weight})]->({obj})")

    print("Before:")
    print_graph(G)
    edges = find_inductive_edges(G, 2)
    add_inferred_edges(G, edges)
    print("After:")
    print_graph(G)
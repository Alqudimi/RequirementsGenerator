
import networkx as nx
import matplotlib.pyplot as plt
import logging

logger = logging.getLogger("AdvancedDependencyAnalyzer")

class DependencyGraph:
    def __init__(self):
        self.graph = nx.DiGraph()
        self.cycles = []
        self.communities = []
    
    def add_dependency(self, source: str, target: str, weight: int = 1, relationship: str = "depends"):
        if not self.graph.has_node(source):
            self.graph.add_node(source)
        if not self.graph.has_node(target):
            self.graph.add_node(target)
        
        if self.graph.has_edge(source, target):
            self.graph[source][target]["weight"] += weight
            self.graph[source][target]["relationships"].add(relationship)
        else:
            self.graph.add_edge(source, target, weight=weight, relationships={relationship})
    
    def find_cycles(self):
        try:
            self.cycles = list(nx.simple_cycles(self.graph))
            return self.cycles
        except nx.NetworkXNoCycle:
            return []
    
    def find_communities(self):
        """اكتشاف مجتمعات التبعيات باستخدام خوارزمية Louvain"""
        try:
            undirected_graph = self.graph.to_undirected()
            communities = nx.community.louvain_communities(undirected_graph)
            self.communities = list(communities)
            return self.communities
        except Exception as e:
            logger.warning(f"Community detection failed: {e}")
            return []
    
    def get_circular_dependencies(self):
        return self.cycles
    
    def visualize(self, output_path: str, format: str = "png"):
        plt.figure(figsize=(24, 18))
        
        # استخدام تخطيط أكثر تقدمًا
        pos = nx.spring_layout(self.graph, k=2, iterations=100, scale=2)
        
        # رسم العقد مع ألوان حسب درجة المركزية
        node_sizes = [500 + 100 * nx.degree_centrality(self.graph)[n] for n in self.graph.nodes()]
        node_colors = [nx.betweenness_centrality(self.graph)[n] for n in self.graph.nodes()]
        
        nodes = nx.draw_networkx_nodes(self.graph, pos, node_color=node_colors, 
                                     node_size=node_sizes, alpha=0.8, cmap=plt.cm.viridis)
        
        # رسم الحواف
        edges = nx.draw_networkx_edges(self.graph, pos, edge_color="gray", 
                                     arrows=True, arrowsize=20, alpha=0.6)
        
        # التسميات
        nx.draw_networkx_labels(self.graph, pos, font_size=8, font_weight="bold")
        
        # إضافة مقياس الألوان
        plt.colorbar(nodes, label="Betweenness Centrality")
        plt.title("Advanced Dependency Graph Analysis", size=20, pad=20)
        plt.axis("off")
        plt.tight_layout()
        plt.savefig(output_path, format=format, dpi=300, bbox_inches="tight")
        plt.close()
    
    def export_gexf(self, output_path: str):
        nx.write_gexf(self.graph, output_path)
    
    def get_centrality_metrics(self):
        return {
            "degree_centrality": nx.degree_centrality(self.graph),
            "betweenness_centrality": nx.betweenness_centrality(self.graph),
            "eigenvector_centrality": nx.eigenvector_centrality(self.graph, max_iter=1000),
        }




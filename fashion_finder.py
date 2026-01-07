
import json
import networkx as nx
import chromadb
from chromadb.config import Settings
from openai import OpenAI
import os
import pickle
from dotenv import load_dotenv
from typing import Optional, Any
from langchain.agents import create_agent
from langchain.agents.middleware import SummarizationMiddleware
from langchain.tools import tool, ToolRuntime
from langgraph.checkpoint.memory import MemorySaver

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=OPENAI_API_KEY)

def normalize_data(data):
    """Normalize string data to lowercase for consistency."""
    if isinstance(data, str):
        return data.lower().strip()
    elif isinstance(data, list):
        return [normalize_data(item) for item in data]
    elif isinstance(data, dict):
        return {k: normalize_data(v) for k, v in data.items()}
    return data

class SustainableFashionFinder:
    def __init__(self, brands_path, products_path, wardrobe_path, db_path="./chroma_db", graph_path="data/fashion_graph.pkl"):
        self.db_path = db_path
        self.graph_path = graph_path
        self.client = client
        
        # Load and normalize data
        with open(brands_path, 'r') as f:
            self.brands_data = normalize_data(json.load(f))
        with open(products_path, 'r') as f:
            self.products_data = normalize_data(json.load(f))
        with open(wardrobe_path, 'r') as f:
            self.wardrobe_data = normalize_data(json.load(f))
            
        # Initialize Knowledge Graph
        self.graph = self._build_graph()
        self._save_graph()
        
        # Initialize ChromaDB
        self.chroma_client = chromadb.PersistentClient(path=self.db_path)
        self.collection = self.chroma_client.get_or_create_collection(name="sustainable_products")
        self._populate_vector_db()
        
        # Initialize LangChain Agent with built-in middleware
        self.memory_saver = MemorySaver()
        self.agent = self._create_agent()

    def _build_graph(self):
        G = nx.Graph()
        
        # Add Brands
        for brand in self.brands_data:
            G.add_node(brand['brand_id'], type='brand', **brand)
            
        # Add Products
        for product in self.products_data:
            pid = product['product_id']
            G.add_node(pid, type='product', **product)
            G.add_edge(pid, product['brand_id'], relation='produced_by')
            
            # Material nodes
            material = product['material']
            if not G.has_node(material):
                G.add_node(material, type='material')
            G.add_edge(pid, material, relation='made_of')
            
            # Style tags
            for tag in product['style_tags']:
                if not G.has_node(tag):
                    G.add_node(tag, type='style')
                G.add_edge(pid, tag, relation='has_style')
                
        # Add Wardrobe
        for item in self.wardrobe_data:
            wid = item['item_id']
            G.add_node(wid, type='wardrobe_item', **item)
            
            # Connect to materials and styles
            material = item['material']
            if not G.has_node(material):
                G.add_node(material, type='material')
            G.add_edge(wid, material, relation='made_of')
            
            for tag in item['style_tags']:
                if not G.has_node(tag):
                    G.add_node(tag, type='style')
                G.add_edge(wid, tag, relation='has_style')
                
        return G

    def _save_graph(self):
        with open(self.graph_path, 'wb') as f:
            pickle.dump(self.graph, f)
        print(f"Knowledge Graph saved to {self.graph_path}")

    def _get_embedding(self, text):
        response = self.client.embeddings.create(input=[text], model="text-embedding-ada-002")
        return response.data[0].embedding

    def _populate_vector_db(self):
        # Only add if collection is empty
        if self.collection.count() == 0:
            documents = []
            metadatas = []
            ids = []
            embeddings = []
            
            for product in self.products_data:
                brand = next((b for b in self.brands_data if b['brand_id'] == product['brand_id']), None)
                if not brand:
                    continue
                
                content = f"{product['product_name']} {product['category']} {product['material']} {' '.join(product['style_tags'])}"
                documents.append(content)
                metadatas.append({
                    "product_id": product['product_id'],
                    "product_name": product['product_name'],
                    "brand_name": brand['brand_name'],
                    "price_usd": str(product.get('price_usd', 'N/A')),
                    "material": product['material'],
                    "category": product['category'],
                    "sustainability_score": brand['sustainability_score'],
                    "sustainability_notes": brand['sustainability_notes']
                })
                ids.append(product['product_id'])
                embeddings.append(self._get_embedding(content))
                
            self.collection.add(
                documents=documents,
                embeddings=embeddings,
                metadatas=metadatas,
                ids=ids
            )
            print(f"ChromaDB populated with {len(ids)} products.")

    def _create_agent(self):
        """Create LangChain agent with tools and middleware."""
        
        # Define tools using @tool decorator
        @tool
        def search_sustainable_products(query: str, min_score: int = 3) -> str:
            """Search for sustainable fashion alternatives based on user query.
            
            Args:
                query: The fashion item or style to search for (e.g., 'black blazer', 'summer dress')
                min_score: Minimum sustainability score (1-5), default is 3
            
            Returns:
                JSON string containing list of sustainable product alternatives with full details including prices
            """
            query_text = query.lower().strip()
            query_embedding = self._get_embedding(query_text)
            
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=5,
                where={"sustainability_score": {"$gte": min_score}}
            )
            
            if not results['ids'][0]:
                return json.dumps({"status": "no_results", "message": "No sustainable alternatives found."})
            
            alternatives = []
            for i, pid in enumerate(results['ids'][0]):
                metadata = results['metadatas'][0][i]
                alternatives.append({
                    "product_id": metadata.get('product_id'),
                    "product_name": metadata.get('product_name'),
                    "brand": metadata.get('brand_name'),
                    "material": metadata.get('material'),
                    "category": metadata.get('category'),
                    "price_usd": metadata.get('price_usd'),
                    "sustainability_score": metadata.get('sustainability_score'),
                    "sustainability_notes": metadata.get('sustainability_notes')
                })
            
            return json.dumps({
                "status": "success",
                "query": query_text,
                "alternatives": alternatives,
                "count": len(alternatives)
            })
        
        @tool
        def search_wardrobe(style_tag: Optional[str] = None, material: Optional[str] = None) -> str:
            """Search through user's current wardrobe items, optionally filtered by style or material.
            
            Args:
                style_tag: Optional style tag to filter by (e.g., 'casual', 'formal', 'sporty')
                material: Optional material to filter by (e.g., 'cotton', 'silk', 'wool')
            
            Returns:
                JSON string containing list of wardrobe items matching the filters
            """
            wardrobe_items = []
            for node_id, node_data in self.graph.nodes(data=True):
                if node_data.get('type') == 'wardrobe_item':
                    item = {
                        "item_id": node_id,
                        "display_name": node_data.get('display_name'),
                        "material": node_data.get('material'),
                        "style_tags": node_data.get('style_tags', [])
                    }
                    
                    # Apply filters
                    if style_tag and style_tag.lower() not in [tag.lower() for tag in item.get('style_tags', [])]:
                        continue
                    if material and material.lower() != item.get('material', '').lower():
                        continue
                    
                    wardrobe_items.append(item)
            
            return json.dumps({
                "status": "success",
                "wardrobe_items": wardrobe_items,
                "count": len(wardrobe_items),
                "filters_applied": {"style_tag": style_tag, "material": material}
            })
        
        @tool
        def search_brands(sustainability_score_min: int = 1, sustainability_score_max: int = 5) -> str:
            """Search sustainable fashion brands with graph enrichment showing their products.
            
            Args:
                sustainability_score_min: Minimum sustainability score (1-5)
                sustainability_score_max: Maximum sustainability score (1-5)
            
            Returns:
                JSON string containing list of brands with their products and details
            """
            brands_list = []
            
            for brand in self.brands_data:
                score = brand.get('sustainability_score', 0)
                if sustainability_score_min <= score <= sustainability_score_max:
                    # Get products for this brand using graph
                    brand_products = []
                    for product in self.products_data:
                        if product['brand_id'] == brand['brand_id']:
                            brand_products.append({
                                "product_id": product['product_id'],
                                "product_name": product['product_name'],
                                "category": product['category'],
                                "material": product['material'],
                                "price_usd": product.get('price_usd', 'N/A')
                            })
                    
                    brands_list.append({
                        "brand_id": brand['brand_id'],
                        "brand_name": brand['brand_name'],
                        "sustainability_score": score,
                        "sustainability_notes": brand['sustainability_notes'],
                        "products": brand_products,
                        "product_count": len(brand_products)
                    })
            
            return json.dumps({
                "status": "success",
                "brands": brands_list,
                "count": len(brands_list),
                "score_range": {"min": sustainability_score_min, "max": sustainability_score_max}
            })
        
        @tool
        def get_styling_recommendations(product_id: str) -> str:
            """Get styling recommendations for a product based on wardrobe compatibility.
            
            Args:
                product_id: The product ID to get recommendations for
            
            Returns:
                JSON string containing styling recommendations and compatible wardrobe items
            """
            if product_id not in self.graph.nodes:
                return json.dumps({"status": "error", "message": f"Product {product_id} not found"})
            
            product_node = self.graph.nodes[product_id]
            product_styles = product_node.get('style_tags', [])
            product_material = product_node.get('material', '')
            
            # Find compatible wardrobe items
            compatible_items = []
            for node_id, node_data in self.graph.nodes(data=True):
                if node_data.get('type') == 'wardrobe_item':
                    wardrobe_styles = node_data.get('style_tags', [])
                    # Check for style overlap
                    if any(style in wardrobe_styles for style in product_styles):
                        compatible_items.append({
                            "item_id": node_id,
                            "display_name": node_data.get('display_name'),
                            "shared_styles": [s for s in product_styles if s in wardrobe_styles]
                        })
            
            return json.dumps({
                "status": "success",
                "product_id": product_id,
                "product_name": product_node.get('product_name'),
                "product_styles": product_styles,
                "compatible_wardrobe_items": compatible_items,
                "compatibility_count": len(compatible_items)
            })
    
        @tool
        def compare_products(product_ids: list[str]) -> str:
            """Compare multiple products side-by-side with all details including prices.
            
            Args:
                product_ids: List of product IDs to compare
            
            Returns:
                JSON string containing detailed comparison of the products
            """
            comparison = []
            
            for pid in product_ids:
                if pid in self.graph.nodes:
                    product_node = self.graph.nodes[pid]
                    # Get brand info
                    brand_id = next((v for u, v, d in self.graph.edges(pid, data=True) if d['relation'] == 'produced_by'), None)
                    brand_node = self.graph.nodes[brand_id] if brand_id else {}
                    
                    comparison.append({
                        "product_id": pid,
                        "product_name": product_node.get('product_name'),
                        "brand": brand_node.get('brand_name'),
                        "category": product_node.get('category'),
                        "material": product_node.get('material'),
                        "price_usd": product_node.get('price_usd'),
                        "style_tags": product_node.get('style_tags', []),
                        "sustainability_score": brand_node.get('sustainability_score'),
                        "sustainability_notes": brand_node.get('sustainability_notes')
                    })
            
            return json.dumps({
                "status": "success",
                "products_compared": len(comparison),
                "comparison": comparison
            })
        
        # Create agent with tools and middleware
        agent = create_agent(
            model="gpt-4.1",
            tools=[
                search_sustainable_products,
                search_wardrobe,
                search_brands,
                get_styling_recommendations,
                compare_products
            ],
            middleware=[
                SummarizationMiddleware(
                    model="gpt-4o-mini",
                    max_tokens_before_summary=5000,
                    messages_to_keep=10
                )
            ],
            checkpointer=self.memory_saver,
            system_prompt="""You are an expert sustainable fashion advisor. Your role is to:
1. Help users find eco-friendly fashion alternatives
2. Provide detailed product information including prices
3. Give styling recommendations based on their wardrobe
4. Explain sustainability benefits
5. Compare products to help users make informed decisions
6. Sustainability score ranges from 1-5 where 1 is very poor

Always include price information in your recommendations. 
Be persuasive about why sustainable alternatives are better for the environment and quality. 
Use the available tools to search products, analyze wardrobe compatibility, and provide comprehensive recommendations."""
        )
        
        return agent

    def query(self, query_text: str, config: Optional[dict] = None) -> str:
        """
        Query the sustainable fashion finder with conversation state management.
        
        Args:
            query_text: User's fashion query
            config: Configuration dict with thread_id for conversation continuity
        
        Returns:
            LLM response with product recommendations including prices
        """
        if config is None:
            config = {"configurable": {"thread_id": "default_thread"}}
        
        # Invoke agent with checkpointer for conversation persistence
        result = self.agent.invoke(
            {"messages": [{"role": "user", "content": query_text}]},
            config=config
        )
        
        # Extract response
        if isinstance(result, dict) and "messages" in result:
            messages = result["messages"]
            if messages:
                last_message = messages[-1]
                if hasattr(last_message, 'content'):
                    return last_message.content
                elif isinstance(last_message, dict) and 'content' in last_message:
                    return last_message['content']
        
        return "No response generated."

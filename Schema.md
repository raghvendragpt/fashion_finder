# Sustainable Fashion Finder - Schema Documentation

## 1. Knowledge Graph Schema (NetworkX)

The Knowledge Graph models relationships between brands, products, wardrobe items, materials, and styles to enable rich queries and compatibility analysis.

### Node Types and Attributes

| Node Type         | Attributes                                                                 | Description                                                      |
|-------------------|----------------------------------------------------------------------------|------------------------------------------------------------------|
| **Brand**         | `brand_id`, `brand_name`, `sustainability_score`, `sustainability_notes`   | Fashion brand and its sustainability profile                     |
| **Product**       | `product_id`, `product_name`, `brand_id`, `category`, `color`, `material`, `price_usd`, `style_tags` | Catalog item available for purchase                              |
| **WardrobeItem**  | `item_id`, `display_name`, `category`, `color`, `material`, `style_tags`   | Item owned by the user                                           |
| **Material**      | `name`                                                                     | Fabric or material (e.g., "Tencel", "Polyester")               |
| **Style**         | `name`                                                                     | Stylistic tag (e.g., "formal", "casual", "workwear")         |

### Relationship Types (Edges)

| Relationship      | Source Node         | Target Node   | Description                                      |
|-------------------|--------------------|--------------|--------------------------------------------------|
| **produced_by**   | `Product`          | `Brand`      | Links a product to its manufacturer              |
| **made_of**       | `Product`/`WardrobeItem` | `Material`    | Links an item to its primary material            |
| **has_style**     | `Product`/`WardrobeItem` | `Style`       | Links an item to its stylistic attributes        |

---

## 2. Vector Database Schema (ChromaDB)

ChromaDB stores semantic embeddings of products for similarity search and retrieval.

### Collection: `sustainable_products`

| Field         | Type           | Description                                                      |
|-------------- |--------------- |------------------------------------------------------------------|
| **ID**        | `string`       | The `product_id` from the catalog                                |
| **Embedding** | `list[float]`  | 1536-dimensional vector (OpenAI `text-embedding-ada-002`)        |
| **Document**  | `string`       | Concatenated product attributes: `{name} {category} {material} {style_tags}` |

### Metadata Schema

| Metadata Key           | Type     | Description                                 |
|-----------------------|----------|---------------------------------------------|
| **product_id**        | `string` | Unique product identifier                   |
| **product_name**      | `string` | Name of the product                         |
| **brand_name**        | `string` | Name of the brand                           |
| **price_usd**         | `string` | Price in USD                                |
| **material**          | `string` | Main material                               |
| **category**          | `string` | Product category                            |
| **sustainability_score** | `int` | Brand's sustainability rating (1-5)         |
| **sustainability_notes** | `string` | Brand's sustainability notes               |

---

## 3. LangChain Agent Tools

The agent orchestrates multiple tools for intelligent recommendations and analysis:

| Tool Name                    | Purpose                                                        | Input/Output Schema |
|------------------------------|----------------------------------------------------------------|---------------------|
| **search_sustainable_products** | Find sustainable alternatives by semantic similarity and score | Input: `query`, `min_score`<br>Output: JSON with alternatives |
| **search_wardrobe**             | Search user's wardrobe by style/material                      | Input: `style_tag`, `material`<br>Output: JSON with items |
| **search_brands**               | List brands and their products by sustainability score        | Input: `sustainability_score_min`, `sustainability_score_max`<br>Output: JSON with brands and products |
| **get_styling_recommendations** | Find wardrobe compatibility for a product                    | Input: `product_id`<br>Output: JSON with compatible items |
| **compare_products**            | Compare multiple products side-by-side                       | Input: `product_ids`<br>Output: JSON with comparison |

---

## 4. Data Flow (RAG Pipeline)

1. **User Query**: User enters a product or style.
2. **Semantic Retrieval**: Query is embedded and top 5 similar products are retrieved from ChromaDB (with sustainability filter).
3. **Graph Enrichment**: For each product, the Knowledge Graph is traversed to find brand, material, and style compatibility with the user's wardrobe.
4. **LLM Synthesis**: LangChain agent (GPT-4) receives product and context, generates recommendations and explanations.

---

## 5. Example JSON Schemas

### Brand
```json
{
	"brand_id": "string",
	"brand_name": "string",
	"sustainability_score": 1-5,
	"sustainability_notes": "string"
}
```

### Product
```json
{
	"product_id": "string",
	"product_name": "string",
	"brand_id": "string",
	"category": "string",
	"color": "string",
	"material": "string",
	"price_usd": "number",
	"style_tags": ["string"]
}
```

### Wardrobe Item
```json
{
	"item_id": "string",
	"display_name": "string",
	"category": "string",
	"color": "string",
	"material": "string",
	"style_tags": ["string"]
}
```

---

## 6. Storage
- **Knowledge Graph**: Serialized as `data/fashion_graph.pkl`
- **Vector DB**: Stored in `chroma_db/` directory
- **Data Files**: JSON files in `data/` directory

---

## 7. References
- See `fashion_finder.py` for implementation details
- See `README.md` for architecture and usage

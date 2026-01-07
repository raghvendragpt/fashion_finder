# Sustainable Fashion Finder

A sophisticated AI-powered application that helps users discover eco-friendly fashion alternatives based on their preferences and existing wardrobe. The application combines Knowledge Graphs, Vector Databases, and Large Language Models to provide personalized, sustainable fashion recommendations.

---

## 📋 Table of Contents

- [Overview](#overview)
- [Technology Stack](#technology-stack)
- [Architecture](#architecture)
- [Project Structure](#project-structure)
- [Installation & Setup](#installation--setup)
- [How It Works](#how-it-works)
- [Data Schema](#data-schema)
- [Key Features](#key-features)
- [Usage](#usage)

---

## 🎯 Overview

**Sustainable Fashion Finder** is an intelligent recommendation system designed to bridge the gap between sustainable fashion and consumer preferences. Users can input products they're considering purchasing, and the application returns curated, eco-friendly alternatives that match their style and complement their existing wardrobe.

The application leverages:
- **Knowledge Graphs** to model complex fashion relationships
- **Vector Databases** for semantic product similarity
- **Large Language Models** for intelligent reasoning and personalized recommendations
- **Web Interface** built with Streamlit for easy user interaction

---

## 🛠️ Technology Stack

### Backend Technologies

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Orchestration** | Python 3.x | Core application logic |
| **Knowledge Graph** | NetworkX | Models products, brands, materials, styles, and wardrobe relationships |
| **Vector Database** | ChromaDB | Stores product embeddings for semantic search and retrieval |
| **LLM Integration** | OpenAI API (GPT-4, text-embedding-ada-002) | Powers AI recommendations and embedding generation |
| **Agent Framework** | LangChain | Orchestrates multi-tool agents for complex queries |
| **Conversation State** | LangGraph (MemorySaver) | Manages conversation history and context continuity |

### Frontend Technologies

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Web Framework** | Streamlit | Interactive web UI for user engagement |
| **Styling** | Custom CSS (within Streamlit) | Enhanced visual design and UX |
| **Data Loading** | JSON | Configuration and data file management |

### Data & Configuration

| Component | Format | Purpose |
|-----------|--------|---------|
| **Brands Data** | JSON | Sustainability profiles of fashion brands |
| **Products Data** | JSON | Fashion product catalog with attributes |
| **Wardrobe Data** | JSON | User's existing wardrobe items |
| **Environment Variables** | .env | API keys and configuration management |

---

## 🏗️ Architecture

The application follows a **Retrieval-Augmented Generation (RAG)** architecture with three core layers:

### Layer 1: Knowledge Representation
- **Knowledge Graph (NetworkX)**
  - Nodes: Brands, Products, WardrobeItems, Materials, Styles
  - Edges: produced_by, made_of, has_style relationships
  - Enables complex relationship queries and wardrobe compatibility analysis

### Layer 2: Semantic Retrieval
- **Vector Database (ChromaDB)**
  - Stores 1536-dimensional embeddings (text-embedding-ada-002)
  - Metadata includes: product_id, sustainability_score, category, material
  - Supports similarity-based filtering with sustainability thresholds

### Layer 3: Intelligent Reasoning
- **LLM Agent (LangChain + GPT-4)**
  - Multi-tool agent with 5 specialized tools:
    - `search_sustainable_products`: Find eco-friendly alternatives
    - `search_wardrobe`: Query user's wardrobe items
    - `search_brands`: Browse sustainable brands by score
    - `get_styling_recommendations`: Wardrobe compatibility analysis
    - `compare_products`: Side-by-side product comparison
  - Includes SummarizationMiddleware to manage context window
  - MemorySaver checkpoint for conversation persistence

### Data Flow

```
User Input
    ↓
Streamlit UI
    ↓
SustainableFashionFinder.query()
    ↓
LangChain Agent
    ↓
[Tool Selection & Execution]
    ├→ search_sustainable_products (Vector DB Query)
    ├→ search_wardrobe (Knowledge Graph Traversal)
    ├→ search_brands (Brand Search)
    ├→ get_styling_recommendations (Graph Analysis)
    └→ compare_products (Multi-Product Analysis)
    ↓
GPT-4 Synthesis & Response
    ↓
Streamlit Display
```

---

## 📁 Project Structure

```
Analyzing Fashion Brands and Products for Sustainability/
├── fashion_finder.py              # Core business logic & AI integration
├── streamlit_app.py               # Web UI application
├── requirements.txt               # Python dependencies
├── Schema.md                      # Data schema documentation
├── test.ipynb                     # Jupyter notebook for testing/exploration
├── data/
│   ├── brands.json               # Fashion brand data with sustainability scores
│   ├── fashion_brands.json       # Product catalog (alternative naming)
│   └── user_wardrobe.json        # User's wardrobe items
├── chroma_db/                    # ChromaDB persistent storage
│   ├── chroma.sqlite3
│   └── [collection indexes]
└── __pycache__/                  # Python cache files
```

---

## 🚀 Installation & Setup

### Prerequisites
- Python 3.8+
- OpenAI API key
- pip package manager

### Step 1: Install Dependencies

```bash
cd "Analyzing Fashion Brands and Products for Sustainability"
pip install -r requirements.txt
```

### Step 2: Configure Environment

Create a `.env` file in the project directory:

```
OPENAI_API_KEY=your_openai_api_key_here
```

### Step 3: Prepare Data

Ensure the following JSON files exist in the `data/` directory:
- `brands.json` - Brand sustainability profiles
- `fashion_brands.json` - Product catalog
- `user_wardrobe.json` - User wardrobe items

### Step 4: Run the Application

```bash
streamlit run streamlit_app.py
```

The application will be available at `http://localhost:8501`

---

## 💡 How It Works

### User Interaction Flow

1. **User Enters Product Query**
   - User types a product they're considering (e.g., "Black Polyester Blazer")

2. **Semantic Search**
   - Query is converted to an embedding using OpenAI's text-embedding-ada-002
   - ChromaDB searches for 5 most similar products with sustainability_score ≥ 3

3. **Knowledge Graph Enrichment**
   - For each retrieved product, the Knowledge Graph is traversed to find:
     - Associated brand details
     - Shared materials with user's wardrobe
     - Shared style tags for compatibility

4. **AI Synthesis**
   - GPT-4 receives:
     - Retrieved product details (from Vector DB)
     - Wardrobe compatibility context (from Knowledge Graph)
     - System prompt for sustainable fashion expertise
   - Generates personalized, persuasive recommendations

5. **User Receives Recommendations**
   - Recommendations displayed with:
     - Product names and details
     - Price information
     - Sustainability scores and notes
     - Styling compatibility explanations
     - Environmental benefits

### Key Components in Action

**SustainableFashionFinder Class** (`fashion_finder.py`):
- `__init__()`: Initializes Knowledge Graph, ChromaDB, and LangChain Agent
- `_build_graph()`: Constructs the NetworkX graph with all relationships
- `_populate_vector_db()`: Generates and stores product embeddings
- `_create_agent()`: Configures the 5-tool agent with LLM
- `query()`: Main entry point for user queries with conversation state management

**Streamlit UI** (`streamlit_app.py`):
- Displays wardrobe sidebar with user's current items
- Shows available sustainable brands and their scores
- Provides quick suggestion buttons for common searches
- Renders AI recommendations in styled boxes
- Includes informational sections about the app and sustainability scores

---

## 📊 Data Schema

### Brands Schema
```json
{
  "brand_id": "string",
  "brand_name": "string",
  "sustainability_score": 1-5,
  "sustainability_notes": "string"
}
```

### Products Schema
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

### Wardrobe Items Schema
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

### Knowledge Graph Structure
- **Nodes**: Brands, Products, WardrobeItems, Materials, Styles
- **Edges**: produced_by, made_of, has_style
- **Storage**: Persisted as `data/fashion_graph.pkl`

### Vector Database Schema (ChromaDB)
- **Collection**: `sustainable_products`
- **Embeddings**: 1536-dimensional vectors (OpenAI text-embedding-ada-002)
- **Metadata**: product_id, sustainability_score, category, material, brand details
- **Storage**: `chroma_db/` directory with SQLite backend

---

## ✨ Key Features

### 1. **Semantic Product Search**
   - Finds similar products using embeddings
   - Filters by sustainability threshold
   - Returns top 5 most relevant alternatives

### 2. **Knowledge Graph Analysis**
   - Models complex fashion relationships
   - Enables wardrobe compatibility checks
   - Provides context for AI recommendations

### 3. **LangChain Agent Tools**
   - Multi-tool orchestration for complex queries
   - Specialized tools for different aspects (search, compare, recommend)
   - Automatic tool selection based on user intent

### 4. **Conversation State Management**
   - MemorySaver checkpoint for session persistence
   - SummarizationMiddleware for context window optimization
   - Thread-based conversation continuity

### 5. **Sustainable Filtering**
   - Prioritizes brands with high sustainability scores (3-5 range)
   - Displays sustainability notes for each brand
   - Color-coded badges (Great/Good/Avoid)

### 6. **Wardrobe-Aware Recommendations**
   - Analyzes user's existing items
   - Identifies style and material compatibility
   - Suggests items that complement current wardrobe

### 7. **Interactive Web Interface**
   - Clean, intuitive Streamlit UI
   - Sidebar with wardrobe and brand information
   - Quick suggestion buttons for easy exploration
   - Detailed recommendation boxes with styling

---

## 🎮 Usage

### Basic Usage

1. **Launch the application:**
   ```bash
   streamlit run streamlit_app.py
   ```

2. **Enter a product query:**
   - Type in a product name or description
   - Example: "Black Polyester Blazer" or "Summer Cotton Dress"

3. **View recommendations:**
   - Click "Find Sustainable Alternatives"
   - Read personalized recommendations with prices
   - Explore brand details in the sidebar

### Example Queries

- "Fast-Fashion Blue Skinny Jeans" → Find sustainable denim alternatives
- "Synthetic Athletic Leggings" → Discover eco-friendly activewear
- "Polyester Evening Gown" → Browse sustainable formal wear
- "Cheap T-Shirt Bundle" → Explore ethical, quality alternatives

### Navigation Features

- **Sidebar Wardrobe**: Review your current items and their properties
- **Brand Directory**: Browse all available brands and their sustainability scores
- **Quick Suggestions**: Use pre-populated buttons for instant searches
- **Information Sections**: Learn about the app's technology and sustainability scoring

---

## 📈 Performance Considerations

- **Knowledge Graph**: NetworkX handles efficient graph traversal for relationship queries
- **Vector Search**: ChromaDB's approximate nearest neighbor search for fast semantic retrieval
- **LLM Calls**: Batched embedding generations to minimize API costs
- **Caching**: Streamlit's `@st.cache_resource` and `@st.cache_data` for performance optimization
- **Context Management**: SummarizationMiddleware prevents token limit issues in long conversations

---

import streamlit as st
import json
from dotenv import load_dotenv
from fashion_finder import SustainableFashionFinder

load_dotenv()

# Set page configuration
st.set_page_config(
    page_title="Sustainable Fashion Finder",
    page_icon="👗",
    layout="wide",
    initial_sidebar_state="expanded"
)

user_wardrobe_filepath = "data/user_wardrobe.json"
fashion_brands_filepath = "data/fashion_brands.json"
brand_filepath = "data/brands.json"


@st.cache_resource
def get_finder():
    finder = SustainableFashionFinder(brand_filepath, fashion_brands_filepath, user_wardrobe_filepath)
    return finder

@st.cache_data
def load_wardrobe_data():
    with open(user_wardrobe_filepath, "r") as f:
        return json.load(f)

@st.cache_data
def load_brands_data():
    with open(brand_filepath, "r") as f:
        return json.load(f)

@st.cache_data
def load_products_data():
    with open(fashion_brands_filepath, "r") as f:
        return json.load(f)

finder = get_finder()
wardrobe_data = load_wardrobe_data()
brands_data = load_brands_data()
products_data = load_products_data()

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        color: #2ecc71;
        font-weight: bold;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #34495e;
        text-align: center;
        margin-bottom: 2rem;
    }
    .recommendation-box {
        background-color: #ecf0f1;
        padding: 1.5rem;
        border-radius: 0.5rem;
        border-left: 4px solid #2ecc71;
        margin-bottom: 1rem;
    }
    .wardrobe-item {
        background-color: #f0f8ff;
        padding: 0.75rem;
        border-radius: 0.4rem;
        margin-bottom: 0.5rem;
        border-left: 3px solid #3498db;
    }
    .wardrobe-title {
        font-weight: bold;
        color: #2c3e50;
    }
    .wardrobe-detail {
        font-size: 0.85rem;
        color: #555;
    }
    .sustainability-badge {
        display: inline-block;
        padding: 0.3rem 0.6rem;
        border-radius: 0.3rem;
        font-size: 0.8rem;
        font-weight: bold;
        margin-top: 0.3rem;
    }
    .sustainability-great {
        background-color: #d4edda;
        color: #155724;
    }
    .sustainability-good {
        background-color: #fff3cd;
        color: #856404;
    }
    .sustainability-avoid {
        background-color: #f8d7da;
        color: #721c24;
    }
    </style>
""", unsafe_allow_html=True)

# Main page header
st.markdown('<div class="main-header">👗 Sustainable Fashion Finder</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Discover eco-friendly fashion that matches your style</div>', unsafe_allow_html=True)

# Sidebar for navigation and settings
with st.sidebar:
    # Display current wardrobe
    st.subheader("👜 Your Current Wardrobe")
    st.write(f"You have **{len(wardrobe_data)}** items in your wardrobe:")
    
    for item in wardrobe_data:
        with st.container():
            st.markdown(f"""
            <div class="wardrobe-item">
                <div class="wardrobe-title">{item['display_name']}</div>
                <div class="wardrobe-detail">
                    <strong>Category:</strong> {item['category']}<br>
                    <strong>Color:</strong> {item['color']}<br>
                    <strong>Material:</strong> {item['material']}<br>
                    <strong>Style:</strong> {', '.join(item['style_tags'])}
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    st.divider()
    
    # Display available brands
    st.subheader("🏢 Available Brands")
    for brand in brands_data:
        if brand['sustainability_score'] >= 4:
            badge_class = "sustainability-great"
        elif brand['sustainability_score'] >= 3:
            badge_class = "sustainability-good"
        else:
            badge_class = "sustainability-avoid"
        
        st.markdown(f"""
        <div>
            <strong>{brand['brand_name']}</strong><br>
            <span class="sustainability-badge {badge_class}">Score: {brand['sustainability_score']}/5</span><br>
            <small>{brand['sustainability_notes']}</small>
        </div>
        """, unsafe_allow_html=True)
        st.divider()

# Main content area
st.subheader("🛍️ Find Sustainable Alternatives")

col1, col2 = st.columns([2, 1])

with col1:
    st.write("**Enter a product you're considering purchasing:**")
    custom_product = st.text_input(
        "Product name:",
        placeholder="e.g., Black Polyester Blazer or Fast-Fashion Blue Skinny Jeans",
        help="Enter a product name to search for sustainable alternatives",
        label_visibility="collapsed"
    )

with col2:
    st.write("**Quick suggestions:**")
    if st.button("🔥 Sharp Black Polyester Blazer", use_container_width=True):
        custom_product = "Sharp Black Polyester Blazer"
    if st.button("👖 Fast-Fashion Blue Skinny Jeans", use_container_width=True):
        custom_product = "Fast-Fashion Blue Skinny Jeans"

# Determine which product to use
query_product = custom_product

# Generate recommendations
st.divider()

if st.button("🔍 Find Sustainable Alternatives", use_container_width=True, key="main_button"):
    if not query_product:
        st.warning("⚠️ Please enter a product name to search for alternatives.")
    else:
        with st.spinner("🔄 Generating personalized recommendations..."):
            try:
                recommendation = finder.query(
                    query_product,
                    config={"configurable": {"thread_id": "session_2"}}
                    )
                
                st.success("✅ Recommendations generated successfully!")
                
                st.markdown('<div class="recommendation-box">', unsafe_allow_html=True)
                st.markdown(recommendation)
                st.markdown('</div>', unsafe_allow_html=True)
                
            except Exception as e:
                st.error(f"❌ Error generating recommendations: {str(e)}")

# Information section
st.divider()

col1, col2 = st.columns(2)

with col1:
    with st.expander("ℹ️ About This Application"):
        st.write("""
        This application uses a **Knowledge Graph** combined with **Retrieval-Augmented Generation (RAG)** 
        to recommend sustainable fashion alternatives.
        
        **How it works:**
        1. You enter a product you're considering purchasing.
        2. The system searches for similar items from sustainable brands using semantic search.
        3. It considers your existing wardrobe to suggest items that complement your style.
        4. An AI assistant generates personalized recommendations explaining why the alternatives are better.
        
        **Key Features:**
        - **Knowledge Graph:** Connects products, brands, materials, and styles.
        - **Semantic Search:** Uses embeddings to find relevant alternatives.
        - **Sustainability Filtering:** Prioritizes brands with high sustainability scores.
        - **Wardrobe Compatibility:** Considers your existing items for style recommendations.
        - **AI-Generated Explanations:** Personalized recommendations with detailed reasoning.
        """)

with col2:
    with st.expander("🌱 Sustainability Scores Explained"):
        st.write("""
        **Sustainability Score Breakdown:**
        
        - **5/5 - Great:** Strong environmental policies, uses sustainable materials, transparent practices.
        - **4/5 - Good:** Known for eco-friendly practices, uses recycled or sustainable materials.
        - **3/5 - Fair:** Some sustainable initiatives, mixed material sourcing.
        - **2/5 - Poor:** Limited transparency, primarily uses synthetic materials.
        - **1/5 - Avoid:** Lacks transparency, extensive use of non-sustainable practices.
        
        The system filters recommendations to show only products from brands with your selected minimum score.
        """)

# Footer
st.markdown("---")
st.markdown("""
    <div style="text-align: center; color: #7f8c8d; font-size: 0.9rem;">
    Made with ❤️ for sustainable fashion | Powered by Knowledge Graphs and AI
    </div>
""", unsafe_allow_html=True)

import streamlit as st
import psycopg
import os
import time
from databricks import sdk
from psycopg import sql
from psycopg_pool import ConnectionPool

# Page configuration
st.set_page_config(
    page_title="Pokedex",
    page_icon="🔴",
    layout="centered"
)

# Custom CSS for Pokedex aesthetics
st.markdown("""
    <style>
    .main {
        background-color: #f5f5f5;
    }
    .pokedex-title {
        text-align: center;
        color: #cc0000;
        font-size: 3em;
        font-weight: bold;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        margin-bottom: 20px;
    }
    .pokemon-card {
        background: white;
        border: 5px solid #cc0000;
        border-radius: 20px;
        padding: 30px;
        box-shadow: 0 4px 8px rgba(0,0,0,0.2);
        margin: 20px 0;
    }
    .pokemon-name {
        text-align: center;
        color: #333;
        font-size: 2.5em;
        font-weight: bold;
        margin: 10px 0;
        text-transform: capitalize;
    }
    .pokemon-id {
        text-align: center;
        color: #666;
        font-size: 1.2em;
        margin-bottom: 10px;
    }
    .counter {
        text-align: center;
        color: #666;
        font-size: 1.1em;
        margin: 10px 0;
    }
    div[data-testid="stImage"] {
        text-align: center;
        display: flex;
        justify-content: center;
    }
    </style>
""", unsafe_allow_html=True)

# Database connection setup
workspace_client = sdk.WorkspaceClient()
postgres_password = None
last_password_refresh = 0
connection_pool = None

def refresh_oauth_token():
    """Refresh OAuth token if expired."""
    global postgres_password, last_password_refresh
    if postgres_password is None or time.time() - last_password_refresh > 900:
        print("Refreshing PostgreSQL OAuth token")
        try:
            postgres_password = workspace_client.config.oauth_token().access_token
            last_password_refresh = time.time()
        except Exception as e:
            st.error(f"❌ Failed to refresh OAuth token: {str(e)}")
            st.stop()

def get_connection_pool():
    """Get or create the connection pool."""
    global connection_pool
    if connection_pool is None:
        refresh_oauth_token()
        conn_string = (
            f"dbname={os.getenv('PGDATABASE')} "
            f"user={os.getenv('PGUSER')} "
            f"password={postgres_password} "
            f"host={os.getenv('PGHOST')} "
            f"port={os.getenv('PGPORT')} "
            f"sslmode={os.getenv('PGSSLMODE', 'require')} "
            f"application_name={os.getenv('PGAPPNAME')}"
        )
        connection_pool = ConnectionPool(conn_string, min_size=2, max_size=10)
    return connection_pool

def get_connection():
    """Get a connection from the pool."""
    global connection_pool

    # Recreate pool if token expired
    if postgres_password is None or time.time() - last_password_refresh > 900:
        if connection_pool:
            connection_pool.close()
            connection_pool = None

    return get_connection_pool().connection()

@st.cache_data(ttl=300)
def get_total_pokemon_count():
    """Get total count of Pokemon in the database"""
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute('SELECT COUNT(*) FROM sergiu_pokemon')
                count = cur.fetchone()[0]
                return count
    except Exception as e:
        st.error(f"❌ Failed to get Pokemon count: {str(e)}")
        st.stop()

def get_pokemon_by_index(index):
    """Get Pokemon data by index (0-based)"""
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                # Query for Pokemon at the given index (ordered by id)
                query = '''
                    SELECT id, "Name", "sprites.front_default"
                    FROM sergiu_pokemon
                    ORDER BY id
                    LIMIT 1 OFFSET %s
                '''
                cur.execute(query, (index,))
                result = cur.fetchone()

                if result is None:
                    st.error("⚠️ Pokemon not found at this index.")
                    st.stop()

                return {
                    'id': result[0],
                    'Name': result[1],
                    'sprites.front_default': result[2]
                }
    except Exception as e:
        st.error(f"❌ Failed to load Pokemon data: {str(e)}")
        st.stop()

def main():
    # Title
    st.markdown('<h1 class="pokedex-title">🔴⚪ Pokedex</h1>', unsafe_allow_html=True)

    # Get total Pokemon count
    total_pokemon = get_total_pokemon_count()

    # Initialize session state for current Pokemon index
    if 'pokemon_index' not in st.session_state:
        st.session_state.pokemon_index = 0

    # Navigation controls
    col1, col2, col3 = st.columns([1, 2, 1])

    with col1:
        if st.button("⬅️ Previous", use_container_width=True):
            st.session_state.pokemon_index = (st.session_state.pokemon_index - 1) % total_pokemon
            st.rerun()

    with col2:
        st.markdown(
            f'<p class="counter">Pokemon {st.session_state.pokemon_index + 1} of {total_pokemon}</p>',
            unsafe_allow_html=True
        )

    with col3:
        if st.button("Next ➡️", use_container_width=True):
            st.session_state.pokemon_index = (st.session_state.pokemon_index + 1) % total_pokemon
            st.rerun()

    # Get current Pokemon from database
    current_pokemon = get_pokemon_by_index(st.session_state.pokemon_index)
    pokemon_id = current_pokemon['id']
    pokemon_name = current_pokemon['Name']
    sprite_url = current_pokemon['sprites.front_default']

    # Display Pokemon card
    st.markdown('<div class="pokemon-card">', unsafe_allow_html=True)

    # Pokemon ID
    st.markdown(f'<p class="pokemon-id">#{pokemon_id:03d}</p>', unsafe_allow_html=True)

    # Pokemon Name
    st.markdown(f'<h2 class="pokemon-name">{pokemon_name}</h2>', unsafe_allow_html=True)

    # Pokemon Sprite
    if sprite_url:
        try:
            st.image(sprite_url, width=300)
        except Exception as e:
            st.warning("⚠️ Could not load Pokemon image")
            st.write(f"Image URL: {sprite_url}")
    else:
        st.warning("⚠️ No image available for this Pokemon")

    st.markdown('</div>', unsafe_allow_html=True)

    # Add keyboard navigation hint
    st.markdown("---")
    st.markdown(
        '<p style="text-align: center; color: #999; font-size: 0.9em;">💡 Use the arrow buttons to navigate between Pokemon</p>',
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()

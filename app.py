import streamlit as st
import psycopg2
import pandas as pd
import os
import uuid
import time
from sqlalchemy import create_engine, text, event
from databricks.sdk import WorkspaceClient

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

@st.cache_resource
def get_database_connection():
    """Create and cache Lakebase database connection with OAuth token rotation"""
    try:
        # Get Lakebase instance configuration from environment
        instance_name = os.getenv('LAKEBASE_INSTANCE_NAME')
        username = os.getenv('LAKEBASE_USERNAME')

        # Validate environment variables
        if not all([instance_name, username]):
            st.error("⚠️ Lakebase credentials not properly configured. Please set LAKEBASE_INSTANCE_NAME and LAKEBASE_USERNAME environment variables.")
            st.stop()

        # Initialize Databricks Workspace Client
        w = WorkspaceClient()

        # Get instance details
        instance = w.database.get_database_instance(name=instance_name)
        host = instance.read_write_dns
        port = 5432
        database = "databricks_postgres"

        # Create SQLAlchemy engine with OAuth token rotation
        connection_pool = create_engine(
            f"postgresql+psycopg2://{username}:@{host}:{port}/{database}"
        )

        # Global variables for token rotation
        postgres_password = None
        last_password_refresh = time.time()

        @event.listens_for(connection_pool, "do_connect")
        def provide_token(dialect, conn_rec, cargs, cparams):
            nonlocal postgres_password, last_password_refresh
            # Refresh token if it's None or older than 15 minutes (900 seconds)
            if postgres_password is None or time.time() - last_password_refresh > 900:
                print("🔄 Refreshing Lakebase OAuth token")
                cred = w.database.generate_database_credential(
                    request_id=str(uuid.uuid4()),
                    instance_names=[instance_name]
                )
                postgres_password = cred.token
                last_password_refresh = time.time()
            cparams["password"] = postgres_password

        return connection_pool
    except Exception as e:
        st.error(f"❌ Failed to connect to Lakebase: {str(e)}")
        st.stop()

@st.cache_data
def load_pokemon_data():
    """Load Pokemon data from database and cache it"""
    try:
        engine = get_database_connection()

        # Query the sergiu_pokemon table
        query = '''
            SELECT id, "Name", "sprites.front_default"
            FROM sergiu_pokemon
            ORDER BY id
        '''

        df = pd.read_sql(query, engine)

        if df.empty:
            st.error("⚠️ No Pokemon data found in the database.")
            st.stop()

        return df
    except Exception as e:
        st.error(f"❌ Failed to load Pokemon data: {str(e)}")
        st.stop()

def main():
    # Title
    st.markdown('<h1 class="pokedex-title">🔴⚪ Pokedex</h1>', unsafe_allow_html=True)

    # Load Pokemon data
    pokemon_df = load_pokemon_data()
    total_pokemon = len(pokemon_df)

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

    # Get current Pokemon
    current_pokemon = pokemon_df.iloc[st.session_state.pokemon_index]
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
    if pd.notna(sprite_url) and sprite_url:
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

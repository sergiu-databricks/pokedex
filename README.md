# 🔴 Pokedex - Streamlit App

A beautiful Pokedex application built with Streamlit that connects to a Lakebase (managed Postgres) database in Databricks. Browse through Pokemon with arrow navigation and view their sprites!

## Features

- 🎮 Browse Pokemon with arrow navigation
- 🖼️ Display Pokemon sprites from the database
- 🎨 Pokedex-themed UI with red and white aesthetics
- 💾 Cached database connection for optimal performance
- 🔄 Wraparound navigation (first ↔️ last Pokemon)

## Prerequisites

- Python 3.8 or higher
- Access to Databricks Lakebase database with `sergiu_pokemon` table
- Database credentials (host, port, name, user, password)

## Local Setup

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd pokedex
```

### 2. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set Environment Variables

Create a `.env` file in the project root (or set environment variables):

```bash
export DB_HOST="your-databricks-host"
export DB_PORT="5432"
export DB_NAME="your-database-name"
export DB_USER="your-username"
export DB_PASSWORD="your-password"
```

Or on Windows:
```cmd
set DB_HOST=your-databricks-host
set DB_PORT=5432
set DB_NAME=your-database-name
set DB_USER=your-username
set DB_PASSWORD=your-password
```

### 5. Run the Application

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## Database Schema

The app expects a `sergiu_pokemon` table with the following columns:

- `id` (integer): Pokemon ID number
- `Name` (text): Pokemon name
- `sprites.front_default` (text): URL to the Pokemon's front sprite image

Example query:
```sql
SELECT id, "Name", "sprites.front_default"
FROM sergiu_pokemon
ORDER BY id
```

## Deploying to Databricks Apps

### 1. Push Code to Git Repository

Ensure all files are committed:
```bash
git add .
git commit -m "Initial Pokedex app"
git push origin main
```

### 2. Configure Databricks App

1. Navigate to your Databricks workspace
2. Go to **Apps** section
3. Click **Create App**
4. Select **Streamlit** as the app type
5. Connect to your Git repository
6. Set the entry point to `app.py`

### 3. Configure Environment Variables

In the Databricks App settings, add the following environment variables using Databricks secrets:

- `DB_HOST`
- `DB_PORT`
- `DB_NAME`
- `DB_USER`
- `DB_PASSWORD`

### 4. Deploy

Click **Deploy** and wait for the app to start. The app will be accessible via the Databricks Apps URL.

## Usage

- **Navigate**: Use the "⬅️ Previous" and "Next ➡️" buttons to browse Pokemon
- **View Details**: Each Pokemon displays its ID number, name, and sprite
- **Counter**: See your current position (e.g., "Pokemon 5 of 151")
- **Wraparound**: Navigation wraps from the last to the first Pokemon and vice versa

## Troubleshooting

### Database Connection Errors

- Verify all environment variables are set correctly
- Check database credentials and network access
- Ensure the Lakebase database is running and accessible

### Missing Images

- Verify the `sprites.front_default` column contains valid URLs
- Check that the URLs are accessible (GitHub raw URLs should work)
- Some Pokemon may not have sprite images in the database

### Streamlit Performance

- The app caches database connections and Pokemon data
- If data is stale, restart the app to reload from the database
- Use Streamlit's cache clearing options if needed

## Development

### Project Structure

```
pokedex/
├── app.py                 # Main Streamlit application
├── requirements.txt       # Python dependencies
├── README.md             # This file
└── .gitignore           # Git ignore rules
```

### Adding Features

To add new features:
1. Modify `app.py`
2. Test locally with `streamlit run app.py`
3. Commit and push changes
4. Redeploy to Databricks Apps

## License

This project is for educational and demonstration purposes.

## Credits

- Pokemon data from the PokéAPI
- Built with [Streamlit](https://streamlit.io/)
- Database hosted on Databricks Lakebase

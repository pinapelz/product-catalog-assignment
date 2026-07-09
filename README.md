# Product Catalog Take-Home
This Django app takes the perspective of being sort of like an catalog of items

> I added image thumbnails on the frontend for each item purely for illustrative purposes

# Setup
1. Create a virtual environment and install dependencies (Setup via `pip`, install Python if not done already)

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Run the database migrations and import the sample data
```bash
python manage.py migrate
python manage.py loaddata catalog/fixtures/catalog.json
```

(Optional) Rename `.env.template` to `.env` and configure the parameters as necessary according to the comments, default values are provided otherwise.

(Optional) Create a Superuser to access the admin panel via: `python manage.py createsuperuser`

3. Run Server
```bash
python manage.py runserver
```
**The app will be available on port 8000 by default**


> `uv` pyproject.toml is also provided if you prefer that over pip
> ```bash
> uv sync
> uv run manage.py migrate
> uv run manage.py loaddata catalog/fixtures/catalog.json
> uv run manage.py runserver
> ```

# Unit Test
You can run the Unit Tests via the Django management script

```bash
python manage.py test
```

# General Project Structure
- `catalog`: contains the main app logic and frontend templates/CSS + Unittests
- `config`: Django related settings and configs + routing
- `media`: Image thumbnails (its assumed you proxy this via Nginx on a production setup)
- `manage.py`: Django management script

# Assumptions
- Each item may only belong to a single category
- An item may have multiple tags
- The search by keyword functionality should search both the name of the item and it's description
- Filtering by multiple tags means querying for items that have all the selected tags
- Passing an invalid or non-existant tag/category should return no items on the search result
- Passing an empty string into search field means searching for ALL items (*)

# Use of AI
- AI was used to create the initial CSS styling as well as the initial skeleton of the HTMl page
- AI was used to scaffold the example dataset used in `tests.py` for Unittests

# Other Libraries
- [Tom Select](https://tom-select.js.org/) is used for auto-completing the tags on the frontend
- Pillow for displaying images (as required by Django)
- python-dotenv for loading `.env` file

# Search Query Parameters Reference

| Parameter | Type | Description | Example |
| :--- | :--- | :--- | :--- |
| `q` | String | Case-insensitive keyword search across product names and descriptions. | `?q=gaming` |
| `category` | Integer | ID of the category to filter by. | `?category=1` |
| `tag` | Integer (Multiple) | IDs of the tags to filter by. Multiple tags are combined using `AND` logic. | `?tag=4&tag=5` |
| `page` | Integer | Page number for pagination. | `?page=2`

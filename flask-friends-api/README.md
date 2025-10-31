1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
python app.py
```

3. Test the API:
```bash
python test_api.py
```

The API will be available at `http://localhost:5000`

## API Endpoints

### 1. List All Characters (with Pagination)
```bash
GET /characters?page=1&per_page=10
```

### 2. Search Characters
```bash
GET /characters/search?first_name=Phoebe
GET /characters/search?last_name=Geller
```

### 3. Get Single Character
```bash
GET /characters/1
```

### 4. Create Character
```bash
POST /characters
Content-Type: application/json

{
  "first_name": "Gunther",
  "last_name": "Central-Perk"
}
```

### 5. Update Character
```bash
PUT /characters/1
Content-Type: application/json

{
  "first_name": "Ross",
  "last_name": "Updated"
}
```

### 6. Delete Character
```bash
DELETE /characters/1
```

## Testing with cURL

```bash
# List characters
curl http://localhost:5000/characters?page=1&per_page=5

# Search
curl "http://localhost:5000/characters/search?first_name=Phoebe"

# Create
curl -X POST http://localhost:5000/characters \
  -H "Content-Type: application/json" \
  -d '{"first_name":"Gunther","last_name":"Central-Perk"}'

# Update
curl -X PUT http://localhost:5000/characters/1 \
  -H "Content-Type: application/json" \
  -d '{"first_name":"Ross","last_name":"Updated"}'

# Delete
curl -X DELETE http://localhost:5000/characters/1
```


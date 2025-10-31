from flask import Flask, request, jsonify
import pandas as pd
import os
import logging
from datetime import datetime
from functools import wraps

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Configuration
CSV_FILE = 'friends_data.csv'
BACKUP_DIR = 'backups'

# Create backup directory if it doesn't exist
os.makedirs(BACKUP_DIR, exist_ok=True)


def error_handler(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            return f(*args, **kwargs)
        except FileNotFoundError as e:
            logger.error(f"File not found: {str(e)}")
            return jsonify({'error': 'CSV file not found'}), 404
        except ValueError as e:
            logger.error(f"Value error: {str(e)}")
            return jsonify({'error': str(e)}), 400
        except Exception as e:
            logger.error(f"Unexpected error: {str(e)}")
            return jsonify({'error': 'Internal server error'}), 500
    return decorated_function


def read_csv_safe():
    """Safely read CSV file with error handling"""
    try:
        if not os.path.exists(CSV_FILE):
            logger.error(f"CSV file not found: {CSV_FILE}")
            raise FileNotFoundError(f"CSV file not found: {CSV_FILE}")
        
        df = pd.read_csv(CSV_FILE)
        logger.info(f"Successfully read CSV with {len(df)} records")
        return df
    except Exception as e:
        logger.error(f"Error reading CSV: {str(e)}")
        raise


def write_csv_safe(df):
    """Safely write CSV with backup"""
    try:
        # Create backup before writing
        if os.path.exists(CSV_FILE):
            backup_name = f"{BACKUP_DIR}/friends_data_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            pd.read_csv(CSV_FILE).to_csv(backup_name, index=False)
            logger.info(f"Backup created: {backup_name}")
        
        # Write new data
        df.to_csv(CSV_FILE, index=False)
        logger.info(f"CSV updated successfully with {len(df)} records")
        return True
    except Exception as e:
        logger.error(f"Error writing CSV: {str(e)}")
        raise


@app.route('/')
def home():
    """API documentation endpoint"""
    return jsonify({
        'message': 'Friends Dataset REST API',
        'endpoints': {
            'GET /characters': 'List all characters with pagination',
            'GET /characters/search': 'Search by first_name or last_name',
            'GET /characters/<id>': 'Get character by ID',
            'POST /characters': 'Create new character',
            'PUT /characters/<id>': 'Update character by ID',
            'DELETE /characters/<id>': 'Delete character by ID'
        }
    }), 200


@app.route('/characters', methods=['GET'])
@error_handler
def get_characters():
    """
    Get all characters with pagination
    Query params: page (default=1), per_page (default=10)
    """
    df = read_csv_safe()
    
    # Get pagination parameters
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    # Validate parameters
    if page < 1:
        logger.warning(f"Invalid page number: {page}")
        return jsonify({'error': 'Page must be >= 1'}), 400
    
    if per_page < 1 or per_page > 100:
        logger.warning(f"Invalid per_page: {per_page}")
        return jsonify({'error': 'per_page must be between 1 and 100'}), 400
    
    # Calculate pagination
    total_records = len(df)
    total_pages = (total_records + per_page - 1) // per_page
    start_idx = (page - 1) * per_page
    end_idx = start_idx + per_page
    
    # Get paginated data
    paginated_df = df.iloc[start_idx:end_idx]
    
    logger.info(f"Fetched page {page} with {len(paginated_df)} records")
    
    return jsonify({
        'data': paginated_df.to_dict('records'),
        'meta': {
            'page': page,
            'per_page': per_page,
            'total_records': total_records,
            'total_pages': total_pages,
            'has_next': page < total_pages,
            'has_prev': page > 1
        }
    }), 200


@app.route('/characters/search', methods=['GET'])
@error_handler
def search_characters():
    """
    Search characters by first_name or last_name
    Query params: first_name, last_name
    """
    df = read_csv_safe()
    
    first_name = request.args.get('first_name', '').strip()
    last_name = request.args.get('last_name', '').strip()
    
    if not first_name and not last_name:
        logger.warning("Search called without parameters")
        return jsonify({'error': 'Please provide first_name or last_name'}), 400
    
    # Perform case-insensitive search
    mask = pd.Series([False] * len(df))
    
    if first_name:
        mask |= df['first_name'].str.lower().str.contains(first_name.lower(), na=False)
    
    if last_name:
        mask |= df['last_name'].str.lower().str.contains(last_name.lower(), na=False)
    
    results = df[mask]
    
    logger.info(f"Search found {len(results)} results for first_name='{first_name}', last_name='{last_name}'")
    
    return jsonify({
        'data': results.to_dict('records'),
        'meta': {
            'count': len(results),
            'search_params': {
                'first_name': first_name or None,
                'last_name': last_name or None
            }
        }
    }), 200


@app.route('/characters/<int:char_id>', methods=['GET'])
@error_handler
def get_character(char_id):
    """Get a single character by ID"""
    df = read_csv_safe()
    
    character = df[df['id'] == char_id]
    
    if character.empty:
        logger.warning(f"Character not found: {char_id}")
        return jsonify({'error': f'Character with id {char_id} not found'}), 404
    
    logger.info(f"Fetched character: {char_id}")
    return jsonify({'data': character.to_dict('records')[0]}), 200


@app.route('/characters', methods=['POST'])
@error_handler
def create_character():
    """Create a new character"""
    df = read_csv_safe()
    
    data = request.get_json()
    
    if not data:
        logger.warning("POST request with no data")
        return jsonify({'error': 'No data provided'}), 400
    
    # Validate required fields
    required_fields = ['first_name', 'last_name']
    for field in required_fields:
        if field not in data:
            logger.warning(f"Missing required field: {field}")
            return jsonify({'error': f'Missing required field: {field}'}), 400
    
    # Generate new ID
    new_id = df['id'].max() + 1 if not df.empty else 1
    data['id'] = new_id
    
    # Add new record
    new_df = pd.concat([df, pd.DataFrame([data])], ignore_index=True)
    write_csv_safe(new_df)
    
    logger.info(f"Created new character with id: {new_id}")
    return jsonify({'message': 'Character created', 'data': data}), 201


@app.route('/characters/<int:char_id>', methods=['PUT'])
@error_handler
def update_character(char_id):
    """Update a character by ID"""
    df = read_csv_safe()
    
    data = request.get_json()
    
    if not data:
        logger.warning("PUT request with no data")
        return jsonify({'error': 'No data provided'}), 400
    
    # Check if character exists
    if char_id not in df['id'].values:
        logger.warning(f"Character not found for update: {char_id}")
        return jsonify({'error': f'Character with id {char_id} not found'}), 404
    
    # Update character
    idx = df[df['id'] == char_id].index[0]
    
    for key, value in data.items():
        if key in df.columns and key != 'id':
            df.at[idx, key] = value
    
    write_csv_safe(df)
    
    updated_character = df.iloc[idx].to_dict()
    logger.info(f"Updated character: {char_id}")
    
    return jsonify({
        'message': 'Character updated successfully',
        'data': updated_character
    }), 200


@app.route('/characters/<int:char_id>', methods=['DELETE'])
@error_handler
def delete_character(char_id):
    """Delete a character by ID"""
    df = read_csv_safe()
    
    # Check if character exists
    if char_id not in df['id'].values:
        logger.warning(f"Character not found for deletion: {char_id}")
        return jsonify({'error': f'Character with id {char_id} not found'}), 404
    
    # Delete character
    deleted_character = df[df['id'] == char_id].to_dict('records')[0]
    df = df[df['id'] != char_id]
    
    write_csv_safe(df)
    
    logger.info(f"Deleted character: {char_id}")
    
    return jsonify({
        'message': 'Character deleted successfully',
        'data': deleted_character
    }), 200


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    logger.error(f"Internal server error: {str(error)}")
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    logger.info("Starting Flask application...")
    app.run(debug=True, host='0.0.0.0', port=5000)

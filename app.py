import os
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from models import db, FileMetadata
from werkzeug.utils import secure_filename
from datetime import datetime

app = Flask(__name__)
CORS(app)

# Configuration
UPLOAD_FOLDER = 'uploads'
BASED_DIR = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(BASED_DIR, 'metadata.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = os.path.join(BASED_DIR, UPLOAD_FOLDER)

# Ensure upload directory exists
if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

db.init_app(app)

# Create tables
with app.app_context():
    db.create_all()

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy", "timestamp": datetime.utcnow().isoformat()}), 200

@app.route('/api/files', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400

    filename = secure_filename(file.filename)
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    
    # Save file
    file.save(file_path)
    
    # Get metadata
    file_size = os.path.getsize(file_path)
    content_type = file.content_type
    
    # Store in database
    metadata = FileMetadata(
        filename=filename,
        size=file_size,
        file_path=file_path,
        content_type=content_type
    )
    
    db.session.add(metadata)
    db.session.commit()

    return jsonify({
        "message": "File uploaded and metadata stored successfully",
        "metadata": metadata.to_dict()
    }), 201

@app.route('/api/metadata', methods=['GET'])
def get_all_metadata():
    files = FileMetadata.query.all()
    return jsonify([f.to_dict() for f in files]), 200

@app.route('/api/metadata/<int:file_id>', methods=['GET'])
def get_metadata(file_id):
    metadata = FileMetadata.query.get_or_404(file_id)
    return jsonify(metadata.to_dict()), 200

@app.route('/api/metadata/<int:file_id>', methods=['DELETE'])
def delete_file(file_id):
    metadata = FileMetadata.query.get_or_404(file_id)
    
    # Delete actual file
    if os.path.exists(metadata.file_path):
        os.remove(metadata.file_path)
    
    db.session.delete(metadata)
    db.session.commit()
    
    return jsonify({"message": f"File and metadata for ID {file_id} deleted successfully"}), 200

if __name__ == '__main__':
    app.run(debug=True, port=5000)

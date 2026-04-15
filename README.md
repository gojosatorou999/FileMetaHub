# FileMetaHub API 🚀

A robust Flask-based REST API for managing file uploads and storing rich metadata. This service automatically extracts and persists file attributes such as size, timestamps, and MIME types into a SQLite database.

## ✨ Features

- **Metadata Extraction**: Automatically captures filename, size (bytes), and timestamps.
- **Persistent Storage**: Uses SQLAlchemy with SQLite for reliable data management.
- **RESTful Endpoints**: Clean API design for uploading, retrieving, and deleting file metadata.
- **Secure File Handling**: Uses `werkzeug` for safe filename handling.

## 🛠️ Technology Stack

- **Backend**: Flask
- **Database**: SQLite via Flask-SQLAlchemy
- **Tools**: Werkzeug, Flask-CORS

## 📋 API Reference

### Health Check
- **GET** `/api/health`: Verify the service status.

### File & Metadata Management
- **POST** `/api/files`: Upload a file and store its metadata.
  - *Payload*: `multipart/form-data` with key `file`.
- **GET** `/api/metadata`: Retrieve metadata for all uploaded files.
- **GET** `/api/metadata/<id>`: Get detailed metadata for a specific file.
- **DELETE** `/api/metadata/<id>`: Remove a file and its associated metadata.

## ⚙️ Metadata Handling Logic

When a file is uploaded via the `/api/files` endpoint:
1. **Validation**: The API checks for the presence of a file part and a valid filename.
2. **Security**: The filename is passed through `secure_filename()` to prevent directory traversal attacks.
3. **Storage**: The file is saved to a local `uploads/` directory.
4. **Extraction**:
   - `os.path.getsize()` is used to determine the exact size in bytes.
   - `datetime.utcnow()` captures the upload timestamp.
   - File extension and content type are extracted from the request object.
5. **Persistence**: The metadata is committed to the SQLite database, mapping the file on disk to its record in the DB.

## 🚀 Getting Started

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Application**:
   ```bash
   python app.py
   ```

## 🔒 Security Note
This API is configured for local development. For production, ensure you use a dedicated WSGI server (like Gunicorn) and configure secure storage (like AWS S3) for the actual file contents.

from flask import Flask, request, jsonify, redirect
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv
import secrets
from models import Base, URL
import os
from flask_migrate import Migrate
from functools import wraps



load_dotenv()
migrate = Migrate()
db = SQLAlchemy(model_class=Base)

def create_app():
    app = Flask(__name__)

    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    db_url = os.getenv('DATABASE_URL') 
    if db_url.startswith("postgres://"):
        db_url = db_url.replace("postgres://", "postgresql://", 1)
    app.config['SQLALCHEMY_DATABASE_URI'] = db_url
    
    db.init_app(app)
    migrate.init_app(app, db)

    return app


app = create_app()

def secure_route(f):
    """Decorator to secure routes with token-based authentication."""
    @wraps(f)
    def wrapper(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token or token != f"Bearer {os.getenv('SECRET_KEY')}":
            return jsonify({'error': 'Unauthorized'}), 401
        return f(*args, **kwargs)
    return wrapper

@app.route("/api/shorten", methods=["POST"])
@secure_route

def shorten():
    """Endpoint to shorten a URL."""
    url = request.get_json().get('URL')
    if not url:
        return jsonify({'error': 'URL is required'}), 400
    samad = secrets.token_urlsafe(6)
    existing = db.session.scalar(db.select(URL).filter_by(short_url=samad))

    if existing:
        return jsonify({'error': 'Short URL already exists for this URL, please try again'}), 500
    new_url = URL(original_url=url, short_url=samad)
    db.session.add(new_url)
    db.session.commit()
    return jsonify({'short_url': samad}), 200



@app.route("/<short_url>", methods=["GET"])

def redirect_short_url(short_url):
    """Endpoint to redirect to the original URL."""
    url_entry = db.session.scalar(db.select(URL).filter_by(short_url=short_url))
    if url_entry:
        url_entry.views += 1
        db.session.commit()
        target_url = url_entry.original_url
        if not target_url.startswith(('http://', 'https://')):
            target_url = 'https://' + target_url
        return redirect(target_url)
    return jsonify({'error': 'Short URL not found'}), 404

@app.route("/api/stats/<short_url>", methods=["GET"])
@secure_route

def get_stats(short_url):
    """Endpoint to get statistics for a short URL."""
    url_entry = db.session.scalar(db.select(URL).filter_by(short_url=short_url))
    if url_entry:
        return jsonify({
            'short_url': url_entry.short_url,
            'original_url': url_entry.original_url,
            'created_at': url_entry.created_at,
            'views': url_entry.views
        }), 200
    return jsonify({'error': 'Short URL not found'}), 404

@app.route("/api/delete/<short_url>", methods=["DELETE"])
@secure_route

def delete_url(short_url):
    """Endpoint to delete a short URL."""
    url_entry = db.session.scalar(db.select(URL).filter_by(short_url=short_url))
    if url_entry:
        db.session.delete(url_entry)
        db.session.commit()
        return jsonify({'message': 'Short URL deleted successfully'}), 200
    return jsonify({'error': 'Short URL not found'}), 404

@app.route("/api/urls", methods=["GET"])
@secure_route

def get_all_urls():
    """Endpoint to get all URLs."""
    urls = db.session.scalars(db.select(URL)).all()
    return jsonify([{
        'short_url': url.short_url,
        'original_url': url.original_url,
        'created_at': url.created_at,
        'views': url.views
    } for url in urls]), 200
if __name__ == "__main__":
    app.run(debug=True)
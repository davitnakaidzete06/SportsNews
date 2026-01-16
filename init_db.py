import os
from werkzeug.security import generate_password_hash
from ext import db
from models import User
from app import app # <--- Import 'app' directly

def init_db():
    with app.app_context():
        if not os.path.exists('instance'):
            try:
                os.makedirs('instance')
            except OSError:
                pass
        
        db.create_all()
        
        if not User.query.filter_by(username='admin').first():
            hashed_pw = generate_password_hash('admin123', method='pbkdf2:sha256')
            admin = User(username='admin', password=hashed_pw, is_admin=True)
            db.session.add(admin)
            db.session.commit()
            print("Admin created.")
        else:
            print("Admin already exists.")

if __name__ == '__main__':
    init_db()
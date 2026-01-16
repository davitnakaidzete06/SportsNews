from flask import Flask
from ext import db

app = Flask(__name__)
app.config['SECRET_KEY'] = 'Aw@#k-p9!zX8$Lq'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

from routes import *
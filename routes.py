from functools import wraps
from flask import render_template, request, redirect, url_for, flash, session, abort
from werkzeug.security import generate_password_hash, check_password_hash
from app import app  # <--- Import the 'app' variable directly
from ext import db
from models import User, News
from forms import LoginForm, SignupForm, NewsForm

# --- Decorators ---
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in first.', 'error')
            return redirect(url_for('auth'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or not session.get('is_admin'):
            flash('Admins only.', 'error')
            return redirect(url_for('home'))
        return f(*args, **kwargs)
    return decorated_function

# --- Routes using @app.route ---
@app.route('/')
def home():
    return render_template('home.html')

@app.route('/news')
def news():
    posts = News.query.order_by(News.created_at.desc()).all()
    formatted_posts = [{
        'id': p.id, 
        'title': p.title, 
        'content': p.content, 
        'date': p.created_at.strftime('%Y-%m-%d')
    } for p in posts]
    return render_template('news.html', posts=formatted_posts)

@app.route('/news/<int:post_id>')
def view_post(post_id):
    p = News.query.get_or_404(post_id)
    formatted_post = {
        'title': p.title,
        'content': p.content,
        'date': p.created_at.strftime('%Y-%m-%d')
    }
    return render_template('post.html', post=formatted_post)

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/auth')
def auth():
    if 'user_id' in session:
        return redirect(url_for('home'))
    
    login_form = LoginForm()
    signup_form = SignupForm()
    return render_template('auth.html', login_form=login_form, signup_form=signup_form)

@app.route('/signup', methods=['POST'])
def signup():
    signup_form = SignupForm()
    login_form = LoginForm() 

    if signup_form.validate_on_submit():
        username = signup_form.username.data
        password = signup_form.password.data
        
        if User.query.filter_by(username=username).first():
            flash('Username already taken.', 'error')
            return render_template('auth.html', login_form=login_form, signup_form=signup_form)
        
        new_user = User(
            username=username, 
            password=generate_password_hash(password, method='pbkdf2:sha256')
        )
        db.session.add(new_user)
        db.session.commit()
        flash('Account created! Please log in.', 'success')
        return redirect(url_for('auth'))
    
    return render_template('auth.html', login_form=login_form, signup_form=signup_form)

@app.route('/login', methods=['POST'])
def login():
    login_form = LoginForm()
    signup_form = SignupForm()

    if login_form.validate_on_submit():
        user = User.query.filter_by(username=login_form.username.data).first()
        if user and check_password_hash(user.password, login_form.password.data):
            session['user_id'] = user.id
            session['username'] = user.username
            session['is_admin'] = user.is_admin
            flash('Logged in successfully.', 'success')
            return redirect(url_for('admin') if user.is_admin else url_for('home'))
        else:
            flash('Invalid username or password.', 'error')

    return render_template('auth.html', login_form=login_form, signup_form=signup_form)

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out.', 'success')
    return redirect(url_for('home'))

@app.route('/admin')
@admin_required
def admin():
    form = NewsForm()
    posts = News.query.order_by(News.created_at.desc()).all()
    return render_template('admin.html', form=form, posts=posts)

@app.route('/admin/create', methods=['POST'])
@admin_required
def create_post():
    form = NewsForm()
    if form.validate_on_submit():
        new_post = News(title=form.title.data, content=form.content.data)
        db.session.add(new_post)
        db.session.commit()
        flash('News post published.', 'success')
        return redirect(url_for('admin'))
    
    posts = News.query.order_by(News.created_at.desc()).all()
    return render_template('admin.html', form=form, posts=posts)

@app.route('/admin/delete/<int:post_id>', methods=['POST'])
@admin_required
def delete_post(post_id):
    post = News.query.get_or_404(post_id)
    db.session.delete(post)
    db.session.commit()
    flash('Post deleted.', 'success')
    return redirect(url_for('admin'))
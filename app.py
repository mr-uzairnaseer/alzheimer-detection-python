import os
from flask import Flask, render_template, request, redirect, url_for, flash, send_file
from werkzeug.utils import secure_filename
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from flask_bcrypt import Bcrypt

from config import Config
from models import db, User, PredictionHistory
from ml_engine import predict, generate_pdf_report

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

with app.app_context():
    db.create_all()
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists.', 'danger')
            return redirect(url_for('register'))
        
        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
        new_user = User(username=username, password=hashed_password)
        db.session.add(new_user)
        db.session.commit()
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/api/register', methods=['POST'])
def api_register():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return {'error': 'Username and password required'}, 400
    
    if User.query.filter_by(username=username).first():
        return {'error': 'Username already exists'}, 400
    
    hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
    new_user = User(username=username, password=hashed_password)
    db.session.add(new_user)
    db.session.commit()
    return {'message': 'Registration successful'}, 201


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        
        if user and bcrypt.check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('dashboard'))
        else:
            flash('Login unsuccessful. Please check username and password', 'danger')
    return render_template('login.html')

@app.route('/api/login', methods=['POST'])
def api_login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    user = User.query.filter_by(username=username).first()
    
    if user and bcrypt.check_password_hash(user.password, password):
        login_user(user)
        return {
            'message': 'Login successful',
            'user': {
                'id': user.id,
                'username': user.username
            }
        }, 200
    else:
        return {'error': 'Invalid username or password'}, 401


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/dashboard', methods=['GET', 'POST'])
@login_required
def dashboard():
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('No file part', 'danger')
            return redirect(request.url)
        
        file = request.files['file']
        if file.filename == '':
            flash('No selected file', 'danger')
            return redirect(request.url)
            
        if file:
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            predicted_class, confidence = predict(filepath)
            
            history = PredictionHistory(
                user_id=current_user.id,
                image_filename=filename,
                predicted_class=predicted_class,
                confidence=confidence
            )
            db.session.add(history)
            db.session.commit()
            
            return redirect(url_for('result', history_id=history.id))
            
    histories = PredictionHistory.query.filter_by(user_id=current_user.id).order_by(PredictionHistory.timestamp.desc()).all()
    return render_template('dashboard.html', histories=histories)

@app.route('/api/upload', methods=['POST'])
@login_required
def api_upload():
    if 'file' not in request.files:
        return {'error': 'No file part'}, 400
    
    file = request.files['file']
    if file.filename == '':
        return {'error': 'No selected file'}, 400
        
    if file:
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        predicted_class, confidence = predict(filepath)
        
        history = PredictionHistory(
            user_id=current_user.id,
            image_filename=filename,
            predicted_class=predicted_class,
            confidence=confidence
        )
        db.session.add(history)
        db.session.commit()
        
        return {
            'id': history.id,
            'predicted_class': predicted_class,
            'confidence': confidence,
            'timestamp': history.timestamp.isoformat()
        }, 201

@app.route('/api/history', methods=['GET'])
@login_required
def api_history():
    histories = PredictionHistory.query.filter_by(user_id=current_user.id).order_by(PredictionHistory.timestamp.desc()).all()
    return [{
        'id': h.id,
        'image_filename': h.image_filename,
        'predicted_class': h.predicted_class,
        'confidence': h.confidence,
        'timestamp': h.timestamp.isoformat()
    } for h in histories], 200


@app.route('/result/<int:history_id>')
@login_required
def result(history_id):
    history = PredictionHistory.query.get_or_404(history_id)
    if history.user_id != current_user.id:
        flash('Unauthorized access', 'danger')
        return redirect(url_for('dashboard'))
    return render_template('result.html', history=history)

@app.route('/download_report/<int:history_id>')
@login_required
def download_report(history_id):
    history = PredictionHistory.query.get_or_404(history_id)
    if history.user_id != current_user.id:
        flash('Unauthorized access', 'danger')
        return redirect(url_for('dashboard'))
        
    image_path = os.path.join(app.config['UPLOAD_FOLDER'], history.image_filename)
    pdf_buffer = generate_pdf_report(history, image_path)
    
    return send_file(
        pdf_buffer,
        as_attachment=True,
        download_name=f'Alzheimer_Report_{history.id}.pdf',
        mimetype='application/pdf'
    )

if __name__ == '__main__':
    app.run(debug=True, port=5000)

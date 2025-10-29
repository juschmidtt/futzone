import os
from flask import Flask, request, jsonify, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(BASE_DIR, 'default.db')

app.config['SQLALCHEMY_BINDS'] = {
    'users': 'sqlite:///' + os.path.join(BASE_DIR, 'futzone.db'),
    'posts': 'sqlite:///' + os.path.join(BASE_DIR, 'posts.db'),
}
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

db = SQLAlchemy(app)

class User(db.Model):
    __bind_key__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    senha_hash = db.Column(db.String(200), nullable=False)
    imagem = db.Column(db.String(300), nullable=True)

    def to_dict(self):
        return {
            "id": self.id,
            "nome": self.nome,
            "email": self.email,
            "imagem": self.imagem,
        }


class Post(db.Model):
    __bind_key__ = 'posts'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, nullable=False)
    texto = db.Column(db.Text, nullable=False)
    imagem = db.Column(db.String(300), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "texto": self.texto,
            "imagem": self.imagem,
            "created_at": self.created_at.isoformat(),
        }


with app.app_context():

    engine_users = db.get_engine(app, bind='users')
    User.metadata.create_all(bind=engine_users)

    engine_posts = db.get_engine(app, bind='posts')
    Post.metadata.create_all(bind=engine_posts)


def save_file(file_storage):
    if not file_storage:
        return None
    filename = secure_filename(file_storage.filename)
    path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file_storage.save(path)
    return f"/uploads/{filename}"


@app.route("/")
def home():
    return jsonify({"msg": "API futzone está funcionando!"})


@app.route("/register", methods=["POST"])
def register():
    nome = request.form.get("nome")
    email = request.form.get("email")
    senha = request.form.get("senha")
    imagem = request.files.get("imagem")

    if not nome or not email or not senha:
        return jsonify({"error": "nome, email e senha são obrigatórios"}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({"error": "email já cadastrado"}), 400

    senha_hash = generate_password_hash(senha)
    imagem_path = save_file(imagem)

    user = User(nome=nome, email=email, senha_hash=senha_hash, imagem=imagem_path)
    db.session.add(user)
    db.session.commit()

    return jsonify({"msg": "Usuário criado com sucesso!", "user": user.to_dict()}), 201


@app.route("/login", methods=["POST"])
def login():
    email = request.form.get("email")
    senha = request.form.get("senha")

    if not email or not senha:
        return jsonify({"error": "email e senha são obrigatórios"}), 400

    user = User.query.filter_by(email=email).first()
    if not user:
        return jsonify({"error": "Usuário não encontrado"}), 404

    if not check_password_hash(user.senha_hash, senha):
        return jsonify({"error": "Senha incorreta"}), 401

    return jsonify({
        "msg": "Login bem-sucedido!",
        "user": user.to_dict()
    }), 200


@app.route("/posts", methods=["POST"])
def create_post():
    user_id = request.form.get("user_id")
    texto = request.form.get("texto")
    imagem = request.files.get("imagem")

    if not user_id or not texto:
        return jsonify({"error": "user_id e texto são obrigatórios"}), 400

    imagem_path = save_file(imagem)
    post = Post(user_id=user_id, texto=texto, imagem=imagem_path)
    db.session.add(post)
    db.session.commit()

    return jsonify({"msg": "Post criado com sucesso!", "post": post.to_dict()}), 201


@app.route("/posts", methods=["GET"])
def list_posts():
    posts = Post.query.order_by(Post.created_at.desc()).all()
    return jsonify([p.to_dict() for p in posts])


@app.route("/uploads/<path:filename>")
def get_image(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)


if __name__ == "__main__":
    app.run(debug=True)

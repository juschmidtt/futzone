Arena API (Flask + SQLite)
=========================

Instruções rápidas para rodar localmente:

1) Navegue até a pasta da API:
   cd arena_api

2) Crie e ative um ambiente virtual (recomendado):
   Windows:
     python -m venv venv
     venv\Scripts\activate
   Mac/Linux:
     python3 -m venv venv
     source venv/bin/activate

3) Instale dependências:
   pip install -r requirements.txt

4) Rode a API:
   python app.py

A API ficará disponível em http://0.0.0.0:5000 (ou http://127.0.0.1:5000).

Endpoints principais:
- GET /users
- POST /users            { name, photoUrl, bio }
- GET /users/<id>
- PUT /users/<id>        { name, photoUrl, bio }
- DELETE /users/<id>

- GET /posts
- POST /posts            { text, imageUrl, userId, userName, userPhotoUrl }
- GET /posts/<id>
- PUT /posts/<id>
- DELETE /posts/<id>

Observações:
- O banco SQLite será criado automaticamente como `arena.db` na mesma pasta.
- Para o Flutter emulador Android use API em http://10.0.2.2:5000
- As imagens são tratadas como URLs. Se quiser upload de imagens, eu implemento depois.

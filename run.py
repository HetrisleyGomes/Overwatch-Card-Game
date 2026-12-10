from server import app, socketio
from routes.main_routes import main
from routes.collection_routes import collection
from routes.store_routes import store
from routes.combate_routes import combate
from routes.public_routes import documents
from routes.login_routes import auth

app.secret_key = "chave_secretissima"
app.register_blueprint(main)
app.register_blueprint(collection)
app.register_blueprint(store)
app.register_blueprint(combate)
app.register_blueprint(documents)
app.register_blueprint(auth)


if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', debug=True, port=5000, allow_unsafe_werkzeug=True)
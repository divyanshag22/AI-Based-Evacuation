from flask import Flask
from routes import setup_routes
from router import EvacuationRouter

app = Flask(__name__)
router = EvacuationRouter()
setup_routes(app, router)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
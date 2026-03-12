from server.app import app
import config

if __name__ == "__main__":
    app.run(host=config.HOST, port=config.PORT, debug=False)

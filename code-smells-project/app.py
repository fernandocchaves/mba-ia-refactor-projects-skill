from src.app import create_app


app = create_app()

if __name__ == "__main__":
    host = app.config["HOST"]
    port = app.config["PORT"]
    print("=" * 50)
    print("SERVIDOR INICIADO")
    print(f"Rodando em http://{host}:{port}")
    print("=" * 50)
    app.run(host=host, port=port, debug=app.config["DEBUG"])

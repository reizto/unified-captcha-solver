from app.config import load_config
import uvicorn
cfg = load_config()
server = cfg.get("server", {})
uvicorn.run("app.main:app", host=server.get("host", "127.0.0.1"), port=int(server.get("port", 8003)), log_level="info")

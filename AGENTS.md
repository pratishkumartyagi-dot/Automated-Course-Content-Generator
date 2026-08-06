# Agent Instructions

## App Start Standing Instruction

This app (Automated Course Content Generator) must always start on **port 3001**, not port 3000, because port 3000 is occupied.

### Start Command
```bash
streamlit run app.py --server.port 3001 --server.address 0.0.0.0
```

### Alternative: Use start.sh
```bash
bash start.sh
```

### Streamlit Config
The `.streamlit/config.toml` is pre-configured with `server.port = 3001` and `server.address = "0.0.0.0"` so `streamlit run app.py` will always use port 3001 by default.
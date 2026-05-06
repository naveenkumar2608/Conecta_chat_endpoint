# =========================================================
# CONECTA ENDPOINT - MAKEFILE
# =========================================================

APP=main:app
HOST=0.0.0.0
PORT=8000

# =========================================================
# RUN APPLICATION
# =========================================================

run:
	uvicorn $(APP) --reload --host $(HOST) --port $(PORT)

prod:
	uvicorn $(APP) --host $(HOST) --port $(PORT)

# =========================================================
# INSTALL DEPENDENCIES
# =========================================================

install:
	pip install -r requirements.txt


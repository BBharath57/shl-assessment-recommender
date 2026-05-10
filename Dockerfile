FROM python:3.11-slim

# =========================
# WORK DIRECTORY
# =========================

WORKDIR /code

# =========================
# SYSTEM DEPENDENCIES
# =========================

RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# =========================
# COPY REQUIREMENTS
# =========================

COPY requirements.txt .

# =========================
# INSTALL PYTHON PACKAGES
# =========================

RUN pip install --no-cache-dir -r requirements.txt

# =========================
# COPY PROJECT FILES
# =========================

COPY . .

# =========================
# EXPOSE PORT
# =========================

EXPOSE 7860

# =========================
# START FASTAPI
# =========================

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "7860"]
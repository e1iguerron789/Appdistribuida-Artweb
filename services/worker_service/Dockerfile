FROM python:3.9
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
# El comando CMD ejecuta el script directamente
CMD ["python", "-u", "main.py"]
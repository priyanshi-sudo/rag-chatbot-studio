FROM python:3.11-slim

WORKDIR /app

# System deps for pypdf/python-docx are pure-python; nothing extra needed.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

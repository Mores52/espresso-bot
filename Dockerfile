FROM python:3.11-slim

# Создаём папку для бота
WORKDIR /app

# Копируем список зависимостей
COPY requirements.txt .

# Ставим библиотеки
RUN pip install --no-cache-dir -r requirements.txt

# Копируем весь проект
COPY . .

# Запускаем бота
CMD ["python", "main.py"]

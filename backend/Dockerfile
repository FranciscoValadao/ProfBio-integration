FROM python:3.12.4-slim

WORKDIR /app

COPY backend/requirements.txt ./

RUN python -m pip install --upgrade pip \
	&& pip install --no-cache-dir -r requirements.txt

COPY backend/ .

EXPOSE 8080

CMD ["python", "app.py"] 
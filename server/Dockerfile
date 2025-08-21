FROM python:3.12-slim
WORKDIR /app
COPY server/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt
COPY server /app
ENV HOST=0.0.0.0 PORT=12001
EXPOSE 12001
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "12001", "--proxy-headers"]

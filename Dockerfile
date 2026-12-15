# Container image for WAR ROOM (works on any Docker host, including a Hugging Face Docker Space).
FROM python:3.14.5-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
# Container hosts such as Hugging Face run as a non-root user; keep saves in a writable place.
ENV WARROOM_SAVES=/tmp/warroom-saves PORT=7860
EXPOSE 7860
CMD ["sh", "-c", "uvicorn app:app --host 0.0.0.0 --port ${PORT}"]

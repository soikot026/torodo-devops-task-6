FROM python:3.12-slim
WORKDIR /app
COPY app/v1/app.py /app/app.py
RUN useradd -m appuser && chown -R appuser /app
USER appuser
ENV PORT=8080 DB_PATH=/data/playlists.db
EXPOSE 8080
HEALTHCHECK CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8080/health')"
CMD ["python", "app.py"]

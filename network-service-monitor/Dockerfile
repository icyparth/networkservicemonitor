FROM python:3.12-slim
WORKDIR /app
COPY monitor.py demo.py .
RUN mkdir output && chown -R 10001:10001 /app
USER 10001:10001
CMD ["python", "demo.py"]

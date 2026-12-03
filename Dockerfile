FROM python:3.13-slim
WORKDIR /app
COPY . .
ENV RADAR_HOST=0.0.0.0
EXPOSE 8504
CMD ["python", "server.py"]

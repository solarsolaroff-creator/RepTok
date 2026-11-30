FROM python:3.12-slim
WORKDIR /app
COPY server.py README.md ./
RUN mkdir -p data/uploads
ENV PORT=8080
EXPOSE 8080
CMD ["python", "server.py"]

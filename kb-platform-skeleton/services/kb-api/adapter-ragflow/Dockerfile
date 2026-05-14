FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV KB_STORAGE_ROOT=/data/kb_storage

# pip 镜像：避免某些网络路径下 PEP691 JSON simple API 响应被截断导致 JSONDecodeError
# 可在 compose/build 时覆盖：--build-arg PIP_INDEX_URL=... / PIP_TRUSTED_HOST=...
ARG PIP_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple
ARG PIP_TRUSTED_HOST=pypi.tuna.tsinghua.edu.cn
ENV PIP_INDEX_URL=${PIP_INDEX_URL}
ENV PIP_TRUSTED_HOST=${PIP_TRUSTED_HOST}

RUN apt-get update && apt-get install -y \
    wget \
    && rm -rf /var/lib/apt/lists/*

RUN mkdir -p /data/kb_storage

COPY kb-platform-skeleton/services/kb-api /app
RUN pip install --no-cache-dir --disable-pip-version-check --retries 5 --timeout 60 -r requirements.txt

EXPOSE 18080

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "18080"]

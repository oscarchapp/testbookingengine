FROM python:3.11-alpine3.22

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    DJANGO_SETTINGS_MODULE=chapp.settings

# Upgrade OS packages to apply available security patches
RUN apk update && apk upgrade --no-cache && rm -rf /var/cache/apk/*

# Create unprivileged user early
RUN adduser -D myuser

WORKDIR /code

EXPOSE 8000

# Install Python dependencies
COPY requirements.txt .
RUN pip install --upgrade pip --no-cache-dir \
 && pip install --no-cache-dir -r requirements.txt

# Copy source with correct ownership
COPY --chown=myuser:myuser . .

USER myuser

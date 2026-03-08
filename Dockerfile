FROM python:3.12-slim-bookworm

RUN useradd wagtail

EXPOSE 8000

ENV PYTHONUNBUFFERED=1 \
    PORT=8000

RUN apt-get update --yes --quiet && apt-get install --yes --quiet --no-install-recommends \
    build-essential \
    libpq-dev \
    libjpeg62-turbo-dev \
    zlib1g-dev \
    libwebp-dev \
    curl \
 && rm -rf /var/lib/apt/lists/*

# Download Tailwind CSS v3 standalone CLI
RUN curl -sL https://github.com/tailwindlabs/tailwindcss/releases/download/v3.4.17/tailwindcss-linux-x64 -o /usr/local/bin/tailwindcss \
 && chmod +x /usr/local/bin/tailwindcss

COPY requirements.txt /
RUN pip install -r /requirements.txt

WORKDIR /app

RUN chown wagtail:wagtail /app

COPY --chown=wagtail:wagtail . .

USER wagtail

# Compile Tailwind CSS, then collect static files
RUN tailwindcss -i site_whz/static/css/input.css -o site_whz/static/css/output.css --minify \
 && DJANGO_SETTINGS_MODULE=site_whz.settings.dev python manage.py collectstatic --noinput --clear

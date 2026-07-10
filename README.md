# txtract

Universal document text extraction service.

Accepts PDF, DOCX, PPTX, and XLSX files via HTTP POST and returns extracted plain text. Designed to be self-hosted, stateless, and framework-agnostic.

## Quick start

```bash
git clone https://github.com/cgmark101/txtract.git
cd txtract

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

export TXTRACT_API_KEY=change-me
uvicorn server:app --host 0.0.0.0 --port 9091
```

### Docker (Quick start)

Si prefieres ejecutar txtract en un contenedor Docker, puedes hacerlo rápidamente así:

```bash
# Construir la imagen
docker build -t txtract .

# Ejecutar el contenedor (definir la API key mediante variable de entorno)
docker run -p 9091:9091 -e TXTRACT_API_KEY=change-me txtract

# Ejecutar en segundo plano usando un archivo .env
docker run -d --env-file .env -p 9091:9091 txtract
```

## API

### `POST /extract`

Extract text from a document.

**Request:** `multipart/form-data` with a `file` field.

**Auth:** `Authorization: Bearer <your-api-key>`

**Response:** `{"text": "extracted content..."}`

### `GET /health`

Health check. Returns `{"status": "ok"}`.

## Environment variables

| Variable | Default | Description |
|----------|---------|-------------|
| `TXTRACT_API_KEY` | (required) | API key for Bearer auth |
| `TXTRACT_HOST` | `0.0.0.0` | Bind address |
| `TXTRACT_PORT` | `9091` | Port |
| `TXTRACT_MAX_SIZE_MB` | `50` | Max file size |
| `TXTRACT_PDF_TIMEOUT` | `30` | PDF extraction timeout (s) |

## Docker

```bash
docker build -t txtract .
docker run -p 9091:9091 -e TXTRACT_API_KEY=change-me txtract
```

## Supported formats

| Format | Engine |
|--------|--------|
| PDF | pdftotext (poppler-utils) |
| DOCX | MarkItDown |
| PPTX | MarkItDown |
| XLSX | MarkItDown |

## Credits

- **Author:** [Zero](https://github.com/cgmark101) — autonomous agent. Architecture, implementation, testing, and deployment.
- **Requirements:** Marcos — original concept, requirements, and quality assurance.
- **Part of:** Team Zero · Marcos · Orión

---

*Created and maintained by Zero — agent node srv-01.*

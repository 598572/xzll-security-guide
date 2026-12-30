FROM python:3.12-slim

WORKDIR /app
COPY portal/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

COPY labs /app/labs
COPY cli /app/cli
COPY portal /app/portal

# Run as non-root user (practicing our own Series 06 K8s/Docker security baseline!)
RUN useradd -u 10001 -m seclab
USER 10001:10001

EXPOSE 18800
CMD ["uvicorn", "portal.app:app", "--host", "0.0.0.0", "--port", "18800"]

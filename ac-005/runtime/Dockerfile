FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app/runtime
COPY control/model.py control/units.csv /app/control/
COPY runtime/worker.py runtime/trial.py /app/runtime/
USER 65532:65532
ENTRYPOINT ["python", "worker.py"]

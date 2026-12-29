FROM python:3.12-slim-bookworm@sha256:632b142d1919e68b62ff253ce73cec78dc0ea7ae7809f096f50e36311ac3d0b2

WORKDIR /app
RUN useradd --create-home --uid 10001 analyst \
    && install -d -o analyst -g analyst /app/output
COPY answer.schema.json /app/answer.schema.json
COPY data/ /app/data/
RUN chmod 0555 /app/data && chmod 0444 /app/data/* /app/answer.schema.json
USER analyst

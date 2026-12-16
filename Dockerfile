FROM public.ecr.aws/docker/library/python:3.12-alpine

WORKDIR /app

COPY server.py /app/server.py
COPY www/ /app/www/

RUN mkdir -p /data && chmod -R a+rX /app/www

ENV PORT=80
ENV WWW_DIR=/app/www
ENV DATA_DIR=/data

EXPOSE 80
VOLUME ["/data"]

CMD ["python3", "/app/server.py"]

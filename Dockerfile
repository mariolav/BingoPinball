FROM nginx:alpine

COPY www/ /usr/share/nginx/html/
RUN chmod -R a+rX /usr/share/nginx/html

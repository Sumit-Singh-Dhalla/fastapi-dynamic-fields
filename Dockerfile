FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y nginx

ENV APP_HOME /app
WORKDIR $APP_HOME
COPY . ./
    
RUN pip install --no-cache-dir -r requirements.txt


EXPOSE 8000
EXPOSE 80

# Remove the default NGINX configuration file
COPY nginx/nginx.conf /etc/nginx/nginx.conf

CMD /etc/init.d/nginx start && uvicorn main:app --host=0.0.0.0 --port=8000
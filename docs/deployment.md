# Deployment

An example for one Linux server with Nginx and Gunicorn, with the site at
`your-domain-name.com` and the backend at `api.your-domain-name.com`. Adapt names and paths.
It is a starting point: also read Django's
[deployment checklist](https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/).

## Backend settings

Change these in `backend/backend/settings.py`:

```python
DEBUG = False
ALLOWED_HOSTS = ['api.your-domain-name.com']
CORS_ALLOWED_ORIGINS = ['https://your-domain-name.com']

ACCOUNT_LOGOUT_REDIRECT_URL = 'https://your-domain-name.com/'
CUSTOM_SIGNUP_REDIRECT_URL = 'https://your-domain-name.com/pricing-table/?user_id='

EMAIL_BACKEND = 'django_ses.SESBackend'  # Amazon SES

# Nginx handles HTTPS and passes this header on
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
SECURE_SSL_REDIRECT = True
CSRF_COOKIE_SECURE = True
SESSION_COOKIE_SECURE = True
SECURE_CONTENT_TYPE_NOSNIFF = True
# Turn on once HTTPS works everywhere: browsers remember it
# SECURE_HSTS_SECONDS = 31536000
```

In `backend/.env`, use a new `DJANGO_SECRET_KEY`, your live Stripe keys, the email and
`AWS_SES_` values, and `REMOTE_ADDR_HEADER='HTTP_X_FORWARDED_FOR'`.

The default database is SQLite. For anything else, change
[`DATABASES`](https://docs.djangoproject.com/en/5.2/ref/settings/#databases).

## Build

```bash
cd backend
source venv/bin/activate
python manage.py migrate
python manage.py collectstatic
sudo mkdir -p /var/www/html/yasaas/backend /var/www/html/yasaas/frontend
sudo cp -r staticfiles /var/www/html/yasaas/backend/static
```

In `frontend/.env`, replace the `localhost` addresses with your `https://` ones and use the
live publishable key and pricing table ID. Then:

```bash
cd ../frontend
npm run build
sudo cp -r build/* /var/www/html/yasaas/frontend/
```

## Gunicorn

From `backend/`, run this under a process manager such as systemd or Supervisor:

```bash
mkdir -p run
venv/bin/gunicorn backend.wsgi --workers 3 --bind unix:run/backend.sock
```

Nginx's user must be able to reach the socket file and read `backend/media/`.

## Nginx

```nginx
# /etc/nginx/sites-available/yasaas__backend
upstream backend_server {
    server unix:/home/your-username/YaSaas/backend/run/backend.sock;
}

server {
    server_name api.your-domain-name.com;
    client_max_body_size 75M;

    location /static/ {
        root /var/www/html/yasaas/backend;
    }

    # Images uploaded in the admin
    location /media/ {
        alias /home/your-username/YaSaas/backend/media/;
    }

    location / {
        proxy_set_header Host $http_host;
        proxy_set_header X-Forwarded-For $remote_addr;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_pass http://backend_server;
    }
}
```

```nginx
# /etc/nginx/sites-available/yasaas__frontend
server {
    server_name your-domain-name.com;
    root /var/www/html/yasaas/frontend;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }
}
```

Enable both, then add HTTPS, for example with [Certbot](https://certbot.eff.org/):

```bash
sudo ln -s /etc/nginx/sites-available/yasaas__backend /etc/nginx/sites-enabled/
sudo ln -s /etc/nginx/sites-available/yasaas__frontend /etc/nginx/sites-enabled/
sudo nginx -t && sudo service nginx restart
```

Finally, set up [Stripe live mode](stripe.md#going-live).

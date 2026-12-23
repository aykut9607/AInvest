# syntax=docker/dockerfile:1
# React web app, built once and served by nginx. Build context: apps/web-react
#   docker build -t ainvest/web-react apps/web-react
# Vite puts the gateway address into the bundle at build time, so it is a build argument. The gateway's CORS policy
# allows http://localhost:5173: publish the container's port 80 there (docker-compose.apps.yml does).

FROM node:24-alpine AS build
WORKDIR /src
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
ARG VITE_GATEWAY_URL=http://localhost:5000
ARG VITE_PORTFOLIO_SOURCE=service
ENV VITE_GATEWAY_URL=${VITE_GATEWAY_URL} \
    VITE_PORTFOLIO_SOURCE=${VITE_PORTFOLIO_SOURCE}
RUN npm run build

FROM nginx:1.29-alpine AS runtime
# a single-page app: every path that is not a file is the app's own route (/piyasa, /bildirimler, ...)
COPY <<'EOF' /etc/nginx/conf.d/default.conf
server {
    listen 80;
    root /usr/share/nginx/html;
    location / {
        try_files $uri $uri/ /index.html;
    }
    location /assets/ {
        add_header Cache-Control "public, max-age=31536000, immutable";
    }
    # PWA files: nginx's mime.types has no .webmanifest, and the service worker must be re-checked on every launch
    location = /manifest.webmanifest {
        default_type application/manifest+json;
    }
    location = /sw.js {
        add_header Cache-Control "no-cache";
    }
}
EOF
COPY --from=build /src/dist /usr/share/nginx/html
EXPOSE 80

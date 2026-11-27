# Etapa 1: Construcción (Build) con Node.js:
FROM node:20-alpine AS builder

WORKDIR /app

# Copiar archivos de definición de paquetes e instalar dependencias:
COPY package.json ./
RUN npm install

# Copiar el código fuente y construir la aplicación estática:
COPY . .
RUN npm run build

# Etapa 2: Producción con Nginx:
FROM nginx:alpine

# Copiar la configuración personalizada de Nginx:
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Copiar los artefactos estáticos compilados desde la etapa anterior:
COPY --from=builder /app/dist /usr/share/nginx/html

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
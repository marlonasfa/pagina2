FROM php:8.2-apache

# Copiar archivos al servidor
COPY . /var/www/html/

# Activar mod_rewrite (MVC lo necesita)
RUN a2enmod rewrite
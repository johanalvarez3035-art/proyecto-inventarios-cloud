# Pruebas de Docker

## 1. Objetivo
Documentar las pruebas realizadas para verificar el funcionamiento de los servicios del sistema de inventarios mediante Docker Compose.

## 2. Servicios configurados
- **Trainer:** ejecuta los procesos de limpieza de datos y entrenamiento del modelo.
- **Dashboard:** ejecuta la aplicación de Streamlit.
- **Nginx:** funciona como proxy inverso para permitir el acceso al dashboard.

## 3. Pruebas realizadas

### Prueba 1. Construcción de imágenes
Comando:
```bash
docker compose build
```
Resultado esperado: las imágenes se construyen correctamente.

### Prueba 2. Inicio de servicios
Comando:
```bash
docker compose up -d
```
Resultado esperado: los contenedores se inician correctamente.

### Prueba 3. Estado de los contenedores
Comando:
```bash
docker compose ps
```
Resultado esperado: los servicios aparecen activos.

### Prueba 4. Acceso al dashboard
Dirección:
```text
http://localhost:8080
```
Resultado esperado: se muestra el sistema de análisis de inventarios.

## 4. Recuperación ante fallos
Se configuraron políticas de reinicio automático para ayudar a recuperar los servicios cuando ocurre un fallo.

El servicio dashboard utiliza `restart: unless-stopped` y el servicio trainer utiliza `restart: on-failure`.

## 5. Conclusión
Docker Compose permite administrar los servicios del sistema de inventarios de manera organizada, facilitando su ejecución y recuperación ante posibles fallos.
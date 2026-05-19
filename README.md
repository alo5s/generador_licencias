# 🗝️ Control de App — Generador de Licencias

Aplicación de escritorio con interfaz gráfica (PySide6) para generar, gestionar y exportar licencias de software con **HMAC-SHA256**.

---

## ✨ Funcionalidades

### Ventana principal
- **Cabecera oscura** con stats en vivo: total de licencias, vigentes y vencidas
- **Barra de búsqueda** 🔍 — filtra tarjetas por cliente o proyecto en tiempo real
- **Tarjetas con sombra** y **barra de color** que identifica cada proyecto
- Efecto hover que intensifica la sombra al pasar el mouse
- Botón **+ Generar Nueva Licencia** destacado en verde

### Gestión de licencias
| Acción | Descripción |
|--------|-------------|
| **Crear** | Seleccionar proyecto, ingresar cliente y fecha de expiración. Machine ID se genera automáticamente. |
| **Editar** | Cambiar el nombre del cliente desde la tarjeta |
| **Renovar** | Extiende la fecha de vencimiento y genera una nueva clave HMAC |
| **Eliminar** | Confirmación antes de borrar permanentemente |

### Tarjetas de licencia
- Cliente, proyecto, fechas de creación y vencimiento
- Badge de estado: ✅ Vigente / ⚠ Vencida
- Clave de licencia copiable con un clic
- Menú contextual con dos opciones:
  - 📋 **Copiar** — copia la clave al portapapeles
  - 📄 **Exportar PDF** — genera un PDF profesional

### Exportación a PDF
- Cabecera oscura con título
- Datos del cliente, proyecto y fechas
- Clave de licencia en caja destacada con fuente **JetBrains Mono**
- Términos y condiciones de uso
- Marco fino alrededor de la página
- Fecha de generación en el footer

### Diálogos estilizados
Todos los diálogos (Crear, Editar, Renovar, Acciones) tienen cabecera oscura consistente con la ventana principal.

### Pantalla de bienvenida (Splash)
- Logo 🔐 y nombre de la app
- Botón **Iniciar Sesión** para acceder al sistema

### Detección de licencias vencidas
- Las tarjetas vencidas se muestran con fondo rojo (`#fdf0ef`) y borde rojo
- Badge ⚠ Vencida en la tarjeta
- Alarma en la barra de estado (fondo rojo)
- Popup al iniciar la app listando las vencidas

### Estado vacío
Cuando no hay licencias, se muestra un placeholder con icono grande y botón para generar la primera.

---

## 🧠 Cómo funciona

### Algoritmo de licencia

```
HMAC-SHA256(secreta, expire_date:machine_id) → hex digest
  → truncado a 16 caracteres hex
  → mensaje completo: expire_date:machine_id:signature
  → codificado en base64 → clave final
```

La clave contiene la fecha de vencimiento y el machine ID cifrados, más una firma HMAC para verificar integridad.

### Proyectos y claves secretas

Cada proyecto tiene su propia clave secreta definida en `tools/generar_licencia.py`:

```python
SECRETS = {
    "San Cristobal": b"SanCristobalLic2026",
    # Agregar nuevos proyectos aquí
}
```

Para agregar un proyecto nuevo, solo hay que añadirlo a este diccionario — aparece automáticamente en el combo de la GUI.

### Almacenamiento

Los datos se guardan en `licencias.json` (formato JSON, creado automáticamente):

```json
{
  "proyecto": "San Cristobal",
  "cliente": "Juan Pérez",
  "machine_id": "a1b2c3d4e5f6g7h8",
  "expire": "2026-12-31",
  "licencia": "MjAyNi0xMi0zMTphMWIyYzNkNGU1ZjZnN2g4Ojc4OTBhYmNkZWYwMTIzNDU2",
  "creado": "2026-05-19 15:30"
}
```

---

## 🚀 Instalación

```bash
# Clonar el repositorio
git clone <url-del-repo>
cd generador_licencias

# Instalar dependencias
pip install -r requirements.txt
```

### Dependencias

| Paquete | Versión | Uso |
|---------|---------|-----|
| `PySide6` | ≥ 6.0 | GUI de escritorio |
| `fpdf2` | ≥ 2.5 | Generación de PDF |

---

## ▶️ Uso

### GUI principal

```bash
python app.py
```

Flujo:
1. Pantalla de bienvenida → click en **Iniciar Sesión**
2. Ventana principal con cabecera, búsqueda, tarjetas y botón de generar
3. Click en el 🔑 de cualquier tarjeta para **Copiar** o **Exportar PDF**

### CLI independiente (sin GUI)

```bash
python tools/generar_licencia.py --expire 2026-12-31 --machine ABC123
```

Salida:
```
Clave de licencia:
MjAyNi0xMi0zMTpBQkMxMjM6Nzg5MGFiY2RlZjAxMjM0NTY=
```

---

## 🗂️ Estructura del proyecto

```
├── app.py                      # Aplicación GUI principal (PySide6)
├── requirements.txt            # Dependencias del proyecto
├── licencias.json              # Archivo de datos (auto-generado)
├── README.md                   # Esta documentación
├── tools/
│   ├── __init__.py             # Marcador de módulo
│   └── generar_licencia.py     # Motor de licencias HMAC-SHA256 + CLI
```

### `app.py` — Clases principales

| Clase | Descripción |
|-------|-------------|
| `WelcomeDialog` | Pantalla de bienvenida (splash) |
| `NewLicenseDialog` | Diálogo para crear nueva licencia |
| `EditClientDialog` | Diálogo para editar cliente |
| `RenewDialog` | Diálogo para renovar licencia |
| `LicenseCard` | Tarjeta visual con datos de la licencia |
| `MainWindow` | Ventana principal con toda la gestión |

### `tools/generar_licencia.py`

| Función | Descripción |
|---------|-------------|
| `generar(expire_date, machine_id, secret)` | Genera clave HMAC-SHA256 |
| CLI entrypoint | `--expire` `--machine` para uso desde terminal |

---

## 🛠️ Desarrollo

Agregar un nuevo proyecto:

```python
# tools/generar_licencia.py
SECRETS = {
    "San Cristobal": b"SanCristobalLic2026",
    "Nuevo Proyecto": b"NuevaClaveSecreta2026",
}
```

El proyecto aparecerá automáticamente en el combo de la GUI y tendrá su propio color en las tarjetas.

---

## 📄 Licencia

Este software es de uso interno — **Control de App**.

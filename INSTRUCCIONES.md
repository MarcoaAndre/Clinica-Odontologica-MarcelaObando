# 🦷 Clínica Dental Marcela Obando S. — Guía de instalación

## Estructura del proyecto
```
ClinicaMarcelaObando/
├── app.py                    ← Backend Flask (rutas, lógica, MongoDB)
├── requirements.txt          ← Dependencias Python
├── INSTRUCCIONES.md          ← Esta guía
└── templates/
    ├── base.html             ← Plantilla base (navbar, footer, flash)
    ├── index.html            ← Página principal (hero, servicios, contacto)
    ├── login.html            ← Formulario de inicio de sesión
    ├── register.html         ← Formulario de registro
    ├── mi_cuenta.html        ← Panel del paciente
    └── admin/
        ├── dashboard.html    ← Panel administrador
        ├── servicios.html    ← Listar servicios
        ├── form_servicio.html← Crear / editar servicio
        ├── mensajes.html     ← Ver mensajes de contacto
        └── usuarios.html     ← Ver pacientes registrados
```

---

## PASO 1 — Instalar Python
1. Ve a https://python.org/downloads
2. Descarga Python 3.12
3. En el instalador, marca ✅ "Add Python to PATH"
4. Verifica en terminal: `python --version`

## PASO 2 — Instalar dependencias
Abre la terminal en VS Code (Ctrl+`) y ejecuta:
```bash
pip install flask pymongo werkzeug dnspython
```

## PASO 3 — Configurar MongoDB Atlas (GRATIS)
1. Ve a https://mongodb.com/atlas → Crea cuenta gratis
2. Crea un cluster M0 (gratuito)
3. Database Access → Crea usuario y contraseña
4. Network Access → Add IP Address → Allow Access from Anywhere
5. Connect → Drivers → Copia el connection string

Luego edita app.py línea 9, reemplaza:
```python
MONGO_URI = "mongodb+srv://<usuario>:<password>@cluster0.mongodb.net/clinica_marcela?retryWrites=true&w=majority"
```
Con tu URI real.

## PASO 4 — Ejecutar el proyecto
```bash
python app.py
```
Abre el navegador en: http://localhost:5000

## Credenciales admin (se crean automáticamente)
- Correo: admin@clinica.com
- Contraseña: admin123

## Funcionalidades incluidas
- ✅ Login y Register con contraseñas hasheadas (bcrypt)
- ✅ Roles: admin y paciente
- ✅ Sesiones con Flask session
- ✅ Panel admin: gestionar servicios (CRUD), ver mensajes y usuarios
- ✅ Formulario de contacto que guarda en MongoDB
- ✅ Servicios se cargan dinámicamente desde MongoDB
- ✅ Mensajes se marcan como leídos automáticamente
- ✅ Diseño responsivo (móvil y escritorio)
- ✅ Paleta de colores: verde #72C126 y azul #05A2C5

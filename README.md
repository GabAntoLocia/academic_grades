# Academic Grades — Sistema de Gestión de Notas

API REST desarrollada con **Django + Django REST Framework**, arquitectura **Domain-Driven Design (DDD)** y autenticación **JWT**.

---

## Arquitectura

```
academic_grades/
├── src/                          # Núcleo DDD (independiente de Django)
│   ├── shared/
│   │   ├── domain/               # Entity, ValueObject, generate_id
│   │   └── exceptions/           # Excepciones de dominio
│   └── contexts/
│       ├── users/                # Bounded Context: Identidad y Roles
│       │   ├── domain/           # User, Role, Permission (entidades + VOs + repo port)
│       │   ├── application/      # Commands, Queries, DTOs
│       │   └── infrastructure/   # DjangoUserRepository (adaptador)
│       ├── courses/              # Bounded Context: Cursos
│       │   ├── domain/
│       │   ├── application/
│       │   └── infrastructure/
│       └── grades/               # Bounded Context: Notas
│           ├── domain/
│           ├── application/
│           └── infrastructure/
├── apps/                         # Capa Django (ORM + DRF Views)
│   ├── users/                    # models, views, serializers, urls
│   ├── courses/
│   └── grades/
├── config/                       # settings, urls, exception_handler
├── tests/
│   └── unit/                     # Tests puros de dominio (sin Django)
├── manage.py
├── seed_data.py
└── requirements.txt
```

### Modelo de Roles (analogía AWS IAM)

```
Permission  →  capacidad atómica  ("grade:write", "course:manage", ...)
Role        →  "casco" que agrupa permissions  (STUDENT | TEACHER | ADMIN)
User        →  identidad que *asume* exactamente un Role
```

Un `User` no *es* un rol: lo *asume*. Los guards validan `Permission`, no el nombre del rol, respetando el principio Open/Closed.

| Permission         | STUDENT | TEACHER | ADMIN |
|--------------------|:-------:|:-------:|:-----:|
| grade:read:own     | ✅      |         |       |
| grade:read:all     |         | ✅      | ✅    |
| grade:write        |         | ✅      | ✅    |
| course:read        | ✅      | ✅      | ✅    |
| course:manage      |         |         | ✅    |
| user:manage        |         |         | ✅    |
| user:read:self     | ✅      | ✅      | ✅    |

---

## Instalación

```bash
# 1. Clonar y entrar al proyecto
git clone <repo-url>
cd academic_grades

# 2. Crear entorno virtual
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Aplicar migraciones
python manage.py migrate

# 5. Cargar datos de demo
python seed_data.py

# 6. Iniciar servidor
python manage.py runserver
```

---

## Autenticación

```bash
# Obtener token JWT
POST /api/auth/login/
{
  "email": "admin@demo.com",
  "password": "admin123"
}
# → { "access": "eyJ...", "refresh": "eyJ..." }

# Usar el token en cada request
Authorization: Bearer eyJ...
```

### Credenciales de demo

| Rol     | Email                 | Password    |
|---------|-----------------------|-------------|
| Admin   | admin@demo.com        | admin123    |
| Profesor| teacher@demo.com      | teacher123  |
| Profesor| teacher2@demo.com     | teacher123  |
| Alumno  | student1@demo.com     | student123  |
| Alumno  | student2@demo.com     | student123  |

---

## Endpoints

### Auth
| Método | Endpoint              | Descripción          |
|--------|-----------------------|----------------------|
| POST   | /api/auth/login/      | Obtener tokens JWT   |
| POST   | /api/auth/refresh/    | Refrescar access token |

### Users
| Método | Endpoint                  | Permiso requerido | Descripción                  |
|--------|---------------------------|-------------------|------------------------------|
| POST   | /api/users/register/      | user:manage       | Registrar nuevo usuario      |
| GET    | /api/users/               | user:manage       | Listar todos los usuarios    |
| GET    | /api/users/me/            | autenticado       | Ver propio perfil            |
| GET    | /api/users/{id}/          | autenticado*      | Ver usuario por ID           |
| PATCH  | /api/users/{id}/          | user:manage       | Actualizar usuario           |
| DELETE | /api/users/{id}/          | user:manage       | Eliminar usuario             |

*Un alumno/profesor solo puede ver su propio perfil.

### Courses
| Método | Endpoint                          | Permiso requerido | Descripción                        |
|--------|-----------------------------------|-------------------|------------------------------------|
| GET    | /api/courses/                     | autenticado       | Listar cursos (filtrado por rol)   |
| POST   | /api/courses/                     | course:manage     | Crear curso                        |
| GET    | /api/courses/{id}/                | autenticado       | Ver detalle de curso               |
| PATCH  | /api/courses/{id}/                | course:manage     | Actualizar curso                   |
| DELETE | /api/courses/{id}/                | course:manage     | Eliminar curso                     |
| POST   | /api/courses/{id}/enroll/         | course:manage     | Matricular alumno                  |
| DELETE | /api/courses/{id}/unenroll/       | course:manage     | Desmatricular alumno               |

### Grades
| Método | Endpoint              | Permiso requerido     | Descripción               |
|--------|-----------------------|-----------------------|---------------------------|
| GET    | /api/grades/          | autenticado           | Ver notas (filtrado por rol) |
| POST   | /api/grades/          | grade:write           | Asignar nota              |
| GET    | /api/grades/{id}/     | autenticado           | Ver nota por ID           |
| PATCH  | /api/grades/{id}/     | grade:write           | Actualizar nota           |

**Query params para GET /api/grades/:**
- `?student_id=<id>` — filtrar por alumno
- `?course_id=<id>` — filtrar por curso

---

## Ejemplos de uso (curl)

```bash
# Login
TOKEN=$(curl -s -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email":"teacher@demo.com","password":"teacher123"}' | python3 -c "import sys,json; print(json.load(sys.stdin)['access'])")

# Ver mis cursos (como profesor)
curl -H "Authorization: Bearer $TOKEN" http://localhost:8000/api/courses/

# Asignar nota
curl -X POST http://localhost:8000/api/grades/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"student_id":"<student_id>","course_id":"<course_id>","value":16.5,"comment":"Excelente"}'
```

---

## Tests

```bash
# Ejecutar todos los tests unitarios
pytest

# Con verbose
pytest -v

# Un módulo específico
pytest tests/unit/users/
```

Los tests de dominio son **puros** (no requieren Django ni base de datos). Usan repositorios in-memory para aislar la lógica de negocio.

---

## Principios aplicados

- **DDD**: Bounded Contexts, Entities, Value Objects, Repository pattern (port/adapter)
- **SOLID**: Single Responsibility por capa, Open/Closed en el sistema de permisos
- **Clean Architecture**: el dominio no depende de Django — puede migrarse a FastAPI sin tocar `src/`
- **IAM analogy**: `Role` como "casco" asumible, guards validan `Permission` no nombres de roles

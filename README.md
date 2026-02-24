# 📘 ASGIMergeSort — Guía Completa

Aplicación web que ordena listas de números flotantes usando el algoritmo **Merge Sort**, implementada con **ASGI** puro y servida con **Uvicorn**.

---

## 📑 Tabla de Contenidos

1. [¿Qué es ASGI?](#1-qué-es-asgi)
2. [¿Qué es Uvicorn?](#2-qué-es-uvicorn)
3. [Diferencia entre WSGI y ASGI](#3-diferencia-entre-wsgi-y-asgi)
4. [Programación Asíncrona en Python (async/await)](#4-programación-asíncrona-en-python-asyncawait)
5. [Corutinas y Tareas (asyncio)](#5-corutinas-y-tareas-asyncio)
6. [Estructura del Proyecto](#6-estructura-del-proyecto)
7. [Explicación Completa del Código (app.py)](#7-explicación-completa-del-código-apppy)
   - 7.1 [Imports](#71-imports)
   - 7.2 [Algoritmo Merge (corutina)](#72-algoritmo-merge-corutina)
   - 7.3 [Algoritmo Merge-Sort (corutina)](#73-algoritmo-merge-sort-corutina)
   - 7.4 [Generación del HTML](#74-generación-del-html)
   - 7.5 [Aplicación ASGI (función principal)](#75-aplicación-asgi-función-principal)
8. [Flujo Completo de una Petición](#8-flujo-completo-de-una-petición)
9. [Instalación y Ejecución](#9-instalación-y-ejecución)
10. [Ejemplo de Uso](#10-ejemplo-de-uso)

---

## 1. ¿Qué es ASGI?

**ASGI** (Asynchronous Server Gateway Interface) es una especificación estándar de Python que define cómo un servidor web se comunica con una aplicación web de manera **asíncrona**.

### Concepto clave

ASGI es la evolución de WSGI (Web Server Gateway Interface). Mientras que WSGI es **síncrono** (una petición bloquea el hilo hasta que se completa), ASGI es **asíncrono** (puede atender múltiples peticiones simultáneamente sin bloquear).

### ¿Cómo funciona?

Una aplicación ASGI es simplemente una **función asíncrona** que recibe 3 parámetros:

```python
async def application(scope, receive, send):
    ...
```

| Parámetro | Tipo | Descripción |
|-----------|------|-------------|
| `scope`   | `dict` | Contiene información sobre la conexión: tipo (`"http"`, `"websocket"`), método HTTP (`"GET"`, `"POST"`), ruta (`"/"`), headers, etc. |
| `receive` | `callable` (async) | Función asíncrona para **recibir** mensajes del cliente (como el cuerpo de una petición POST). |
| `send`    | `callable` (async) | Función asíncrona para **enviar** mensajes al cliente (como la respuesta HTTP). |

### Anatomía de `scope` para una petición HTTP

```python
scope = {
    "type": "http",           # Tipo de conexión (http o websocket)
    "method": "GET",          # Método HTTP (GET, POST, PUT, DELETE...)
    "path": "/",              # Ruta solicitada
    "query_string": b"",      # Parámetros de consulta (en bytes)
    "headers": [              # Lista de tuplas (nombre, valor) en bytes
        (b"host", b"localhost:8000"),
        (b"content-type", b"text/html"),
    ],
    # ... más campos
}
```

### Protocolo de mensajes para enviar una respuesta HTTP

Se envían **dos mensajes** al cliente:

**1. Inicio de respuesta** (`http.response.start`):
```python
await send({
    "type": "http.response.start",    # Tipo de mensaje
    "status": 200,                     # Código de estado HTTP
    "headers": [                       # Headers de la respuesta
        [b"content-type", b"text/html; charset=utf-8"],
        [b"content-length", b"1234"],
    ],
})
```

**2. Cuerpo de respuesta** (`http.response.body`):
```python
await send({
    "type": "http.response.body",     # Tipo de mensaje
    "body": b"<html>...</html>",      # Cuerpo en bytes
})
```

> ⚠️ **Importante:** Los headers y el body deben ser de tipo `bytes` (`b"texto"`), no strings normales.

### Protocolo de mensajes para recibir datos del cliente (POST)

```python
message = await receive()
# message = {
#     "type": "http.request",
#     "body": b"elementos=1.5,2.3,4.1",   # Datos del formulario
#     "more_body": False                    # ¿Hay más datos por recibir?
# }
```

Cuando `more_body` es `True`, el cuerpo viene en fragmentos y debemos seguir llamando a `receive()` hasta que sea `False`.

---

## 2. ¿Qué es Uvicorn?

**Uvicorn** es un servidor ASGI de alto rendimiento para Python. Es el puente entre el navegador del usuario y nuestra aplicación ASGI.

### ¿Cómo funciona?

```
┌──────────┐       ┌──────────┐       ┌──────────────────────┐
│ Navegador │ ───▶  │ Uvicorn  │ ───▶  │ application(scope,   │
│ (Cliente) │ ◀───  │ (Server) │ ◀───  │   receive, send)     │
└──────────┘       └──────────┘       └──────────────────────┘
   HTTP request     Traduce a ASGI      Nuestra app en app.py
   HTTP response    Traduce de ASGI
```

1. El navegador envía una petición HTTP (ej: `GET /`).
2. Uvicorn recibe la petición y la traduce al protocolo ASGI.
3. Uvicorn llama a nuestra función `application()` pasándole `scope`, `receive` y `send`.
4. Nuestra aplicación procesa la petición y usa `send()` para enviar la respuesta.
5. Uvicorn traduce la respuesta ASGI de vuelta a HTTP y se la envía al navegador.

### Sintaxis para ejecutar Uvicorn

```bash
uvicorn <módulo>:<nombre_función> [opciones]
```

| Parte | Significado |
|-------|-------------|
| `app` | Nombre del archivo Python (sin `.py`). Es decir, busca `app.py` |
| `application` | Nombre de la función ASGI dentro de ese archivo |
| `--host 0.0.0.0` | Escuchar en todas las interfaces de red (accesible desde otros dispositivos) |
| `--port 8000` | Puerto donde escucha el servidor |
| `--reload` | Reiniciar automáticamente al detectar cambios en el código (útil en desarrollo) |

**Ejemplo completo:**
```bash
uvicorn app:application --host 0.0.0.0 --port 8000 --reload
```

---

## 3. Diferencia entre WSGI y ASGI

| Característica | WSGI (Síncrono) | ASGI (Asíncrono) |
|---------------|-----------------|-------------------|
| Ejecución | Bloquea mientras procesa | No bloquea, permite concurrencia |
| WebSockets | ❌ No soporta | ✅ Soporta |
| Conexiones simultáneas | Limitadas (un hilo por petición) | Miles de conexiones concurrentes |
| Palabra clave | `def application(environ, start_response)` | `async def application(scope, receive, send)` |
| Servidores | Gunicorn, mod_wsgi | Uvicorn, Daphne, Hypercorn |
| Frameworks | Flask, Django (WSGI) | FastAPI, Django (ASGI), Starlette |

---

## 4. Programación Asíncrona en Python (async/await)

### ¿Qué significa "asíncrono"?

En programación **síncrona**, las tareas se ejecutan una tras otra. Si una tarea tarda (por ejemplo, esperar datos de red), todo el programa se detiene.

En programación **asíncrona**, mientras una tarea espera, el programa puede ejecutar otras tareas. No se bloquea.

### Palabras clave

| Palabra clave | Significado |
|---------------|-------------|
| `async def` | Define una **corutina** (función asíncrona) |
| `await` | Espera a que una corutina termine, pero **sin bloquear** el event loop |

### Ejemplo básico

```python
import asyncio

# Esto es una corutina (función asíncrona)
async def saludar(nombre):
    print(f"Hola {nombre}, esperando...")
    await asyncio.sleep(2)    # Espera 2 segundos SIN bloquear
    print(f"¡Listo {nombre}!")

# Ejecutar la corutina
asyncio.run(saludar("David"))
```

### ¿Qué pasa internamente?

Python tiene un **event loop** (bucle de eventos) que gestiona todas las corutinas:

```
Event Loop:
  ┌─ Corutina A esperando datos de red → Suspendida
  ├─ Corutina B procesando → Ejecutando ✅
  ├─ Corutina C esperando disco → Suspendida
  └─ Corutina D lista → En cola
```

Cuando una corutina hace `await`, le dice al event loop: "Me suspendo, ejecuta otra cosa mientras tanto".

---

## 5. Corutinas y Tareas (asyncio)

### Corutina vs Tarea

| Concepto | Definición | Ejecución |
|----------|-----------|-----------|
| **Corutina** | Función definida con `async def` | Se ejecuta cuando haces `await corutina()` |
| **Tarea (Task)** | Corutina envuelta en `asyncio.create_task()` | Se programa para ejecutarse **concurrentemente** |

### ¿Cuál es la diferencia práctica?

**Usando `await` (secuencial):**
```python
await merge_sort(A, p, q)       # Espera a que termine
await merge_sort(A, q + 1, r)   # Después ejecuta esta
# Tiempo total: tiempo_1 + tiempo_2
```

**Usando `create_task` (concurrente):**
```python
tarea1 = asyncio.create_task(merge_sort(A, p, q))       # Se programa
tarea2 = asyncio.create_task(merge_sort(A, q + 1, r))   # Se programa
await tarea1   # Espera a que ambas terminen
await tarea2   # (ya podrían haber terminado)
# Tiempo total: max(tiempo_1, tiempo_2)
```

> En nuestro programa, las **llamadas recursivas de Merge-Sort** se ejecutan como **tareas** (concurrentemente), mientras que la **llamada a Merge** se ejecuta como **corutina** (secuencialmente), porque Merge necesita que ambas mitades ya estén ordenadas.

---

## 6. Estructura del Proyecto

```
ASGIMergeSort/
├── app.py              # Aplicación principal (Merge, MergeSort, ASGI)
├── listPrueba.py       # Script de prueba (merge sort síncrono)
├── instrucciones.txt   # Instrucciones del proyecto
├── README.md           # Este archivo
└── venv/               # Entorno virtual de Python
    └── bin/
        ├── python3     # Intérprete de Python
        ├── pip         # Gestor de paquetes
        └── uvicorn     # Servidor ASGI
```

---

## 7. Explicación Completa del Código (app.py)

### 7.1 Imports

```python
import asyncio
from urllib.parse import parse_qs
```

| Import | Para qué se usa |
|--------|-----------------|
| `asyncio` | Módulo de Python para programación asíncrona. Se usa `asyncio.create_task()` para crear tareas concurrentes. |
| `parse_qs` | Función de la librería estándar para parsear datos de formularios URL-encoded (formato que envía un `<form>` HTML por POST). Por ejemplo, convierte `"elementos=1.5,2.3"` en `{"elementos": ["1.5,2.3"]}`. |

---

### 7.2 Algoritmo Merge (corutina)

```python
async def merge(A, p, q, r):
```

**Parámetros:**
| Parámetro | Tipo | Significado |
|-----------|------|-------------|
| `A` | `list` | El arreglo completo que se está ordenando |
| `p` | `int` | Índice de **inicio** del subarreglo |
| `q` | `int` | Índice del **medio** (último elemento de la mitad izquierda) |
| `r` | `int` | Índice del **fin** del subarreglo |

**¿Qué hace?**

Merge combina (mezcla) dos subarreglos **ya ordenados** en uno solo ordenado. Es la operación clave del Merge Sort.

**Paso a paso:**

```python
# 1. Calcular tamaños de los subarreglos
n1 = q - p + 1        # Tamaño de la mitad izquierda: A[p..q]
n2 = r - q            # Tamaño de la mitad derecha:   A[q+1..r]

# 2. Crear copias temporales con espacio extra para centinela
L = [0.0] * (n1 + 1)  # Subarreglo izquierdo + 1 posición para centinela
R = [0.0] * (n2 + 1)  # Subarreglo derecho + 1 posición para centinela

# 3. Copiar datos a los subarreglos temporales
for i in range(n1):
    L[i] = A[p + i]    # Copiar A[p], A[p+1], ..., A[q]
for j in range(n2):
    R[j] = A[q + 1 + j]  # Copiar A[q+1], A[q+2], ..., A[r]

# 4. Colocar centinelas (valor infinito al final)
#    Esto evita tener que verificar si un subarreglo se agotó
L[n1] = float('inf')
R[n2] = float('inf')

# 5. Mezclar: comparar elemento por elemento y colocar el menor
i = 0  # Índice para L
j = 0  # Índice para R
for k in range(p, r + 1):      # k recorre A[p..r]
    if L[i] <= R[j]:
        A[k] = L[i]            # El menor está en L
        i += 1
    else:
        A[k] = R[j]            # El menor está en R
        j += 1
```

**Ejemplo visual:**

```
A = [1.5, 3.2, | 2.1, 4.0]     ← Dos mitades ya ordenadas
     p=0  q=1    q+1=2  r=3

L = [1.5, 3.2, ∞]
R = [2.1, 4.0, ∞]

Paso 1: L[0]=1.5 ≤ R[0]=2.1 → A[0] = 1.5
Paso 2: L[1]=3.2 > R[0]=2.1 → A[1] = 2.1
Paso 3: L[1]=3.2 ≤ R[1]=4.0 → A[2] = 3.2
Paso 4: L[2]=∞   > R[1]=4.0 → A[3] = 4.0

Resultado: A = [1.5, 2.1, 3.2, 4.0] ✅
```

---

### 7.3 Algoritmo Merge-Sort (corutina)

```python
async def merge_sort(A, p, r):
```

**Parámetros:**
| Parámetro | Tipo | Significado |
|-----------|------|-------------|
| `A` | `list` | El arreglo a ordenar (se modifica in-place) |
| `p` | `int` | Índice de **inicio** del subarreglo |
| `r` | `int` | Índice de **fin** del subarreglo |

**¿Qué hace?**

Ordena el subarreglo `A[p..r]` usando la estrategia **Divide y Vencerás**:
1. **Divide:** Parte el arreglo a la mitad.
2. **Vence:** Ordena cada mitad recursivamente (concurrentemente).
3. **Combina:** Mezcla las dos mitades ordenadas con Merge.

```python
async def merge_sort(A, p, r):
    if p < r:                           # Caso base: si p >= r, el subarreglo tiene 0 o 1 elemento (ya está ordenado)
        q = (p + r) // 2               # Calcular punto medio

        # CONCURRENTE: Las dos llamadas recursivas se ejecutan como tareas
        tarea_izquierda = asyncio.create_task(merge_sort(A, p, q))      # Ordenar A[p..q]
        tarea_derecha = asyncio.create_task(merge_sort(A, q + 1, r))    # Ordenar A[q+1..r]

        await tarea_izquierda           # Esperar a que termine la izquierda
        await tarea_derecha             # Esperar a que termine la derecha

        # SECUENCIAL: Merge se ejecuta como corutina normal
        await merge(A, p, q, r)         # Combinar las dos mitades ordenadas
```

**¿Por qué `create_task` para las recursiones y `await` para Merge?**

- Las dos mitades son **independientes** entre sí → Se pueden ordenar **al mismo tiempo** (concurrentemente).
- Merge **depende** de que ambas mitades ya estén ordenadas → Debe ejecutarse **después** de que ambas tareas terminen.

**Ejemplo visual del proceso completo:**

```
merge_sort([5.3, 1.2, 8.7, 3.1], 0, 3)
│
├── Tarea 1: merge_sort([5.3, 1.2, 8.7, 3.1], 0, 1)  ─┐
│   ├── Tarea: merge_sort([5.3, ...], 0, 0) → base     │ Concurrente
│   ├── Tarea: merge_sort([1.2, ...], 1, 1) → base     │
│   └── merge → [1.2, 5.3, ...]                        │
│                                                        │
├── Tarea 2: merge_sort([5.3, 1.2, 8.7, 3.1], 2, 3)  ─┘
│   ├── Tarea: merge_sort([8.7, ...], 2, 2) → base
│   ├── Tarea: merge_sort([3.1, ...], 3, 3) → base
│   └── merge → [..., 3.1, 8.7]
│
└── merge([1.2, 5.3, 3.1, 8.7], 0, 1, 3)
    → [1.2, 3.1, 5.3, 8.7] ✅
```

---

### 7.4 Generación del HTML

```python
def generar_html(resultado=None, cadena_original=None):
```

Esta función genera el HTML de la página web. Es una función **normal** (no async) porque no realiza operaciones de I/O.

**Parámetros:**
| Parámetro | Valor por defecto | Cuándo se usa |
|-----------|-------------------|---------------|
| `resultado` | `None` | En POST: contiene la cadena de elementos ya ordenados |
| `cadena_original` | `None` | En POST: contiene la cadena original que el usuario envió |

**Comportamiento:**
- Si `resultado` es `None` (petición GET): Solo genera el formulario.
- Si `resultado` tiene valor (petición POST): Genera el formulario **más** un cuadro verde con el resultado.

**El formulario HTML:**

```html
<form method="POST" action="/">
    <!-- method="POST": Al enviar, hace una petición POST -->
    <!-- action="/": La envía a la raíz del servidor -->

    <label for="elementos">Ingrese los elementos...</label>

    <!-- name="elementos": Este es el nombre que usamos en el servidor para obtener el valor -->
    <input type="text" id="elementos" name="elementos"
           placeholder="Ej: 3.5, 1.2, 4.8, 2.1" required>

    <input type="submit" value="Ordenar">
</form>
```

> **Nota sobre las `{{` y `}}`:** En Python f-strings, las llaves `{}` se usan para insertar variables. Para escribir una llave literal en CSS (como `body { ... }`), se deben duplicar: `body {{ ... }}`.

---

### 7.5 Aplicación ASGI (función principal)

```python
async def application(scope, receive, send):
```

Esta es la función que Uvicorn llama cada vez que llega una petición HTTP.

#### Verificación del tipo de conexión

```python
if scope["type"] != "http":
    return
```

ASGI puede manejar HTTP y WebSockets. Solo nos interesan las conexiones HTTP.

#### Manejo de petición GET

```python
if method == "GET":
    html = generar_html()                    # Generar solo el formulario
    body = html.encode("utf-8")              # Convertir string a bytes

    # Paso 1: Enviar encabezados de respuesta
    await send({
        "type": "http.response.start",
        "status": 200,                       # 200 = OK
        "headers": [
            [b"content-type", b"text/html; charset=utf-8"],  # Tipo de contenido
            [b"content-length", str(len(body)).encode("utf-8")],  # Tamaño
        ],
    })

    # Paso 2: Enviar el cuerpo (HTML)
    await send({
        "type": "http.response.body",
        "body": body,
    })
```

#### Manejo de petición POST

```python
elif method == "POST":
    # 1. LEER EL CUERPO DE LA PETICIÓN
    body = b""
    while True:
        message = await receive()                # Recibir un fragmento
        body += message.get("body", b"")         # Acumular los bytes
        if not message.get("more_body", False):  # ¿Hay más fragmentos?
            break                                # No → salir del bucle
    # body ahora contiene algo como: b"elementos=5.3,1.2,8.7,3.1,2.5"
```

```python
    # 2. PARSEAR LOS DATOS DEL FORMULARIO
    data = parse_qs(body.decode("utf-8"))
    # body.decode("utf-8")  → "elementos=5.3,1.2,8.7,3.1,2.5"
    # parse_qs(...)          → {"elementos": ["5.3,1.2,8.7,3.1,2.5"]}

    cadena_elementos = data.get("elementos", [""])[0]
    # → "5.3,1.2,8.7,3.1,2.5"
```

```python
    # 3. CONVERTIR A LISTA DE FLOTANTES Y ORDENAR
    try:
        lista = [float(x.strip()) for x in cadena_elementos.split(",") if x.strip()]
        # "5.3,1.2,8.7,3.1,2.5"
        #   → split(",")     → ["5.3", "1.2", "8.7", "3.1", "2.5"]
        #   → float(x)       → [5.3, 1.2, 8.7, 3.1, 2.5]

        await merge_sort(lista, 0, len(lista) - 1)
        # lista ahora está ordenada: [1.2, 2.5, 3.1, 5.3, 8.7]

        resultado = ", ".join(str(x) for x in lista)
        # → "1.2, 2.5, 3.1, 5.3, 8.7"

    except ValueError:
        resultado = "Error: Asegúrese de ingresar valores numéricos válidos..."
```

```python
    # 4. ENVIAR RESPUESTA CON FORMULARIO + RESULTADO
    html = generar_html(resultado=resultado, cadena_original=cadena_elementos)
    response_body = html.encode("utf-8")

    await send({...})  # Encabezados (igual que en GET)
    await send({...})  # Cuerpo HTML
```

---

## 8. Flujo Completo de una Petición

### Petición GET (usuario abre la página)

```
1. Usuario escribe http://localhost:8000 en el navegador
2. Navegador envía: GET / HTTP/1.1
3. Uvicorn recibe la petición
4. Uvicorn llama: application(scope={type:"http", method:"GET"}, receive, send)
5. application() genera HTML con solo el formulario
6. application() envía el HTML con send()
7. Uvicorn envía la respuesta HTTP al navegador
8. Navegador renderiza el formulario
```

### Petición POST (usuario envía números)

```
1. Usuario escribe "5.3, 1.2, 8.7" en el formulario y presiona "Ordenar"
2. Navegador envía: POST / HTTP/1.1  +  body: elementos=5.3,+1.2,+8.7
3. Uvicorn recibe la petición
4. Uvicorn llama: application(scope={type:"http", method:"POST"}, receive, send)
5. application() lee el body con receive()
6. application() parsea "elementos=5.3,+1.2,+8.7" → "5.3, 1.2, 8.7"
7. application() convierte a lista: [5.3, 1.2, 8.7]
8. application() llama: await merge_sort([5.3, 1.2, 8.7], 0, 2)
   ├── create_task: merge_sort([5.3, 1.2, 8.7], 0, 1) ─┐ Concurrente
   ├── create_task: merge_sort([5.3, 1.2, 8.7], 2, 2) ─┘
   └── await merge([1.2, 5.3, 8.7], 0, 1, 2)
9. Lista ordenada: [1.2, 5.3, 8.7]
10. application() genera cadena: "1.2, 5.3, 8.7"
11. application() genera HTML con formulario + resultado
12. application() envía el HTML con send()
13. Navegador muestra el formulario y el resultado ordenado
```

---

## 9. Instalación y Ejecución

### Requisitos previos
- Python 3.7 o superior

### Pasos

```bash
# 1. Clonar o entrar al directorio del proyecto
cd ASGIMergeSort

# 2. Crear entorno virtual
python3 -m venv venv

# 3. Activar entorno virtual
source venv/bin/activate        # Linux/Mac
# venv\Scripts\activate         # Windows

# 4. Instalar dependencias
pip install asgiref uvicorn

# 5. Ejecutar el servidor
uvicorn app:application --host 0.0.0.0 --port 8000

# 6. Abrir en el navegador
# http://localhost:8000
```

### Modo desarrollo (con recarga automática)

```bash
uvicorn app:application --host 0.0.0.0 --port 8000 --reload
```

Con `--reload`, Uvicorn detecta cambios en el código y reinicia automáticamente el servidor.

---

## 10. Ejemplo de Uso

### Paso 1: Abrir el navegador en `http://localhost:8000`

Se muestra un formulario con un campo de texto para ingresar números flotantes separados por comas.

### Paso 2: Ingresar valores

Escribir en el campo, por ejemplo:
```
5.3, 1.2, 8.7, 3.1, 2.5
```

### Paso 3: Presionar "Ordenar"

Se envía una petición POST y la página muestra:

- **Cadena original:** `5.3, 1.2, 8.7, 3.1, 2.5`
- **Cadena ordenada:** `1.2, 2.5, 3.1, 5.3, 8.7`

### Probar desde la terminal con curl

```bash
# Petición GET (ver formulario)
curl http://localhost:8000

# Petición POST (ordenar)
curl -X POST http://localhost:8000 -d "elementos=5.3,1.2,8.7,3.1,2.5"
```

---

## 📚 Referencias

- [ASGI Specification](https://asgi.readthedocs.io/en/latest/specs/main.html)
- [Uvicorn Documentation](https://www.uvicorn.org/)
- [Python asyncio Documentation](https://docs.python.org/3/library/asyncio.html)
- [asgiref Package](https://pypi.org/project/asgiref/)
- [Merge Sort Algorithm - CLRS (Introduction to Algorithms)](https://mitpress.mit.edu/books/introduction-to-algorithms)

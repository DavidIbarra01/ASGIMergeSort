import asyncio
from urllib.parse import parse_qs


# =============================================
# Algoritmo Merge (corutina)
# Recibe: A (lista), p (inicio), q (medio), r (fin)
# =============================================
async def merge(A, p, q, r):
    # Crear subarreglos temporales
    n1 = q - p + 1
    n2 = r - q
    L = [0.0] * (n1 + 1)
    R = [0.0] * (n2 + 1)

    for i in range(n1):
        L[i] = A[p + i]
    for j in range(n2):
        R[j] = A[q + 1 + j]

    # Centinelas
    L[n1] = float('inf')
    R[n2] = float('inf')

    i = 0
    j = 0
    for k in range(p, r + 1):
        if L[i] <= R[j]:
            A[k] = L[i]
            i += 1
        else:
            A[k] = R[j]
            j += 1


# =============================================
# Algoritmo Merge-Sort (corutina)
# Recibe: A (lista), p (inicio), r (fin)
# Las 2 llamadas recursivas se ejecutan concurrentemente (como tareas)
# La llamada a Merge se ejecuta de manera normal (como corutina)
# =============================================
async def merge_sort(A, p, r):
    if p < r:
        q = (p + r) // 2

        # Las 2 llamadas recursivas se ejecutan concurrentemente como tareas
        tarea_izquierda = asyncio.create_task(merge_sort(A, p, q))
        tarea_derecha = asyncio.create_task(merge_sort(A, q + 1, r))

        # Esperar a que ambas tareas terminen
        await tarea_izquierda
        await tarea_derecha

        # La llamada a Merge se ejecuta de manera normal (como corutina)
        await merge(A, p, q, r)


# =============================================
# Formulario HTML
# =============================================
def generar_html(resultado=None, cadena_original=None):
    resultado_html = ""
    if resultado is not None:
        resultado_html = f"""
        <div style="margin-top: 20px; padding: 15px; background-color: #d4edda; border: 1px solid #c3e6cb; border-radius: 5px;">
            <h3 style="color: #155724;">Resultado:</h3>
            <p><strong>Cadena original:</strong> {cadena_original}</p>
            <p><strong>Cadena ordenada:</strong> {resultado}</p>
        </div>
        """

    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Merge Sort - ASGI</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            max-width: 600px;
            margin: 50px auto;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        h1 {{
            color: #333;
            text-align: center;
        }}
        form {{
            background-color: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        label {{
            display: block;
            margin-bottom: 8px;
            font-weight: bold;
            color: #555;
        }}
        input[type="text"] {{
            width: 95%;
            padding: 10px;
            border: 1px solid #ddd;
            border-radius: 4px;
            font-size: 16px;
            margin-bottom: 15px;
        }}
        input[type="submit"] {{
            background-color: #007bff;
            color: white;
            padding: 10px 30px;
            border: none;
            border-radius: 4px;
            font-size: 16px;
            cursor: pointer;
        }}
        input[type="submit"]:hover {{
            background-color: #0056b3;
        }}
    </style>
</head>
<body>
    <h1>Ordenamiento Merge Sort</h1>
    <form method="POST" action="/">
        <label for="elementos">Ingrese los elementos separados por comas (valores flotantes):</label>
        <input type="text" id="elementos" name="elementos" placeholder="Ej: 3.5, 1.2, 4.8, 2.1" required>
        <input type="submit" value="Ordenar">
    </form>
    {resultado_html}
</body>
</html>"""
    return html


# =============================================
# Aplicación ASGI
# =============================================
async def application(scope, receive, send):
    if scope["type"] != "http":
        return

    method = scope["method"]

    if method == "GET":
        # GET: Enviar formulario web
        html = generar_html()
        body = html.encode("utf-8")

        await send({
            "type": "http.response.start",
            "status": 200,
            "headers": [
                [b"content-type", b"text/html; charset=utf-8"],
                [b"content-length", str(len(body)).encode("utf-8")],
            ],
        })
        await send({
            "type": "http.response.body",
            "body": body,
        })

    elif method == "POST":
        # POST: Leer el cuerpo de la petición
        body = b""
        while True:
            message = await receive()
            body += message.get("body", b"")
            if not message.get("more_body", False):
                break

        # Parsear los datos del formulario
        data = parse_qs(body.decode("utf-8"))
        cadena_elementos = data.get("elementos", [""])[0]

        try:
            # Transformar la cadena a lista de flotantes
            lista = [float(x.strip()) for x in cadena_elementos.split(",") if x.strip()]

            # Ordenar con Merge-Sort
            await merge_sort(lista, 0, len(lista) - 1)

            # Crear cadena con los elementos ordenados separados por comas
            resultado = ", ".join(str(x) for x in lista)

        except ValueError:
            resultado = "Error: Asegúrese de ingresar valores numéricos válidos separados por comas."

        # Enviar respuesta con formulario y resultado
        html = generar_html(resultado=resultado, cadena_original=cadena_elementos)
        response_body = html.encode("utf-8")

        await send({
            "type": "http.response.start",
            "status": 200,
            "headers": [
                [b"content-type", b"text/html; charset=utf-8"],
                [b"content-length", str(len(response_body)).encode("utf-8")],
            ],
        })
        await send({
            "type": "http.response.body",
            "body": response_body,
        })

# TecnoBot · proyecto integrador

Asistente académico de TecnoManufactura. Streamlit consume una API Flask con sesión temporal, un agente reactivo con estado, un chatbot de reglas, un SVM de respaldo y el clasificador ResNet50 del avance 2. No envía órdenes ni autoriza liberar piezas.

## Ejecutar en Linux o GitHub Codespaces (Python 3.12)

Desde la raíz del repositorio:

    python -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements-api.txt -r requirements.txt
    python obtener_muestra.py
    bash scripts/demo_local.sh

Abre la dirección local indicada por Streamlit. El script genera una clave temporal sin mostrarla. La primera inspección descarga ~95 MB de pesos ImageNet desde Google Storage; debe existir conectividad o la caché previa en ~/.keras/models. El cabezal entrenado se incluye en legacy/resultados/cabezal.npz. La muestra NEU se descarga del commit indicado en obtener_muestra.py; no se redistribuye el dataset. Para la demostración selecciona docs/muestra.jpg en la interfaz. Cerrar la terminal termina los servicios.

## Demostración integrada en Streamlit Community Cloud

Repositorio: https://github.com/Alexis0rtiz/TecnoBot. Selecciona `streamlit_app.py`. El despliegue usa Python 3.14 con TensorFlow CPU 2.22.0; la instalación local del manual usa Python 3.12. Este punto de entrada inicia Flask en un único proceso Gunicorn con clave aleatoria, prueba su disponibilidad e intenta registrar un Cloudflare Quick Tunnel. Mientras se conecta, o si el host no permite el túnel, Streamlit usa la API interna en localhost. El frontend no necesita que el estudiante mantenga encendida una computadora. La dirección del túnel puede cambiar. Interfaz pública: https://tecnobot-alexisortiz.streamlit.app/. En Inspección, «Analizar muestra NEU» ejecuta el clasificador sobre una fotografía de prueba sin que tengas que descargarla.

## Publicación: GitHub + Streamlit Community Cloud + Cloudflare Tunnel

Topología: navegador → dominio público de Streamlit → HTTPS del túnel → Flask/Gunicorn en 127.0.0.1:8073 → agente y modelos. El archivo requirements.txt instala también las dependencias del backend para poder alojar ambas capas juntas.

1. Conserva el árbol del proyecto en la raíz de un repositorio de GitHub (destino: Alexis0rtiz/TecnoBot). Excluye credenciales, .venv y archivos personales. El informe académico y la matrícula no forman parte del código.
2. Inicia un host Linux persistente con Python 3.12 (para una exposición también sirve un Codespace activo). Instala requirements-api.txt. Genera una clave aleatoria de mínimo 32 caracteres en tu gestor de secretos. Configura el mismo valor como TECNOBOT_API_KEY tanto en el host como en los secretos de Streamlit. No lo publiques en el repositorio ni lo pegues en un chat. Ejecuta bash scripts/api.sh y espera a que GET /healthz devuelva 200.
3. Instala cloudflared siguiendo la documentación de Cloudflare. En una segunda terminal del mismo host ejecuta bash scripts/tunel.sh. Mantén ambas terminales activas. Copia la dirección HTTPS que cloudflared asigne y comprueba GET /healthz desde otra red. Al reiniciar un Quick Tunnel cambia la dirección; usa un túnel con nombre y dominio propio para un periodo de evaluación prolongado. La suspensión del host también interrumpe el servicio.
4. Inicia sesión en https://share.streamlit.io y concede acceso al repositorio. En Create app selecciona el repositorio, la rama publicada y app.py. En Advanced settings usa Python 3.12 y configura Secrets en formato TOML, con las claves TECNOBOT_API_URL (URL HTTPS del túnel, sin /healthz) y TECNOBOT_API_KEY (idéntica a la del host). Publica con visibilidad pública. La URL de entrega es la de la interfaz .streamlit.app; la del túnel solo sirve a la API.
5. Verificación de aceptación: ventana privada → «sensores» → respuesta → consulta visual de la muestra NEU → «último resultado» → comprobar coincidencia → «Borrar mi sesión». Anota la URL real y fecha de comprobación. Si la interfaz abre pero la API no responde, verifica el host, el túnel, la clave y la URL configurada. No confundas la vista inicial con un despliegue funcional.
6. El informe de entrega distingue las pruebas locales de las verificaciones desde el dominio público.

## Contrato de la API

En las llamadas protegidas utiliza Authorization: Bearer <clave>. El servicio entrega un identificador aleatorio al crear la sesión; envíalo en X-Sesion para cada turno y para el borrado.

| Método y ruta | Entrada | Resultado |
|---|---|---|
| GET /healthz | pública | 200: proceso activo (no prueba que el CNN esté cargado) |
| POST /v1/sesiones | clave | 201: sesion y expira_en_s |
| POST /v1/turnos | JSON con texto de 1–500 caracteres | 200: ruta, estado, mensaje, referencia |
| POST /v1/turnos | multipart: foto, acero=si; texto opcional | 200: inspección o solicitud de revisión; clase y puntuacion si procede |
| DELETE /v1/sesion | clave y sesión | 204: borrado |
| GET /v1/metricas | clave | 200: conteos HTTP, sesiones en memoria y disponibilidad del motor cargado |

Errores: 400 entrada inválida; 401 credencial; 410 sesión caducada; 413 tamaño; 415 tipo de solicitud; 422 imagen inválida o dominio sin confirmar; 429 capacidad; 503 fallo interno. Los logs por solicitud incluyen referencia, ruta, estado HTTP y tiempo. No contienen el texto, la foto ni la clave. Las sesiones caducadas se purgan de memoria al crear o consultar una sesión. La interfaz muestra los últimos 24 turnos; en el historial del servidor solo se conservan datos del reporte y el último resultado. No hay persistencia tras un reinicio. El servidor comparte pesos visuales y un SVM; los datos de sesión están separados.

## Pruebas y mantenimiento

Con la API iniciada y su misma clave exportada, instala requests, descarga la muestra y ejecuta python probar.py. Escribe evidencia/pruebas.csv y evidencia/latencias.json; sobrescribe únicamente esas salidas locales. Para reevaluar las 32 frases y las 270 imágenes reservadas, obtén el ZIP NEU del commit indicado en legacy/vision.py y ejecuta python verificar_modelos.py /ruta/neu.zip. Verifica cada SHA-256 de prueba antes de clasificar.

La lógica de prioridad, confirmación y memoria vive en agente.py; el contrato y las cuotas en api.py; la vista en app.py. Los ficheros legacy/ reproducen el avance 2. Para volver a entrenar el modelo visual con legacy/vision.py añade matplotlib (no es dependencia del servicio). Conserva el orden de las seis etiquetas y versiona pesos, particiones y resultados juntos.

## Referencias

- Streamlit Community Cloud: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy
- Flask y servidores WSGI: https://flask.palletsprojects.com/en/stable/deploying/
- Cloudflare, Quick Tunnels: https://developers.cloudflare.com/tunnel/get-started/quick-tunnels/
- Cloudflare, instalación: https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/downloads/
- NEU Surface Defect Database, Northeastern University: https://faculty.neu.edu.cn/songkc/en/zdylm/263265/list/
- Keras ResNet: https://keras.io/api/applications/resnet/
- Scikit-learn, LinearSVC: https://scikit-learn.org/stable/modules/generated/sklearn.svm.LinearSVC.html

Prueba de interfaz opcional: instala playwright y su Chromium, inicia la aplicación y ejecuta python prueba_navegador.py con la muestra ya descargada. TECNOBOT_WEB_URL permite cambiar el origen local; CHROME_BIN permite indicar un Chromium instalado. La captura prueba conversaciones y carga real de archivos, no solo respuestas HTTP.

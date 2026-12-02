CUSTOMER INSIGHTS | TERCERA SOLEMNE TALLER DE PROGRAMACION II

INTEGRANTES: [COMPLETAR NOMBRES Y APELLIDOS]
APLICACION PUBLICADA: [PEGAR URL FINAL DE STREAMLIT]
PROFESORA: Monica Otero
MODALIDAD: CSV local (con copia online de respaldo)
DATASET: Customer Personality Analysis
FUENTE ORIGINAL: https://www.kaggle.com/datasets/imakash3011/customer-personality-analysis
COPIA PUBLICA: https://github.com/sanathNU/Customer-Personality-Analysis

OBJETIVO: Explorar gastos por producto, caracteristicas demograficas y respuesta a campanas.

CONTENIDO
app.py: interfaz Streamlit.
core.py: carga, limpieza, filtros, indicadores y analisis.
requirements.txt: dependencias.
marketing_campaign.csv: archivo original incluido (2.240 clientes, 29 columnas).
tests/test_core.py: pruebas automatizadas del nucleo.
Informe_Customer_Insights.pdf: informe de 3 paginas o menos.
Presentacion_Customer_Insights.pptx: diapositivas de defensa.

INSTALACION: python -m pip install -r requirements.txt
EJECUCION: streamlit run app.py
PRUEBAS: python -m pip install -r requirements-dev.txt && python -m pytest -q

VALIDACION: el CSV original se incluye. La app funciona con el CSV local sin descargarlo.
Los cambios del repositorio deben desplegarse en Streamlit Cloud.

PRUEBA MANUAL: elegir campana Si/No, modificar ingresos, educacion, estado civil,
buscar ID 5524, comprobar que cambian datos; probar filtros vacios, descarga y
pestaña de calidad. Revisar URL publica en ventana privada antes de la entrega.

DESCARGA CSV: si no lo tienes, ejecuta `python download_data.py` en un equipo
con Internet. Verifica que marketing_campaign.csv aparezca junto a app.py.

MEJORAS DICIEMBRE 2026: periodo temporal basado en fecha de alta (no compras), etiquetas Sí/No, identificacion, conteo de clientes con gasto positivo por categoria, guia de defensa.

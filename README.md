# Análisis de la rotación de personal en una empresa: ¿Por qué se van los empleados?

[![Abrir en Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://carlos-angulo-tarea4-rotacion.streamlit.app/)

**Dashboard publicado:** https://carlos-angulo-tarea4-rotacion.streamlit.app/

## Descripción del proyecto

Este proyecto es un dashboard interactivo hecho con **Streamlit** que presenta, para una audiencia no técnica (gerentes, directivos o equipos de talento humano), los resultados del análisis exploratorio de datos (EDA) que hice en la Tarea 3 del curso *Programación para el análisis de datos*. No es un análisis nuevo: usa los mismos datos, los mismos gráficos y las mismas pruebas estadísticas, pero ahora se pueden filtrar y están explicados en lenguaje sencillo.

Los datos provienen del dataset **IBM HR Analytics Employee Attrition & Performance** (Kaggle), con información de 1.470 empleados de una empresa ficticia creada por IBM con fines educativos: edad, salario, cargo, departamento, antigüedad, horas extra y si la persona dejó o no la empresa (*attrition*). Lo elegí porque la rotación de personal es un problema real y costoso para cualquier organización, y entender qué tienen en común quienes se van ayuda a tomar mejores decisiones.

Arriba aparecen cuatro cifras clave: cuántos empleados hay en la selección, qué porcentaje dejó la empresa, el salario promedio y su desviación estándar. Debajo hay cuatro pestañas: **Exploración de datos** (tabla filtrable y resumen de quienes se quedaron y quienes se fueron), **Visualizaciones** (cuatro gráficos tomados de la Parte 3 de la Tarea 3), **Validación estadística** (prueba t de Welch y chi-cuadrado explicadas sin jerga, con el detalle técnico en un desplegable) y **Hallazgos** (narrativa que responde qué analicé, qué encontré, qué significa y qué se recomendaría, con cuatro gráficos de apoyo). En la barra lateral se filtra por departamento, horas extra, edad y salario mensual, y un botón devuelve los filtros a su valor inicial.

## Captura del dashboard

![Captura del dashboard](img/captura_dashboard.png)

![Visualizaciones del dashboard](img/captura_visualizaciones.png)

## Hallazgos principales

1. **Uno de cada seis empleados (16,1 %) dejó la empresa.**
2. **Quienes se van ganaban menos:** en promedio 4.787 USD al mes frente a 6.833 USD de quienes se quedan. Es muy poco probable que una diferencia así se deba al azar (t de Welch, p < 0,05).
3. **Las horas extra están asociadas a más rotación:** se fue el 30,5 % de quienes hacen horas extra frente al 10,4 % de quienes no las hacen (chi-cuadrado, p < 0,05). En el nivel de cargo 1 con horas extra se fue el 53 %.
4. **Los más jóvenes rotan más:** en el grupo de 18 a 29 años se fue el 28 %.
5. **El salario va de la mano del nivel del cargo** (correlación de 0,95). Esto describe cómo la empresa asigna los salarios, no que una cosa cause la otra.

> Estos resultados muestran asociaciones, no causas: no prueban que el salario bajo o las horas extra provoquen la renuncia.

## Estructura del repositorio

```
├── app.py                                   # código del dashboard (comentado)
├── WA_Fn-UseC_-HR-Employee-Attrition.csv    # dataset (1.470 filas, 35 columnas)
├── requirements.txt                         # librerías necesarias
├── .streamlit/config.toml                   # tema visual claro
├── img/                                     # capturas del dashboard
└── README.md
```

## Instalación y ejecución local

Requisitos: Python 3.10 o superior y Git.

1. Clonar el repositorio:
   ```bash
   git clone https://github.com/charlesanguloperez-coder/tarea4-rotacion-personal.git
   cd tarea4-rotacion-personal
   ```
2. (Opcional) Crear y activar un entorno virtual:
   ```bash
   python -m venv .venv
   # Windows
   .venv\Scripts\activate
   # macOS / Linux
   source .venv/bin/activate
   ```
3. Instalar las dependencias:
   ```bash
   pip install -r requirements.txt
   ```
4. Ejecutar el dashboard:
   ```bash
   streamlit run app.py
   ```
5. Abrir en el navegador la dirección `http://localhost:8501` (normalmente se abre sola).

## Autor

- **Estudiante:** Carlos Roldán Angulo Pérez
- **Curso:** Programación para el análisis de datos (203238834), grupo 203238834_1
- **Programa:** Maestría en Ciencia de Datos y Analítica
- **Universidad:** Universidad Nacional Abierta y a Distancia (UNAD)
- **Fecha:** diciembre de 2026

## Referencias

- IBM. (2017). *IBM HR Analytics Employee Attrition & Performance* [Conjunto de datos]. Kaggle. https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset
- McKinney, W. (2022). *Python for data analysis* (3.ª ed.). O'Reilly Media. https://wesmckinney.com/book/
- Streamlit Inc. (2024). *Streamlit documentation*. https://docs.streamlit.io

"""Dashboard de la Tarea 4: rotación de personal (IBM HR Analytics Employee Attrition & Performance).

Autor: Carlos Roldán Angulo Pérez · UNAD · Diciembre de 2026.
EDA  para una audiencia no técnica.

Estructura (según la guía de la Tarea 4):
  1. Título
  2. Sidebar con filtros (categóricos + numéricos)
  3. Exploración de datos (métricas y tabla filtrable)
  4. Visualizaciones (gráficos de la Tarea 3, reactivos a los filtros)
  5. Validación estadística (prueba t de Welch y chi-cuadrado en lenguaje claro)
  6. Hallazgos (narrativa para audiencia no técnica)

Ejecución local: streamlit run app.py
"""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st
from matplotlib.ticker import FuncFormatter
from scipy import stats

# ---------------------------------------------------------------------------
# Configuración general
# ---------------------------------------------------------------------------
# Ícono de la pestaña del navegador (Material Symbols de Streamlit)
st.set_page_config(page_title="Rotación de personal · IBM HR", page_icon=":material/bar_chart:", layout="wide")

RUTA_DATOS = Path(__file__).parent / "WA_Fn-UseC_-HR-Employee-Attrition.csv"
ALFA = 0.05  # nivel de significancia usado en la Tarea 3

# Color con propósito: gris = se quedó, naranja = se fue (igual en todos los gráficos)
COLORES = {"Se quedó": "#9aa5b1", "Se fue": "#eb6834"}
ORDEN = ["Se quedó", "Se fue"]

DEPARTAMENTOS = {
    "Sales": "Ventas",
    "Research & Development": "Investigación y Desarrollo",
    "Human Resources": "Recursos Humanos",
}
CARGOS = {
    "Sales Executive": "Ejecutivo de ventas",
    "Research Scientist": "Científico investigador",
    "Laboratory Technician": "Técnico de laboratorio",
    "Manufacturing Director": "Director de manufactura",
    "Healthcare Representative": "Representante de salud",
    "Manager": "Gerente",
    "Sales Representative": "Representante de ventas",
    "Research Director": "Director de investigación",
    "Human Resources": "Recursos humanos",
}
ETIQUETAS = {
    "EmployeeNumber": "N.º empleado",
    "Age": "Edad",
    "Departamento": "Departamento",
    "Cargo": "Cargo",
    "JobLevel": "Nivel del cargo",
    "MonthlyIncome": "Salario mensual (USD)",
    "Horas extra": "Horas extra",
    "YearsAtCompany": "Años en la empresa",
    "Rotación": "Rotación",
}


@st.cache_data
def cargar_datos() -> pd.DataFrame:
    """Lee el CSV, quita las columnas sin variación (como en la Tarea 3) y traduce las categorías."""
    datos = pd.read_csv(RUTA_DATOS)
    datos = datos.drop(columns=["EmployeeCount", "StandardHours", "Over18"])
    datos["Rotación"] = datos["Attrition"].map({"No": "Se quedó", "Yes": "Se fue"})
    datos["SeFue"] = (datos["Attrition"] == "Yes").astype(int)  # 1 = se fue; su promedio es la tasa de rotación
    datos["Departamento"] = datos["Department"].map(DEPARTAMENTOS)
    datos["Cargo"] = datos["JobRole"].map(CARGOS)
    datos["Horas extra"] = datos["OverTime"].map({"Yes": "Sí", "No": "No"})
    return datos


def miles(valor):
    """Formatea un número con punto de miles: 4787 -> '4.787'."""
    return f"{valor:,.0f}".replace(",", ".")


# Eje de salario con formato de moneda: 17500 -> "$17.500"
FORMATO_DOLARES = FuncFormatter(lambda valor, _: f"${miles(valor)}")


def porcentaje(valor):
    """Formatea un porcentaje con coma decimal: 16.12 -> '16,1 %'."""
    return f"{valor:.1f} %".replace(".", ",")


def dar_formato(ax, titulo, eje_x, eje_y):
    """Aplica el mismo estilo a todos los gráficos."""
    ax.set_title(titulo, fontsize=12, loc="left")
    ax.set_xlabel(eje_x)
    ax.set_ylabel(eje_y)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.3)


df = cargar_datos()

# ---------------------------------------------------------------------------
# 2. Sidebar con filtros
# ---------------------------------------------------------------------------
# Valores iniciales de los filtros (todos los empleados)
DEPTOS_TODOS = list(DEPARTAMENTOS.values())
edad_min, edad_max = int(df["Age"].min()), int(df["Age"].max())
# Límites redondeados a miles (1.009 -> 1.000; 19.999 -> 20.000) y valores con signo de dólar
sal_min = int(df["MonthlyIncome"].min() // 1000 * 1000)
sal_max = int(-(-df["MonthlyIncome"].max() // 1000) * 1000)

# Cada filtro guarda su valor en st.session_state (con key=), para poder restablecerlos todos
if "deptos" not in st.session_state:
    st.session_state["deptos"] = DEPTOS_TODOS
    st.session_state["horas_extra"] = "Todos"
    st.session_state["edad"] = (edad_min, edad_max)
    st.session_state["salario"] = (sal_min, sal_max)


def restablecer_filtros():
    """Devuelve los cuatro filtros a su valor inicial (se ejecuta al hacer clic en el botón)."""
    st.session_state["deptos"] = DEPTOS_TODOS
    st.session_state["horas_extra"] = "Todos"
    st.session_state["edad"] = (edad_min, edad_max)
    st.session_state["salario"] = (sal_min, sal_max)


with st.sidebar:
    st.header("Filtros")
    deptos = st.multiselect("Departamento", options=DEPTOS_TODOS, key="deptos")
    horas_extra = st.selectbox("¿Hace horas extra?", options=["Todos", "Sí", "No"], key="horas_extra")
    rango_edad = st.slider("Edad (años)", min_value=edad_min, max_value=edad_max, key="edad")
    rango_salario = st.slider(
        "Salario mensual (USD)", min_value=sal_min, max_value=sal_max, step=500, format="$%d", key="salario"
    )
    st.button("Restablecer filtros", on_click=restablecer_filtros, width="stretch")
    st.divider()
    st.caption(
        "Datos: IBM HR Analytics Employee Attrition & Performance (Kaggle). "
        "1.470 empleados de una empresa ficticia creada por IBM con fines educativos."
    )

filtro = (
    df["Departamento"].isin(deptos)
    & df["Age"].between(*rango_edad)
    & df["MonthlyIncome"].between(*rango_salario)
)
if horas_extra != "Todos":
    filtro &= df["Horas extra"] == horas_extra
dff = df[filtro]

# ---------------------------------------------------------------------------
# 1. Título
# ---------------------------------------------------------------------------
st.title("Análisis de la rotación de personal en una empresa: ¿Por qué se van los empleados?")
st.caption(
    f"Mostrando {miles(len(dff))} de {miles(len(df))} empleados · Departamentos: {', '.join(deptos) or 'ninguno'} · "
    f"Horas extra: {horas_extra} · Edad: {rango_edad[0]} a {rango_edad[1]} años · "
    f"Salario: ${miles(rango_salario[0])} a ${miles(rango_salario[1])}"
)

if dff.empty:
    st.warning(title="Sin resultados", body="No hay empleados con los filtros seleccionados. Amplíe los rangos o elija otro departamento.")
    st.stop()

# ---------------------------------------------------------------------------
# 3a. Métricas clave (se muestran arriba para que siempre estén visibles)
# ---------------------------------------------------------------------------
c1, c2, c3, c4 = st.columns(4)
c1.metric("Empleados", miles(len(dff)))
c2.metric("Dejaron la empresa", porcentaje(dff["SeFue"].mean() * 100))
c3.metric("Salario mensual promedio", f"${miles(dff['MonthlyIncome'].mean())}")
c4.metric(
    "Desviación estándar del salario",
    f"${miles(dff['MonthlyIncome'].std())}" if len(dff) > 1 else "—",
    help="Indica qué tan diferentes son los salarios entre sí: cuanto más alta, más dispersos.",
)

tab_exp, tab_vis, tab_val, tab_hal = st.tabs(
    ["Exploración de datos", "Visualizaciones", "Validación estadística", "Hallazgos"]
)

# ---------------------------------------------------------------------------
# 3b. Exploración de datos
# ---------------------------------------------------------------------------
with tab_exp:
    st.subheader("Tabla de datos filtrados")
    st.dataframe(
        dff[list(ETIQUETAS)].rename(columns=ETIQUETAS), width="stretch", hide_index=True, height=300,
        # Salario con signo de dólar, sin cambiar los datos
        column_config={"Salario mensual (USD)": st.column_config.NumberColumn(format="$%d")},
        alt="Tabla de los empleados que cumplen los filtros",  # texto alternativo
    )

    st.subheader("Resumen según rotación")
    resumen = (
        dff.groupby("Rotación")
        .agg(
            empleados=("MonthlyIncome", "size"),
            salario_medio=("MonthlyIncome", "mean"),
            salario_desv=("MonthlyIncome", "std"),
            edad_media=("Age", "mean"),
            antiguedad_media=("YearsAtCompany", "mean"),
        )
        .round(1)
        .rename(
            columns={
                "empleados": "Empleados",
                "salario_medio": "Salario medio (USD)",
                "salario_desv": "Desv. estándar del salario (USD)",
                "edad_media": "Edad media (años)",
                "antiguedad_media": "Antigüedad media (años)",
            }
        )
    )
    st.dataframe(
        resumen, width="stretch",
        column_config={  # formato de moneda y de un decimal
            "Empleados": st.column_config.NumberColumn(format="%d"),
            "Salario medio (USD)": st.column_config.NumberColumn(format="$%d"),
            "Desv. estándar del salario (USD)": st.column_config.NumberColumn(format="$%d"),
            "Edad media (años)": st.column_config.NumberColumn(format="%.1f"),
            "Antigüedad media (años)": st.column_config.NumberColumn(format="%.1f"),
        },
        alt="Resumen de empleados, salario, edad y antigüedad de quienes se quedaron y de quienes se fueron",
    )
    st.caption("Compara a quienes se quedaron con quienes dejaron la empresa en el grupo seleccionado.")

# ---------------------------------------------------------------------------
# 4. Visualizaciones (gráficos de la Tarea 3, actualizados con los filtros)
# ---------------------------------------------------------------------------
with tab_vis:
    st.caption("En todos los gráficos, el gris corresponde a quienes se quedaron y el naranja a quienes se fueron.")
    col_a, col_b = st.columns(2)

    # Gráfico 3 de la T3: proporción de empleados según rotación (torta)
    with col_a:
        fig, ax = plt.subplots(figsize=(6, 4))
        conteo = dff["Rotación"].value_counts().reindex(ORDEN, fill_value=0)
        ax.pie(
            conteo,
            labels=[f"{k} ({miles(v)})" for k, v in conteo.items()],
            colors=[COLORES[k] for k in ORDEN],
            autopct=lambda p: porcentaje(p) if p > 0 else "",
            startangle=90,
            counterclock=False,
            wedgeprops={"edgecolor": "white"},
            radius=0.8,
        )
        ax.set_title("Proporción de empleados que dejaron la empresa", fontsize=12, loc="left")
        st.pyplot(fig, alt="Gráfico de torta con la proporción de empleados que se quedaron y que se fueron")
        st.caption("La porción naranja es el porcentaje del grupo seleccionado que dejó la empresa.")

    # Gráfico 2 de la T3: salario mensual según rotación (diagrama de caja)
    with col_b:
        fig, ax = plt.subplots(figsize=(6, 4))
        sns.boxplot(
            data=dff, x="Rotación", y="MonthlyIncome", hue="Rotación",
            order=ORDEN, palette=COLORES, legend=False, ax=ax,
        )
        dar_formato(ax, "Salario mensual según si el empleado se quedó o se fue", "", "Salario mensual (USD)")
        ax.yaxis.set_major_formatter(FORMATO_DOLARES)
        st.pyplot(fig, alt="Diagrama de caja del salario mensual de quienes se quedaron y de quienes se fueron")
        st.caption(
            "La línea dentro de cada caja marca el salario del empleado del medio, y la caja abarca la mitad "
            "central de los salarios. Si la caja naranja queda más abajo, quienes se fueron ganaban menos."
        )

    col_c, col_d = st.columns(2)

    # Gráfico 7 de la T3: salario mensual promedio por departamento según rotación (barras)
    with col_c:
        fig, ax = plt.subplots(figsize=(6, 4))
        sns.barplot(
            data=dff, x="Departamento", y="MonthlyIncome", hue="Rotación",
            hue_order=ORDEN, palette=COLORES, errorbar=None, ax=ax,
        )
        dar_formato(ax, "Salario mensual promedio por departamento", "", "Salario mensual promedio (USD)")
        ax.tick_params(axis="x", labelsize=9)
        ax.set_ylim(0, ax.get_ylim()[1] * 1.15)  # espacio arriba para que la leyenda no tape las barras
        ax.legend(title="", frameon=False, ncol=2, loc="upper right")
        ax.yaxis.set_major_formatter(FORMATO_DOLARES)
        st.pyplot(fig, alt="Barras del salario mensual promedio por departamento, según si el empleado se quedó o se fue")
        st.caption("En cada departamento, la barra naranja es el salario promedio de quienes dejaron la empresa.")

    # Gráfico 8 de la T3: porcentaje que se fue por nivel del cargo y horas extra (barras)
    with col_d:
        fig, ax = plt.subplots(figsize=(6, 4))
        tasa = dff.groupby(["JobLevel", "Horas extra"], as_index=False)["SeFue"].agg(["mean", "size"])
        tasa["SeFue"] = tasa["mean"] * 100
        sns.barplot(
            data=tasa, x="JobLevel", y="SeFue", hue="Horas extra",
            hue_order=["No", "Sí"], palette={"No": COLORES["Se quedó"], "Sí": COLORES["Se fue"]}, ax=ax,
        )
        dar_formato(
            ax, "Empleados que se fueron, según nivel del cargo y horas extra",
            "Nivel del cargo (1 = entrada, 5 = alta dirección)", "Empleados que se fueron (%)",
        )
        # Encima de cada barra, el porcentaje y cuántos empleados tiene ese grupo
        niveles = sorted(tasa["JobLevel"].unique())
        for barras, grupo in zip(ax.containers, ["No", "Sí"]):
            if grupo not in set(tasa["Horas extra"]):  # con el filtro de horas extra solo hay un grupo
                continue
            fila = tasa[tasa["Horas extra"] == grupo].set_index("JobLevel")
            etiquetas = [
                f"{fila.loc[n, 'SeFue']:.0f}%\n{fila.loc[n, 'size']} empl." if n in fila.index else ""
                for n in niveles
            ]
            ax.bar_label(barras, labels=etiquetas, fontsize=7)
        ax.set_ylim(0, ax.get_ylim()[1] * 1.12)  # espacio para las etiquetas de dos líneas
        ax.legend(title="¿Hace horas extra?", frameon=False)
        st.pyplot(fig, alt="Barras del porcentaje de empleados que se fueron por nivel del cargo, con y sin horas extra")
        st.caption(
            "Hay un par de barras por cada nivel del cargo. Cuando la naranja es más alta, en ese nivel se van "
            "más quienes hacen horas extra. Bajo cada porcentaje aparece cuántos empleados tiene el grupo. "
            "En los niveles 4 y 5 son pocos, así que una o dos salidas mueven mucho el porcentaje."
        )

    st.info(title="Nota", body=
        "Estos gráficos muestran características que coinciden en quienes se van. No prueban que alguna "
        "de ellas sea la causa de la salida."
    )

# ---------------------------------------------------------------------------
# 5. Validación estadística (pruebas de la Parte 1 de la Tarea 3)
# ---------------------------------------------------------------------------
with tab_val:
    st.subheader("¿Quiénes dejan la empresa ganan menos?")  # nombre de la prueba solo en el detalle
    se_quedan = dff.loc[dff["SeFue"] == 0, "MonthlyIncome"]
    se_van = dff.loc[dff["SeFue"] == 1, "MonthlyIncome"]

    if len(se_quedan) < 2 or len(se_van) < 2:
        st.info(title="Datos insuficientes", body="Con los filtros actuales no hay suficientes empleados en los dos grupos para hacer la comparación.")
    else:
        # Welch no supone varianzas iguales: los grupos tienen tamaños y dispersiones distintos
        t, p = stats.ttest_ind(se_van, se_quedan, equal_var=False)
        diferencia = se_quedan.mean() - se_van.mean()
        if p < ALFA:
            st.success(title="Diferencia clara", body=
                f"Quienes dejaron la empresa ganaban en promedio ${miles(abs(diferencia))} "
                f"{'menos' if diferencia > 0 else 'más'} al mes que quienes se quedaron "
                f"(${miles(se_van.mean())} frente a ${miles(se_quedan.mean())}). "
                "Es muy poco probable que una diferencia así se deba solo al azar."
            )
        else:
            st.info(title="Sin diferencia clara", body=
                "Con estos datos no se puede afirmar que el salario de quienes se van sea distinto: "
                f"la diferencia observada (${miles(abs(diferencia))}) podría deberse al azar."
            )
        with st.expander("Detalle técnico (prueba t de Welch)"):
            st.markdown(
                f"""
- **H0:** el salario medio de quienes se van es igual al de quienes se quedan (μ₁ = μ₂).
- **H1:** los salarios medios son distintos (μ₁ ≠ μ₂).
- Se van: n = {len(se_van)}, media = ${miles(se_van.mean())} · Se quedan: n = {len(se_quedan)}, media = ${miles(se_quedan.mean())}
- Prueba t de Welch (`scipy.stats.ttest_ind` con `equal_var=False`): t = {t:.2f}, p-value = {p:.2e}
- Con alfa = 0,05 **{'se rechaza' if p < ALFA else 'no se rechaza'} H0**.
"""
            )

    st.subheader("¿Las horas extra se relacionan con la salida?")
    tabla = pd.crosstab(dff["Horas extra"], dff["Rotación"])
    if tabla.shape[0] < 2 or tabla.shape[1] < 2:
        st.info(title="Datos insuficientes", body="Para esta prueba se necesitan empleados con y sin horas extra, y que algunos se hayan ido. "
                "Seleccione «Todos» en el filtro de horas extra.")
    else:
        chi2, p_chi, gl, _ = stats.chi2_contingency(tabla)
        tasas = dff.groupby("Horas extra")["SeFue"].mean() * 100
        if p_chi < ALFA:
            st.success(title="Relación clara", body=
                f"Entre quienes hacen horas extra se fue el {porcentaje(tasas['Sí'])}, frente al "
                f"{porcentaje(tasas['No'])} de quienes no las hacen. Una diferencia de ese tamaño difícilmente se explica por el azar."
            )
        else:
            st.info(title="Sin relación clara", body="Con estos datos no hay evidencia suficiente de una relación entre hacer horas extra y dejar la empresa.")
        with st.expander("Detalle técnico (prueba chi-cuadrado)"):
            st.dataframe(tabla, width="stretch", alt="Tabla de empleados según horas extra y rotación")
            st.markdown(
                f"""
- **H0:** hacer horas extra y dejar la empresa son independientes.
- **H1:** hay asociación entre las dos variables.
- Chi-cuadrado = {chi2:.1f}, grados de libertad = {gl}, p-value = {p_chi:.2e}
- Con alfa = 0,05 **{'se rechaza' if p_chi < ALFA else 'no se rechaza'} H0**.
"""
            )

    st.warning(title="Importante", body=  # título corto en cada recuadro
        "Las pruebas muestran diferencias que difícilmente son casualidad, pero no dicen qué las causa. "
        "No demuestran, por ejemplo, que un salario bajo lleve a renunciar: la edad o el nivel del cargo "
        "pueden influir en las dos cosas."
    )

# ---------------------------------------------------------------------------
# 6. Hallazgos (narrativa del ejercicio T4-C, con el conjunto completo de datos)
# ---------------------------------------------------------------------------
with tab_hal:
    st.caption(f"Los hallazgos se refieren al conjunto completo de datos ({miles(len(df))} empleados), sin filtros.")
    texto, graficos = st.columns([3, 2])

    with texto:
        st.markdown(
            """
#### ¿Qué analicé?
Se analizó la información de 1.470 empleados de una empresa ficticia creada por IBM con fines
educativos: edad, salario, cargo, departamento, antigüedad, horas extra y si dejaron o no la
compañía. El propósito fue identificar qué características comparten las personas que se van de la empresa.

#### ¿Qué encontré?
- El **16,1 %** de los empleados dejó la empresa; aproximadamente uno de cada seis.
- Quienes se fueron ganaban en promedio 4.787 dólares mensuales, frente a 6.833 dólares de quienes
  permanecen.
- De los empleados que hacen horas extra se fue el 30,5 %, frente al 10,4 % de quienes no las hacen. 
En los cargos de entrada (nivel 1) con horas extra, llega al **53 %**.
- En el grupo de 18 a 29 años se fue el 28 %, el cual es el segmento con mayor tasa de empleados que se van.
- El salario aumenta de forma constante con el nivel del cargo: a mayor nivel, mayor salario,
  casi sin excepciones. Se encuentra una relación fuerte entre el nivel del cargo y el salario.

#### ¿Qué significa?
La salida es más frecuente entre empleados jóvenes, de cargos de entrada, con salarios más bajos
y que hacen horas extra. Estas características aparecen con mayor frecuencia entre quienes se
retiran, pero los datos no permiten afirmar que sean la causa de la renuncia. Para conocer los
motivos se requeriría información adicional, por ejemplo, encuestas de salida.

#### ¿Qué se recomendaría?
1. Revisar la asignación de horas extra en los cargos de nivel 1, donde la rotación es mayor.
2. Comparar los salarios del nivel 1 con los del mercado y definir rutas de crecimiento dentro de la empresa.
3. Fortalecer el acompañamiento a los empleados jóvenes durante sus primeros años, por ejemplo con un mentor durante el primer año.
4. Aplicar los cambios primero en un área piloto y comparar su rotación con la del resto de la
   empresa antes de extenderlos.
5. Implementar entrevistas de salida.
"""
        )

    with graficos:
        fig, ax = plt.subplots(figsize=(5, 3.4))
        salario = df.groupby("Rotación")["MonthlyIncome"].mean().reindex(ORDEN)
        ax.bar(salario.index, salario.values, color=[COLORES[k] for k in ORDEN])
        for i, v in enumerate(salario.values):
            ax.text(i, v + 100, f"${miles(v)}", ha="center")
        dar_formato(ax, "Salario mensual promedio", "", "Salario mensual promedio (USD)")
        ax.set_ylim(0, salario.max() * 1.15)
        ax.yaxis.set_major_formatter(FORMATO_DOLARES)
        st.pyplot(fig, alt="Barras del salario mensual promedio de quienes se quedaron y de quienes se fueron")
        st.caption("Salario mensual promedio de quienes se quedaron (gris) y de quienes se fueron (naranja).")

        fig, ax = plt.subplots(figsize=(5, 3.4))
        extra = df.groupby("Horas extra")["SeFue"].mean().reindex(["No", "Sí"]) * 100
        ax.bar(["Sin horas extra", "Con horas extra"], extra.values, color=[COLORES["Se quedó"], COLORES["Se fue"]])
        for i, v in enumerate(extra.values):
            ax.text(i, v + 0.5, porcentaje(v), ha="center")
        dar_formato(ax, "Empleados que dejaron la empresa", "", "Empleados que se fueron (%)")
        ax.set_ylim(0, extra.max() * 1.2)
        st.pyplot(fig, alt="Barras del porcentaje de empleados que dejaron la empresa, con y sin horas extra")
        st.caption("Porcentaje de empleados que dejó la empresa, con y sin horas extra.")

        # Gráfico de apoyo para el hallazgo de la edad (mismos grupos de la Parte 2 de la T3)
        fig, ax = plt.subplots(figsize=(5, 3.4))
        grupos_edad = pd.cut(df["Age"], bins=[17, 29, 39, 49, 60], labels=["18-29", "30-39", "40-49", "50-60"])
        edad = df.groupby(grupos_edad, observed=True)["SeFue"].mean() * 100
        colores_edad = [COLORES["Se fue"] if v == edad.max() else COLORES["Se quedó"] for v in edad.values]
        ax.bar([f"{g} años" for g in edad.index], edad.values, color=colores_edad)
        for i, v in enumerate(edad.values):
            ax.text(i, v + 0.5, porcentaje(v), ha="center")
        dar_formato(ax, "Empleados que dejaron la empresa, por edad", "", "Empleados que se fueron (%)")
        ax.set_ylim(0, edad.max() * 1.2)
        st.pyplot(fig, alt="Barras del porcentaje de empleados que dejaron la empresa en cada grupo de edad")
        st.caption("Porcentaje que dejó la empresa en cada grupo de edad. En naranja, el grupo con más salidas.")

        # Gráfico de apoyo para el hallazgo del salario según el nivel del cargo
        fig, ax = plt.subplots(figsize=(5, 3.4))
        nivel = df.groupby("JobLevel")["MonthlyIncome"].mean()
        ax.bar(nivel.index.astype(str), nivel.values, color=COLORES["Se quedó"])
        for i, v in enumerate(nivel.values):
            ax.text(i, v + 200, f"${miles(v)}", ha="center", fontsize=9)
        dar_formato(ax, "Salario mensual promedio por nivel del cargo",
                    "Nivel del cargo (1 = entrada, 5 = alta dirección)", "Salario mensual promedio (USD)")
        ax.set_ylim(0, nivel.max() * 1.15)
        ax.yaxis.set_major_formatter(FORMATO_DOLARES)
        st.pyplot(fig, alt="Barras del salario mensual promedio en cada nivel del cargo, del 1 al 5")
        st.caption("El salario mensual promedio sube en cada nivel del cargo.")

st.divider()
st.caption(
    "Carlos Roldán Angulo Pérez · Programación para el análisis de datos · Maestría en Ciencia de "
    "Datos y Analítica · UNAD · Diciembre de 2026"
)
plt.close("all")

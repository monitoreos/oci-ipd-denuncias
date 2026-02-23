import streamlit as st
import matplotlib.pyplot as plt
import pandas as pd
from datetime import datetime


# ======================================================
# CONFIGURACIÓN GENERAL
# ======================================================
st.set_page_config(
    page_title="OCI IPD – Gestión de Denuncias",
    layout="wide"
)

# ======================================================
# SIDEBAR – MÓDULOS
# ======================================================
st.sidebar.title("📂 Módulos")

modulo = st.sidebar.radio(
    "Seleccione un módulo:",
    [
        "Inicio / Contexto",
        "Caracterización del ingreso de expedientes",
        "Control de Plazos y Alertas"
    ]
)

# ======================================================
# FUNCIÓN DE CARGA
# ======================================================
def cargar_datos(archivo):
    if archivo.name.endswith(".csv"):
        return pd.read_csv(archivo)
    else:
        return pd.read_excel(archivo)

# ======================================================
# MÓDULO 1 – INICIO / CONTEXTO
# ======================================================
if modulo == "Inicio / Contexto":

    st.title("📊 Dashboard del Servicio de Gestión de Denuncias – OCI IPD")

    st.markdown("""
    Este dashboard permite al **Jefe del Órgano de Control Institucional**
    realizar el **seguimiento integral del Servicio de Atención de Denuncias**,
    controlando **plazos, carga operativa y riesgos de incumplimiento**.
    """)

    archivo = st.file_uploader(
        "📁 Suba el archivo de denuncias (Excel o CSV)",
        type=["xlsx", "csv"]
    )

    if archivo:
        df = cargar_datos(archivo)

        # Fechas
        df["FECHA DE RECEPCIÓN"] = pd.to_datetime(df["FECHA DE RECEPCIÓN"], errors="coerce")
        hoy = pd.to_datetime(datetime.today().date())
        df["DIAS_RECEPCION"] = (hoy - df["FECHA DE RECEPCIÓN"]).dt.days

        # Alerta normativa
        def alerta(row):
            if row["DIAS_RECEPCION"] <= 20:
                return "🟢 En plazo"
            elif row["DIAS_RECEPCION"] <= 30:
                return "🟡 Plazo próximo a vencerse"
            else:
                return "🔴 Evaluación prolongada"

        df["ALERTA RECEPCIÓN"] = df.apply(alerta, axis=1)

        df["AÑO"] = df["FECHA DE RECEPCIÓN"].dt.year

        st.session_state["df"] = df

        # KPIs GLOBAL
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("📄 Total denuncias", len(df))
        c2.metric("🟢 En plazo", (df["ALERTA RECEPCIÓN"] == "🟢 En plazo").sum())
        c3.metric(
    "🟡 Plazo próximo a vencerse", (df["ALERTA RECEPCIÓN"] == "🟡 Plazo próximo a vencerse").sum())

        c4.metric("🔴 Evaluación prolongada",(df["ALERTA RECEPCIÓN"] == "🔴 Evaluación prolongada").sum())

        st.success("Archivo cargado correctamente")

# ======================================================
# FILTROS (SOLO SI HAY DATA)
# ======================================================
df = st.session_state.get("df")

if df is not None:
    st.sidebar.markdown("---")
    st.sidebar.subheader("🔎 Filtros")

    anio = st.sidebar.selectbox("Año de recepción", sorted(df["AÑO"].dropna().unique()))
    canal = st.sidebar.multiselect("Canal de recepción", df["CANAL DE RECEPCIÓN"].unique())
    entidad = st.sidebar.multiselect("Entidad denunciada", df["ENTIDAD DENUNCIADA"].unique())
    auditor = st.sidebar.multiselect("Auditor responsable", df["NOMBRE DEL AUDITOR"].unique())

    df_f = df[df["AÑO"] == anio]

    if canal:
        df_f = df_f[df_f["CANAL DE RECEPCIÓN"].isin(canal)]
    if entidad:
        df_f = df_f[df_f["ENTIDAD DENUNCIADA"].isin(entidad)]
    if auditor:
        df_f = df_f[df_f["NOMBRE DEL AUDITOR"].isin(auditor)]

# ======================================================
# MÓDULO 2 – ANÁLISIS DESCRIPTIVO
# ======================================================
if modulo == "Caracterización del ingreso de expedientes" and df is not None:

    st.header("📥 Caracterización del ingreso de expedientes")

    c1, c2, c3 = st.columns(3)
    c1.metric("Total expedientes", len(df_f))
    c2.metric("Entidades denunciadas", df_f["ENTIDAD DENUNCIADA"].nunique())
    c3.metric("Auditores", df_f["NOMBRE DEL AUDITOR"].nunique())

    st.subheader("Distribución por canal")
    st.bar_chart(df_f["CANAL DE RECEPCIÓN"].value_counts())


# ======================================================
# MÓDULO 4 – CONTROL DE PLAZOS Y ALERTAS
# ======================================================
if modulo == "Control de Plazos y Alertas" and df is not None:

    st.header("🚦 Control de Plazos – Recepción")

    

    



    













    
    def normalizar_estados_etapas(row):

        estado_recep = str(row["ESTADO/RESULTADO ETAPA RECEPCIÓN"]).upper().strip()
        estado_eval = str(row["ESTADO/RESULTADO ETAPA EVALUACIÓN"]).upper().strip()

        # --- ETAPA RECEPCIÓN ---
        etapa_recepcion = estado_recep

        # --- ETAPA EVALUACIÓN ---
        if estado_recep == "EN PROCESO":
            estado_evaluacion = "PENDIENTE DE INICIO"

        elif estado_recep == "NO ADMITIDO":
            estado_evaluacion = "NO APLICA - DENUNCIA NO ADMITIDA"

        elif estado_recep == "DERIVADO":
            estado_evaluacion = "NO APLICA - DERIVADO A OTRA UO"

        else:
            estado_evaluacion = estado_eval

        return pd.Series([etapa_recepcion, estado_evaluacion])
    
    


    df_f[["ESTADO ETAPA RECEPCIÓN", "ESTADO ETAPA EVALUACIÓN"]] = df_f.apply(
        normalizar_estados_etapas, axis=1
    )




 
    



    













    def calcular_estado_general(row):

        estado_recep = row["ESTADO ETAPA RECEPCIÓN"]
        estado_eval = row["ESTADO ETAPA EVALUACIÓN"]

        # 1️⃣ Todo lo que sea conclusión en cualquier etapa
        if estado_recep in ["NO ADMITIDO", "DERIVADO"]:
            return "CONCLUIDO / ATENDIDO"

        if estado_eval.startswith("CONCLUIDO"):
            return "CONCLUIDO / ATENDIDO"

        # 2️⃣ Casos aún en trámite
        if estado_recep == "EN PROCESO":
            return "EN PROCESO"

        if estado_eval in ["PENDIENTE DE INICIO", "EN PROCESO"]:
            return "EN PROCESO"

        # 3️⃣ Fallback seguro
        return "EN PROCESO"

    df_f["ESTADO GENERAL"] = df_f.apply(calcular_estado_general, axis=1)



    def dias_habiles(inicio, fin):
        if pd.isna(inicio):
            return None
        if pd.isna(fin):
            fin = pd.Timestamp.today()
        return len(pd.bdate_range(inicio, fin))


    def alerta_recepcion(dias):
        if dias is None:
            return None
        elif dias <= 20:
            return "🟢 Dentro de plazo"
        elif dias <= 30:
            return "🟡 Próximo a vencer"
        else:
            return "🔴 Recepción prolongada"







    def calcular_dias_habiles_recepcion(row):

        estado = row["ESTADO ETAPA RECEPCIÓN"]

        # Caso 1: Si ya existe fecha del documento de recepción → detener conteo
        if pd.notna(row["FECHA DOC RESULTANTE ET. RECEPCIÓN"]):
            return dias_habiles(
                row["FECHA DE RECEPCIÓN"],
                row["FECHA DOC RESULTANTE ET. RECEPCIÓN"]
            )

        # Caso 2: Si la recepción ya no está en proceso → detener conteo en hoy
        if estado in ["ADMITIDO", "NO ADMITIDO", "DERIVADO"]:
            return dias_habiles(
                row["FECHA DE RECEPCIÓN"],
                pd.Timestamp.today()
            )

        # Caso 3: Recepción EN PROCESO → seguir contando
        if estado == "EN PROCESO":
            return dias_habiles(
                row["FECHA DE RECEPCIÓN"],
                pd.Timestamp.today()
            )

        return None

    df_f["DIAS HABILES RECEPCIÓN"] = df_f.apply(
        calcular_dias_habiles_recepcion, axis=1
    )

    def calcular_alerta_recepcion_condicional(row):

        # Solo se evalúa alerta si recepción está EN PROCESO
        if row["ESTADO ETAPA RECEPCIÓN"] != "EN PROCESO":
            return "CERRADO"

        return alerta_recepcion(row["DIAS HABILES RECEPCIÓN"])


    df_f["ALERTA RECEPCIÓN"] = df_f.apply(
        calcular_alerta_recepcion_condicional,
        axis=1
    )






    # ======================================================
# KPIs – CONTROL DE PLAZOS (ETAPA RECEPCIÓN)
# ======================================================

# Dataset base: solo recepción EN PROCESO
    df_recepcion_activa = df_f[df_f["ESTADO ETAPA RECEPCIÓN"] == "EN PROCESO"]

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "📂 Recepciones activas",
        len(df_recepcion_activa)
    )

    c2.metric(
        "🟢 Recepciones dentro de plazo",
        (df_recepcion_activa["ALERTA RECEPCIÓN"] == "🟢 Dentro de plazo").sum()
    )

    c3.metric(
        "🟡 Recepciones próximas a vencer",
        (df_recepcion_activa["ALERTA RECEPCIÓN"] == "🟡 Próximo a vencer").sum()
    )

    c4.metric(
        "🔴 Recepciones prolongadas",
        (df_recepcion_activa["ALERTA RECEPCIÓN"] == "🔴 Recepción prolongada").sum()
    )

    st.markdown("---")








 # ======================================================
    # TEXTO + GRÁFICO (MISMA FILA)
    # ======================================================
    col_texto, col_grafico = st.columns([2, 1])

    # ===== COLUMNA IZQUIERDA: TEXTO (NO SE MODIFICA) =====
    with col_texto:
        st.markdown("""
        ### 🧭 Interpretación de indicadores – Etapa Recepción

        Los indicadores y alertas mostrados en este módulo tienen carácter **informativo y operativo**, 
        y permiten identificar la permanencia de los expedientes en la etapa de recepción, 
        para efectos de **seguimiento, alerta temprana y priorización operativa**.

        **Umbrales utilizados:**

        - 🟢 **Dentro de plazo**:  
          Expedientes con hasta **20 días hábiles** en etapa de recepción.

        - 🟡 **Próximo a vencer**:  
          Expedientes con **21 a 30 días hábiles** en etapa de recepción.

        - 🔴 **Recepción prolongada**:  
          Expedientes con **más de 30 días hábiles** en etapa de recepción.

        
        """)

    # ===== COLUMNA DERECHA: SOLO EL GRÁFICO =====
    with col_grafico:
        st.markdown("### 📊 Distrib. de alertas – Etapa Recepción")

        conteo = (
            df_recepcion_activa["ALERTA RECEPCIÓN"]
            .value_counts()
        .reindex(
            [
                "🟢 Dentro de plazo",
                "🟡 Próximo a vencer",
                "🔴 Recepción prolongada"
            ],
            fill_value=0
        )
        )

        # Eliminar categorías sin casos
        conteo = conteo[conteo > 0]

        

        fig, ax = plt.subplots(figsize=(4, 4))

        # Mapeo limpio de etiquetas (sin emojis)
        labels_map = {
            "🟢 Dentro de plazo": "Dentro de plazo",
            "🟡 Próximo a vencer": "Próximo a vencer",
            "🔴 Recepción prolongada": "Recepción prolongada"
        }

        


        # 🎨 Mapa de colores institucional por alerta
        color_map = {
            "🟢 Dentro de plazo": "#2ecc71",
            "🟡 Próximo a vencer": "#f1c40f",
            "🔴 Recepción prolongada": "#e74c3c"
        }

        colors = [color_map[i] for i in conteo.index]

        ax.pie(
            conteo.values,
            labels=[labels_map[i] for i in conteo.index],
            autopct="%1.0f%%",
            startangle=90,
            colors=colors,
            wedgeprops={"edgecolor": "white", "linewidth": 1}
        )






        ax.axis("equal")
        st.pyplot(fig)



        st.markdown("---")
        

















  

    def calcular_dias_habiles_evaluacion(row):

        # 1️⃣ Si no corresponde evaluación, no hay días
        if row["ESTADO ETAPA EVALUACIÓN"] in [
            "PENDIENTE DE INICIO",
            "NO APLICA - DENUNCIA NO ADMITIDA",
            "NO APLICA - DERIVADO A OTRA UO",
            "NO APLICA"
        ]:
            return None

        # 2️⃣ Fecha de inicio = día siguiente a cierre de recepción
        if pd.notna(row["FECHA DOC RESULTANTE ET. RECEPCIÓN"]):
            inicio = row["FECHA DOC RESULTANTE ET. RECEPCIÓN"] + pd.Timedelta(days=1)
        else:
            return None

        # 3️⃣ Fecha fin
        fin = row["FECHA DOC RESULTANTE ETAP. EVAL."]
        if pd.isna(fin):
            fin = pd.Timestamp.today()

        return dias_habiles(inicio, fin)


    df_f["DIAS HABILES EVALUACIÓN"] = df_f.apply(
        calcular_dias_habiles_evaluacion, axis=1
    )




    


    def alerta_evaluacion(dias):
        if dias is None:
            return None
        elif dias <= 60:
            return "🟢 Evaluación dentro de plazo"
        elif dias <= 80:
            return "🟡 Evaluación próxima a vencer"
        else:
            return "🔴 Evaluación prolongada"
        





    def calcular_alerta_evaluacion(row):

        # 0️⃣ Si la columna no existe, no evaluar
        if "DIAS HABILES EVALUACIÓN" not in row:
            return "NO APLICA"

        # 1️⃣ Si el expediente ya está concluido
        if row["ESTADO GENERAL"] == "CONCLUIDO / ATENDIDO":
            return "NO APLICA"

        # 2️⃣ Si la evaluación no corresponde
        if row["ESTADO ETAPA EVALUACIÓN"] in [
            "PENDIENTE DE INICIO",
            "NO APLICA - DENUNCIA NO ADMITIDA",
            "NO APLICA - DERIVADO A OTRA UO",
            "NO APLICA"
        ]:
            return "NO APLICA"

        # 3️⃣ Evaluación real
        dias = row["DIAS HABILES EVALUACIÓN"]
        if dias is None:
            return "NO APLICA"

        return alerta_evaluacion(dias)


    df_f["ALERTA EVALUACIÓN"] = df_f.apply(calcular_alerta_evaluacion, axis=1)



    # ======================================================
    # DATASET BASE – ETAPA EVALUACIÓN (ACTIVA)
    # ======================================================
    df_evaluacion_activa = df_f[
        (df_f["ALERTA EVALUACIÓN"] != "NO APLICA") &
        (df_f["ESTADO GENERAL"] != "CONCLUIDO / ATENDIDO")
    ]



    st.header("🚦 Control de Plazos – Evaluación")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
            "📂 Evaluaciones activas",
            len(df_evaluacion_activa)
        )

    c2.metric(
            "🟢 Evaluaciones dentro de plazo",
            (df_evaluacion_activa["ALERTA EVALUACIÓN"] == "🟢 Evaluación dentro de plazo").sum()
        )

    c3.metric(
            "🟡 Evaluaciones próximas a vencer",
            (df_evaluacion_activa["ALERTA EVALUACIÓN"] == "🟡 Evaluación próxima a vencer").sum()
        )

    c4.metric(
            "🔴 Evaluaciones prolongadas",
            (df_evaluacion_activa["ALERTA EVALUACIÓN"] == "🔴 Evaluación prolongada").sum()
        )




    st.markdown("---")

    col_texto_eval, col_grafico_eval = st.columns([2, 1])

    with col_texto_eval:
        st.markdown("""
            ### 🧭 Interpretación de indicadores – Etapa Evaluación

            Esta etapa mide el tiempo de análisis de las denuncias **admitidas**,
            y constituye un punto crítico de control para la gestión del riesgo
            institucional.

            **Umbrales utilizados:**

            - 🟢 **Dentro de plazo**:  
            Hasta **60 días hábiles**.

            - 🟡 **Próximo a vencer**:  
            Entre **61 y 80 días hábiles**.

            - 🔴 **Evaluación prolongada**:  
            Más de **80 días hábiles**.

            
            """)

        with col_grafico_eval:
            st.markdown("### 📊 Distrib. de alertas - Etapa Evaluación")

            conteo_eval = (
                df_evaluacion_activa["ALERTA EVALUACIÓN"]
                .value_counts()
                .reindex(
                    [
                        "🟢 Evaluación dentro de plazo",
                        "🟡 Evaluación próxima a vencer",
                        "🔴 Evaluación prolongada"
                    ],
                    fill_value=0
                )
            )

            conteo_eval = conteo_eval[conteo_eval > 0]

            fig, ax = plt.subplots(figsize=(4, 4))

            labels_map = {
                "🟢 Evaluación dentro de plazo": "Dentro de plazo",
                "🟡 Evaluación próxima a vencer": "Próxima a vencer",
                "🔴 Evaluación prolongada": "Evaluación prolongada"
            }





            # 🎨 Mapeo limpio de etiquetas (sin emojis)
            labels_map_eval = {
                "🟢 Evaluación dentro de plazo": "Dentro de plazo",
                "🟡 Evaluación próxima a vencer": "Próxima a vencer",
                "🔴 Evaluación prolongada": "Evaluación prolongada"
            }

            # 🎨 Mapa de colores institucional por alerta
            color_map_eval = {
                "🟢 Evaluación dentro de plazo": "#2ecc71",   # Verde
                "🟡 Evaluación próxima a vencer": "#f1c40f",  # Amarillo
                "🔴 Evaluación prolongada": "#e74c3c"         # Rojo
            }

            # Lista dinámica según categorías presentes
            colors_eval = [color_map_eval[i] for i in conteo_eval.index]

            ax.pie(
                conteo_eval.values,
                labels=[labels_map_eval[i] for i in conteo_eval.index],
                autopct="%1.0f%%",
                startangle=90,
                colors=colors_eval,
                wedgeprops={"edgecolor": "white", "linewidth": 1}
            )













            ax.axis("equal")
            st.pyplot(fig)
    










    # =========================
    # ALERTAS SOLO PARA VISUALIZACIÓN
    # =========================
    df_f["ALERTA EVALUACIÓN VISUAL"] = df_f["ALERTA EVALUACIÓN"].map({
        "NO APLICA": "⚪ No aplica",
        "PENDIENTE DE INICIO": "🔵 Pendiente de inicio",
        "🟢 Evaluación dentro de plazo": "🟢 Dentro de plazo",
        "🟡 Evaluación próxima a vencer": "🟡 Próxima a vencer",
        "🔴 Evaluación prolongada": "🔴 Evaluación prolongada"
    })





    st.subheader("📊 Resumen por auditor - Etapa Recepción")

    resumen_auditor = (
        df_f.groupby("NOMBRE DEL AUDITOR")
        .agg(
            Recepcion_en_plazo=("ALERTA RECEPCIÓN", lambda x: (x == "🟢 Dentro de plazo").sum()),
            Recepcion_proxima_vencer=("ALERTA RECEPCIÓN", lambda x: (x == "🟡 Próximo a vencer").sum()),
            Recepcion_prolongada=("ALERTA RECEPCIÓN", lambda x: (x == "🔴 Recepción prolongada").sum())
        )
        .reset_index()
    )
    

    st.dataframe(resumen_auditor, use_container_width=True)





    st.subheader("📊 Resumen por auditor – Etapa Evaluación")

    resumen_evaluacion_auditor = (
        df_f.groupby("NOMBRE DEL AUDITOR")
        .agg(
            
            Dentro_de_plazo=("ALERTA EVALUACIÓN", lambda x: (x == "🟢 Evaluación dentro de plazo").sum()),
            Proximo_a_vencer=("ALERTA EVALUACIÓN", lambda x: (x == "🟡 Evaluación próxima a vencer").sum()),
            Evaluacion_prolongada=("ALERTA EVALUACIÓN", lambda x: (x == "🔴 Evaluación prolongada").sum())
        )
        .reset_index()
    )

    st.dataframe(resumen_evaluacion_auditor, use_container_width=True)





    st.subheader("📄 Detalle de expedientes")

    st.dataframe(
        df_f.sort_values("DIAS HABILES RECEPCIÓN", ascending=False)[
            [
                "EXPEDIENTE",
                "ENTIDAD DENUNCIADA",
                "NOMBRE DEL AUDITOR",
                "ESTADO ETAPA RECEPCIÓN",
                "ESTADO ETAPA EVALUACIÓN",
                "ESTADO GENERAL",
                "DIAS HABILES RECEPCIÓN",
                "ALERTA RECEPCIÓN",
                "DIAS HABILES EVALUACIÓN",
                "ALERTA EVALUACIÓN VISUAL"
            ]
        ],
        use_container_width=True
    )
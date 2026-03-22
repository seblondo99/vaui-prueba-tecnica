from orquestador2.step import Step
import sqlite3
import pandas as pd
from datetime import datetime


class ProcesarTasas(Step):

    def ejecutar(self):
        log = self.getLog()
        log.info("Iniciando procesamiento de tasas...")

        cfg = self.getGlobalConfiguration()
        db_path = cfg.get("db_path")

        conn = sqlite3.connect(db_path)

        # Leer obligaciones
        df_obl = pd.read_sql_query("SELECT * FROM obligaciones", conn)

        # Leer tasas
        df_tasas = pd.read_sql_query("SELECT * FROM tasas", conn)

        # Normalizar nombres
        df_obl.columns = df_obl.columns.str.lower().str.strip()
        df_tasas.columns = df_tasas.columns.str.lower().str.strip()

        # Renombrar columna para que coincida con obligaciones
        df_tasas = df_tasas.rename(columns={
            "calificacion_riesgos": "calificacion_riesgo"
        })

        # Asegurar tipos consistentes (todo string)
        df_obl["cod_segmento"] = df_obl["cod_segmento"].astype(str)
        df_obl["cod_subsegmento"] = df_obl["cod_subsegmento"].astype(str)
        df_obl["calificacion_riesgo"] = df_obl["calificacion_riesgo"].astype(str)

        df_tasas["cod_segmento"] = df_tasas["cod_segmento"].astype(str)
        df_tasas["cod_subsegmento"] = df_tasas["cod_subsegmento"].astype(str)
        df_tasas["calificacion_riesgo"] = df_tasas["calificacion_riesgo"].astype(str)

        # Merge
        df = df_obl.merge(
            df_tasas,
            on=["cod_segmento", "cod_subsegmento", "calificacion_riesgo"],
            how="left"
        )

        # Seleccionar tasa según producto
        def seleccionar_tasa(row):
            prod = row["producto"]
            if pd.isnull(prod):
                return None
            col = f"tasa_{prod}"
            return row[col] if col in row and pd.notnull(row[col]) else None

        df["tasa"] = df.apply(seleccionar_tasa, axis=1)

        # Calcular valor final
        df["valor_final"] = df["valor_inicial"] * (1 + df["tasa"])

        # Agregar fecha del proceso
        fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        df["fecha_proceso"] = fecha

        # Seleccionar columnas para histórico
        df_hist = df[[
            "radicado",
            "num_documento",
            "producto",
            "valor_inicial",
            "tasa",
            "valor_final",
            "fecha_proceso"
        ]]

        # Insertar en histórico
        df_hist.to_sql("historico_resultados", conn, if_exists="append", index=False)

        conn.close()
        log.info("Procesamiento de tasas finalizado correctamente.")
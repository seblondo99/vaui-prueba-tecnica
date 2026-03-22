from orquestador2.step import Step
import sqlite3
import pandas as pd


class CargarObligaciones(Step):

    def ejecutar(self):
        log = self.getLog()
        log.info("Cargando obligaciones...")

        cfg_global = self.getGlobalConfiguration()
        db_path = cfg_global.get("db_path")
        ruta_excel = cfg_global.get("ruta_obligaciones")

        # Leer Excel
        df = pd.read_excel(ruta_excel)

        # Normalizar nombres de columnas
        df.columns = df.columns.str.lower().str.strip()

        # Función para mapear id_producto → producto normalizado
        def obtener_nombre_producto(valor):
            if not isinstance(valor, str):
                return None

            v = valor.lower()

            if "cartera" in v:
                return "cartera"
            if "tarjeta" in v:
                return "tarjeta"
            if "operacion" in v or "especifica" in v:
                return "operacion_especifica"
            if "hipotec" in v:
                return "hipotecario"
            if "leasing" in v:
                return "leasing"
            if "sufi" in v:
                return "sufi"
            if "factor" in v:
                return "factoring"

            return None

        # Crear columna producto
        df["producto"] = df["id_producto"].apply(obtener_nombre_producto)

        # Renombrar columnas según tu tabla SQL
        df = df.rename(columns={
            "cod_segm_tasa": "cod_segmento",
            "cod_subsegm_tasa": "cod_subsegmento",
            "cal_interna_tasa": "calificacion_riesgo",
            "cod_periodicidad": "periodicidad"
        })

        # Seleccionar columnas en el orden correcto
        columnas = [
            "radicado",
            "num_documento",
            "cod_segmento",
            "cod_subsegmento",
            "calificacion_riesgo",
            "id_producto",
            "producto",
            "valor_inicial",
            "fecha_desembolso",
            "plazo",
            "periodicidad",
            "saldo_deuda",
            "modalidad",
            "tipo_plazo"
        ]

        df = df[columnas]

        # Insertar en SQLite
        conn = sqlite3.connect(db_path)
        df.to_sql("obligaciones", conn, if_exists="append", index=False)
        conn.close()

        log.info("Carga de obligaciones finalizada correctamente.")

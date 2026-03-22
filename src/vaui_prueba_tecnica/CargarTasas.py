from orquestador2.step import Step
import sqlite3
import pandas as pd


class CargarTasas(Step):

    def ejecutar(self):
        log = self.getLog()
        log.info("Iniciando carga de tasas...")

        cfg_global = self.getGlobalConfiguration()

        db_path = cfg_global.get("db_path")
        ruta_tasas = r"C:\Users\seblondo\Documents\Prueba tecnica\tasas_productos.xlsx"

        log.info(f"Base de datos: {db_path}")
        log.info(f"Archivo tasas: {ruta_tasas}")

        # Leer Excel (primera hoja)
        df = pd.read_excel(ruta_tasas, sheet_name=0)

        # Conexión a SQLite
        conn = sqlite3.connect(db_path)

        # Columnas EXACTAS de tu tabla tasas
        columnas = [
            "cod_segmento",
            "segmento",
            "cod_subsegmento",
            "calificacion_riesgos",
            "tasa_cartera",
            "tasa_operacion_especifica",
            "tasa_hipotecario",
            "tasa_leasing",
            "tasa_sufi",
            "tasa_factoring",
            "tasa_tarjeta"
        ]

        df[columnas].to_sql("tasas", conn, if_exists="append", index=False)

        conn.close()

        log.info("Carga de tasas finalizada correctamente.")

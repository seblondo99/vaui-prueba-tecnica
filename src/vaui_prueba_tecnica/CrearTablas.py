from orquestador2.step import Step
import os
import sqlite3

class CrearTablas(Step):

    def ejecutar(self):
        log = self.getLog()
        log.info("Iniciando creación de tablas...")

        cfg = self.getStepConfig()
        db_path = self.getGlobalConfiguration().get("db_path")

        base = self.getFolderPath()
        log.info(f"FOLDER PATH DETECTADO POR ORQUESTADOR: {base}")

        sql_folder = os.path.join(
            base,
            "sql",
            cfg["carpeta"]
        )

        sql_folder = os.path.abspath(sql_folder)

        log.info(f"Ejecutando SQL desde: {sql_folder}")
        log.info(f"Base de datos: {db_path}")

        # Ejecutar SQL con SQLite (NO con Helper)
        self.ejecutar_sql_sqlite(sql_folder, db_path)

        log.info("Tablas creadas correctamente.")

    def ejecutar_sql_sqlite(self, folder, db_path):
        log = self.getLog()

        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        for file in sorted(os.listdir(folder)):
            if file.endswith(".sql"):
                path = os.path.join(folder, file)
                log.info(f"Ejecutando archivo SQL: {path}")

                with open(path, "r", encoding="utf-8") as f:
                    sql = f.read()

                try:
                    cursor.executescript(sql)
                    conn.commit()
                except Exception as e:
                    log.error(f"Error ejecutando {file}: {e}")
                    conn.rollback()
                    raise e

        conn.close()

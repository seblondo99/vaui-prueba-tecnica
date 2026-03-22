from orquestador2.step import Step
import sqlite3
from datetime import datetime
from vaui_prueba_tecnica.validador.control import Control
from vaui_prueba_tecnica.validador.validador import Validador


class ValidarHistorico(Step):

    def ejecutar(self):
        log = self.getLog()
        log.info("Iniciando validaciones del histórico...")

        cfg_global = self.getGlobalConfiguration()
        db_path = cfg_global.get("db_path")

        conn = sqlite3.connect(db_path)

        # Fecha del proceso actual
        fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        val = Validador(conn, fecha)

        # CONTROLES

        val.agregar(Control(
            "duplicados",
            "Cantidad de radicados duplicados",
            """
            SELECT COUNT(*) - COUNT(DISTINCT radicado)
            FROM historico_resultados
            WHERE fecha_proceso = :fecha
            """
        ))

        val.agregar(Control(
            "nulos",
            "Cantidad de valores nulos en valor_final",
            """
            SELECT COUNT(*)
            FROM historico_resultados
            WHERE fecha_proceso = :fecha
              AND valor_final IS NULL
            """
        ))

        val.agregar(Control(
            "negativos",
            "Cantidad de valores negativos en valor_final",
            """
            SELECT COUNT(*)
            FROM historico_resultados
            WHERE fecha_proceso = :fecha
              AND valor_final < 0
            """
        ))

        val.agregar(Control(
            "intervalo",
            "Valores fuera del rango permitido (0 - 1,000,000)",
            """
            SELECT COUNT(*)
            FROM historico_resultados
            WHERE fecha_proceso = :fecha
              AND (valor_final < 0 OR valor_final > 1000000)
            """
        ))

        val.agregar(Control(
            "productos_validos",
            "Productos no válidos",
            """
            SELECT COUNT(*)
            FROM historico_resultados
            WHERE fecha_proceso = :fecha
              AND producto NOT IN (
                'cartera','tarjeta','operacion_especifica',
                'hipotecario','leasing','sufi','factoring'
              )
            """
        ))

        # TENDENCIAS

        val.agregar(Control(
            "tendencia_registros",
            "Diferencia de registros vs ejecución anterior",
            """
            WITH actual AS (
                SELECT COUNT(*) AS total
                FROM historico_resultados
                WHERE fecha_proceso = :fecha
            ),
            anterior AS (
                SELECT COUNT(*) AS total
                FROM historico_resultados
                WHERE fecha_proceso < :fecha
                ORDER BY fecha_proceso DESC
                LIMIT 1
            )
            SELECT actual.total - anterior.total FROM actual, anterior
            """
        ))

        val.agregar(Control(
            "tendencia_tasa",
            "Cambio en tasa promedio vs ejecución anterior",
            """
            WITH actual AS (
                SELECT AVG(tasa) AS prom
                FROM historico_resultados
                WHERE fecha_proceso = :fecha
            ),
            anterior AS (
                SELECT AVG(tasa) AS prom
                FROM historico_resultados
                WHERE fecha_proceso < :fecha
                ORDER BY fecha_proceso DESC
                LIMIT 1
            )
            SELECT actual.prom - anterior.prom FROM actual, anterior
            """
        ))

        # CONSISTENCIA

        val.agregar(Control(
            "sin_tasa",
            "Obligaciones sin tasa asignada",
            """
            SELECT COUNT(*)
            FROM historico_resultados
            WHERE fecha_proceso = :fecha
              AND tasa IS NULL
            """
        ))

        # OUTLIERS
    
        val.agregar(Control(
        "outliers_valor_final",
        "Valores finales por encima del percentil 99",
        """
        WITH ordered AS (
            SELECT 
                valor_final,
                ROW_NUMBER() OVER (ORDER BY valor_final) AS rn,
                COUNT(*) OVER () AS total
            FROM historico_resultados
            WHERE valor_final IS NOT NULL
        ),
        p99 AS (
            SELECT valor_final AS p99
            FROM ordered
            WHERE rn = CAST(total * 0.99 AS INTEGER)
        )
        SELECT COUNT(*)
        FROM historico_resultados, p99
        WHERE fecha_proceso = :fecha
        AND valor_final > p99.p99;
        """
    ))

        # Ejecutar controles
        resultados = val.ejecutar()

        # Guardar resultados
        cursor = conn.cursor()
        for r in resultados:
            cursor.execute("""
                INSERT INTO log_validaciones (fecha_proceso, control, descripcion, valor)
                VALUES (?, ?, ?, ?)
            """, (r["fecha"], r["control"], r["descripcion"], r["valor"]))

        conn.commit()
        conn.close()

        log.info("Validaciones finalizadas correctamente.")

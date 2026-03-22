class Control:
    def __init__(self, nombre, descripcion, consulta_sql):
        self.nombre = nombre
        self.descripcion = descripcion
        self.consulta_sql = consulta_sql

    def ejecutar(self, conn, fecha):
        cursor = conn.cursor()
        cursor.execute(self.consulta_sql, {"fecha": fecha})
        resultado = cursor.fetchone()[0]
        return resultado
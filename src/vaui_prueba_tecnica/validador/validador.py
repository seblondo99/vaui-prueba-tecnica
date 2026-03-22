class Validador:
    def __init__(self, conn, fecha):
        self.conn = conn
        self.fecha = fecha
        self.controles = []

    def agregar(self, control):
        self.controles.append(control)

    def ejecutar(self):
        resultados = []
        for c in self.controles:
            valor = c.ejecutar(self.conn, self.fecha)
            resultados.append({
                "fecha": self.fecha,
                "control": c.nombre,
                "descripcion": c.descripcion,
                "valor": valor
            })
        return resultados
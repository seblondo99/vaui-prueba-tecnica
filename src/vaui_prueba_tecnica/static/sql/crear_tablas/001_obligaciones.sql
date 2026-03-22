CREATE TABLE IF NOT EXISTS obligaciones (
    radicado TEXT,
    num_documento TEXT,
    cod_segmento TEXT,
    cod_subsegmento INTEGER,
    calificacion_riesgo TEXT,
    id_producto TEXT,
    producto TEXT,
    valor_inicial REAL,
    fecha_desembolso TEXT,
    plazo INTEGER,
    periodicidad TEXT,
    saldo_deuda REAL,
    modalidad TEXT,
    tipo_plazo TEXT
);


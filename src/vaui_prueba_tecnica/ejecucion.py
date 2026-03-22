# -*- coding: utf-8 -*-

"""
-----------------------------------------------------------------------------
-----------------------------------------------------------------------------
-- Equipo VAUI
-----------------------------------------------------------------------------
-- Fecha Creación: 20260321
-- Última Fecha Modificación: 20260321
-- Autores: seblondo
-- Últimos Autores: seblondo
-- Descripción: Script de ejecución de la rutina
-----------------------------------------------------------------------------
-----------------------------------------------------------------------------
"""
from orquestador2.orquestador2 import Orchestrator
import argparse
import os

from vaui_prueba_tecnica.CrearTablas import CrearTablas
from vaui_prueba_tecnica.CargarObligaciones import CargarObligaciones
from vaui_prueba_tecnica.CargarTasas import CargarTasas
from vaui_prueba_tecnica.ProcesarTasas import ProcesarTasas
from vaui_prueba_tecnica.ValidarHistorico import ValidarHistorico

# --- argumentos (igual que antes) ---
parser = argparse.ArgumentParser(description='Orq 2 prueba tecnica')
parser.add_argument('-y', '--kwargs_year', type=int)
parser.add_argument('-m', '--kwargs_month', type=int)
parser.add_argument('-d', '--kwargs_day', type=int)
parser.add_argument('-zp', '--zona_procesamiento', type=str)
parser.add_argument('-lt', '--log_type', type=str, default='')
parser.add_argument('-pl', '--porcentaje_limit', type=int, default=100)

args = parser.parse_args()
kw = {k: w for k, w in vars(args).items() if w}
kw["log_type"] = args.log_type
kw["porcentaje_limit"] = args.porcentaje_limit

# --- manejo de logs (igual que antes) ---
if kw["log_type"] in ["cmp", "est"]:
    if not os.path.exists(os.path.join(os.getcwd(), "src")):
        print("No se encontró carpeta src...")
        exit()
    logs_path = os.path.join(os.getcwd(), "logs_calendarizacion")
else:
    logs_path = os.path.join(os.getcwd(), "logs")
    del kw["log_type"]
    del kw["porcentaje_limit"]

kw["log_path"] = logs_path

if not os.path.exists(logs_path):
    os.mkdir(logs_path)

# --- Steps del proceso ---
steps = [
    CrearTablas(**kw),
    CargarObligaciones(**kw),
    CargarTasas(**kw),
    ProcesarTasas(**kw),
    ValidarHistorico(**kw)
]

def main():
    orquestador = Orchestrator(
        "Orq 2 prueba tecnica",
        steps,
        skip_helpers=True,
        **kw
    )
    orquestador.ejecutar()

if __name__ == '__main__':
    main()


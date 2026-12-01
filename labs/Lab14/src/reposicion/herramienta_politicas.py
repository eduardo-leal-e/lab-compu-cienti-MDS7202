"""Herramienta que consulta las políticas internas (la escribe el equipo)."""

from typing import Annotated

from pydantic import Field

from src.reposicion.config import get_settings
from src.reposicion.contratos import (
    ErrorHerramienta,
    RespuestaPoliticas,
    ResultadoConsulta,
)
from src.reposicion.herramientas import herramienta_tipada
from src.reposicion.rag import consultar_politicas, contar_fragmentos
from src.reposicion.servicios import obtener_coleccion

# Su código aquí: agreguen a `Field` el largo mínimo (3) y máximo (200).
Consulta = Annotated[
    str,
    Field(min_length=3, max_length=200, description="Texto de la consulta."),
]


@herramienta_tipada  # Ya viene decorada: no la quiten.
def buscar_politicas(
    consultas: Annotated[list[Consulta], Field(min_length=1, max_length=5)],
) -> RespuestaPoliticas | ErrorHerramienta:
    # Su código aquí: reescriban este docstring. Es lo que el modelo lee para
    # decidir cuándo usar la herramienta y con qué argumentos.
    """Busca reglas internas antes de evaluar una reposición.

    Recibe de una a cinco consultas por llamada, por ejemplo ["cobertura merluza",
    "sustitución tomate"]. Devuelve fragmentos con su fuente o indica si faltan.
    """
    coleccion = obtener_coleccion()
    if not contar_fragmentos(coleccion):
        return ErrorHerramienta(
            tipo="sin_resultados",
            mensaje="La base de políticas está vacía: hay que ingerir los documentos.",
        )
    resultados = [
        ResultadoConsulta(
            consulta=q,
            fragmentos=consultar_politicas(
                coleccion, q, distancia_maxima=get_settings().distancia_maxima
            ),
        )
        for q in consultas
    ]
    faltantes = [r.consulta for r in resultados if not r.fragmentos]
    mensaje = (
        "Sin política relevante para: "
        + "; ".join(faltantes)
        + " No inventen una regla."
        if faltantes
        else "Todas las consultas encontraron políticas."
    )
    return RespuestaPoliticas(resultados=resultados, mensaje=mensaje)

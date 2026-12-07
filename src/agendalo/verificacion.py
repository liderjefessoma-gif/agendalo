def verificar(descripcion, obtenido, esperado):
    """Compara lo obtenido con lo esperado: imprime OK o lanza AssertionError con el detalle, y la prueba se detiene."""
    if obtenido != esperado:
        raise AssertionError(f"FALLA: {descripcion}. Se esperaba: {esperado}. Se obtuvo: {obtenido}.")

    print(f"OK: {descripcion}")

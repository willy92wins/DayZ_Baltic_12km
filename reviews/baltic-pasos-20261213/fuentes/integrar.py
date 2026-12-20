"""Reconstruye el relieve de Baltic Pasos a partir de la matriz de Riberas."""
import argparse
from hashlib import sha256
from pathlib import Path
import numpy as np

PADRE = "a93f3c2f063570348674bbcbcf31523bf390b72c892f9558f4735fe1aecb5f12"
FINAL = "b6d7b5525744402dbb098bb924b8412d16b2b10dce53cc8015da07ce1ec7615f"

def integrar(origen):
    terreno = np.load(origen, allow_pickle=False)
    if (terreno.shape != (2048, 2048) or terreno.dtype != np.dtype("<f4")
            or sha256(terreno.tobytes()).hexdigest() != PADRE):
        raise ValueError("Se necesita el relieve original del WRP 9f3aa731 de Riberas")
    archivo = Path(__file__).resolve().parents[1] / "evidencia" / "cambios.npz"
    with np.load(archivo, allow_pickle=False) as delta:
        nodos = delta["nodo"]
        if (nodos.shape != (255,) or np.unique(nodos).size != 255 or
                nodos.min() < 0 or nodos.max() >= terreno.size or
                not np.array_equal(terreno.flat[nodos], delta["antes"])):
            raise ValueError("El registro de cambios no corresponde al relieve original")
        terreno.flat[nodos] = delta["ahora"]
    if sha256(terreno.tobytes()).hexdigest() != FINAL:
        raise ValueError("El relieve reconstruido no coincide con el WRP 80950d3f")
    return terreno

if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("original", type=Path, help="matriz .npy del WRP 9f3aa731")
    args.add_argument("destino", type=Path, nargs="?", help="archivo .npy nuevo, opcional")
    opciones = args.parse_args()
    rejilla = integrar(opciones.original)
    if opciones.destino is not None:
        with opciones.destino.open("xb") as salida:
            np.save(salida, rejilla, allow_pickle=False)
    print("Relieve reconstruido y verificado", FINAL)

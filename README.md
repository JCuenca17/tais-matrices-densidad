# Diseño modular de software mediante matrices de densidad

Trabajo final de Tópicos Avanzados en Ingeniería de Software (UNSA, 2026-B), grupo LC.2.

El programa recibe las piezas de un sistema y las funciones que cumple cada una, y calcula en qué módulos conviene dividirlo con la matriz de densidad. Se prueba con cuatro casos del capítulo 7 de *Quantum Software Engineering* (Springer, 2022). Los tres algoritmos cuánticos se arman en Qiskit, divididos en módulos y de corrido, para compararlos en el simulador y en IBM Quantum.

| Caso | Responsable | Archivo |
|---|---|---|
| Deutsch | Alexander | `casos/deutsch.json` |
| Grover | Paulo | `casos/grover.json` |
| Teleportación | Gabriel | `casos/teleportacion.json` |
| Command | Klismann | `casos/command.json` |

Cálculo, circuitos e IBM: Jose Luis.

## Instalar

```bash
git clone https://github.com/JCuenca17/tais-matrices-densidad.git
cd tais-matrices-densidad
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Subir tu caso

1. Crea tu rama con `git checkout -b caso-<tucaso>`.
2. Copia `casos/plantilla.json` con el nombre de tu caso y llénalo. `casos/ejemplo.json` ya está resuelto.
3. Sube tu rama y abre un pull request.

Jose Luis ejecuta los casos con `cuadernos/ejecutar_caso.ipynb`.

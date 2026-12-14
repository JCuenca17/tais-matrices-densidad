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

Todos suben directo a `main`. Cada uno sube solo su archivo.

1. Copia `casos/ejemplo.json`, ponle el nombre de tu caso (está en la tabla de arriba) y llénalo.
2. En GitHub entra a la carpeta `casos`, elige **Add file > Upload files** y arrastra tu JSON.
3. Deja marcado **Commit directly to the main branch** y presiona **Commit changes**.

Si lo haces por consola, usa `git pull` antes de `git push`.

Jose Luis ejecuta los casos con `cuadernos/ejecutar_caso.ipynb`.

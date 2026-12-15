"""Comparación de los cuatro casos y figuras para el artículo.

    python comparacion.py [carpeta_extra_de_casos]

Toma los casos de casos/ (y, si se da, de una carpeta extra con casos aún no subidos),
los resultados del simulador (resultados/simulador.json) y del equipo real
(resultados/hardware.json), y escribe:
- resultados/comparacion.json
- resultados/figuras/matrices_densidad.png
- resultados/figuras/acierto_modular_vs_una_pieza.png
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from statistics import mean

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap

from modularidad import cargar_caso, laplaciana, matriz_densidad, mismos_modulos, modulos

RAIZ = Path(__file__).resolve().parent
RES = RAIZ / "resultados"
FIG = RES / "figuras"
CASOS = [("deutsch", "Deutsch"), ("grover", "Grover"), ("teleportacion", "Teleportación"), ("command", "Command")]

# Paleta (dataviz, valores de referencia): series 1 y 2, tinta y cuadrícula.
AZUL, NARANJA = "#257de0", "#f47230"
TINTA, TINTA_2, REJILLA, EJE = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
DIVERGENTE = LinearSegmentedColormap.from_list("div", ["#1757ac", "#84b9f3", "#efefef", "#f3a0a0", "#c42f30"])

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "text.color": TINTA,
                     "axes.labelcolor": TINTA_2, "xtick.color": TINTA_2, "ytick.color": TINTA_2,
                     "axes.edgecolor": EJE})


def _buscar(clave: str, extra: Path | None) -> Path | None:
    for carpeta in (RAIZ / "casos", extra):
        if carpeta and (carpeta / f"{clave}.json").exists():
            return carpeta / f"{clave}.json"
    return None


def parte_modularizacion(extra: Path | None) -> dict:
    salida = {}
    for clave, _ in CASOS:
        ruta = _buscar(clave, extra)
        if not ruta:
            salida[clave] = None
            continue
        datos = json.loads(ruta.read_text(encoding="utf-8"))
        if "caso" not in datos:  # formato distinto: se normaliza solo para leerlo
            datos["caso"] = clave.capitalize()
        esp = datos.get("modulos_esperados") or []
        if esp and isinstance(esp[0], dict):
            datos["modulos_esperados"] = [m.get("piezas", []) + m.get("funciones", []) for m in esp]
        tmp = RES / f"_tmp_{clave}.json"
        tmp.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
        caso = cargar_caso(tmp)
        tmp.unlink()
        obt = modulos(caso)
        salida[clave] = {
            "fuente": "repositorio" if ruta.parent == RAIZ / "casos" else "copia del Drive (aún no subida)",
            "piezas": len(caso.cajas), "funciones": len(caso.funciones), "relaciones": len(caso.relaciones),
            "suma_grados": int(np.trace(laplaciana(caso))),
            "modulos": obt, "n_modulos": len(obt),
            "coinciden_libro": mismos_modulos(obt, caso.modulos_esperados) if caso.modulos_esperados else None,
            "_caso": caso,
        }
    return salida


def parte_circuitos() -> dict:
    sim = json.loads((RES / "simulador.json").read_text(encoding="utf-8"))
    hw = json.loads((RES / "hardware.json").read_text(encoding="utf-8"))
    real = {(f["caso"], f["variante"], f["version"]): f for f in hw["filas"]}
    salida = {"equipo": hw["equipo"], "shots": hw["shots"], "trabajo": hw["id"], "fecha": hw["enviado"][:10],
              "uso_segundos": hw["uso_segundos"], "casos": {}}
    for clave in ("deutsch", "grover", "teleportacion"):
        fila = {}
        for version in ("modular", "una_pieza"):
            s = [f for f in sim["filas"] if f["caso"] == clave and f["version"] == version]
            r = [real[(f["caso"], f["variante"], version)] for f in s]
            fila[version] = {  # Deutsch: promedio de sus 4 funciones
                "profundidad": max(f["profundidad"] for f in r),  # compilado para el equipo real
                "compuertas_2q": max(f["compuertas_2q"] for f in r),
                "acierto_ideal": round(mean(f["acierto_ideal"] for f in s), 4),
                "acierto_ruido": round(mean(f["acierto_ruido"] for f in s), 4),
                "acierto_real": round(mean(f["acierto_hardware"] for f in r), 4),
            }
        salida["casos"][clave] = fila
    return salida


def figura_matrices(mod: dict) -> None:
    fig, ejes = plt.subplots(1, 4, figsize=(13, 3.6))
    for ax, (clave, titulo) in zip(ejes, CASOS):
        datos = mod[clave]
        if not datos:
            ax.set_axis_off()
            ax.text(0.5, 0.5, f"{titulo}\nPendiente:\nfalta el JSON del caso", ha="center", va="center",
                    color=TINTA_2, fontsize=10, transform=ax.transAxes)
            continue
        caso = datos["_caso"]
        lap = laplaciana(caso)  # misma escala de color en los cuatro paneles: valores de L
        ax.imshow(lap, cmap=DIVERGENTE, vmin=-2, vmax=2)
        etiquetas = [f"F{i + 1}" for i in range(len(caso.funciones))] + [f"S{i + 1}" for i in range(len(caso.cajas))]
        ax.set_xticks(range(len(etiquetas)), etiquetas, fontsize=7)
        ax.set_yticks(range(len(etiquetas)), etiquetas, fontsize=7)
        for i in range(len(lap)):
            for j in range(len(lap)):
                if lap[i, j]:
                    ax.text(j, i, f"{lap[i, j]:.0f}", ha="center", va="center", fontsize=7,
                            color="white" if abs(lap[i, j]) >= 2 else TINTA)
        ax.set_title(f"{titulo} · ρ = L / {datos['suma_grados']} · {datos['n_modulos']} módulos", fontsize=9)
        ax.tick_params(length=0)
        for lado in ax.spines.values():
            lado.set_visible(False)
    fig.text(0.5, 0.01, "Cada celda muestra el valor de L = D − A; la matriz de densidad es L dividida por la suma "
             "de grados. Azul: conexión (−1); rojo: grado en la diagonal.", ha="center", color=TINTA_2, fontsize=8)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(FIG / "matrices_densidad.png", dpi=300)
    plt.close(fig)


def figura_acierto(circ: dict) -> None:
    """Gráfico de puntos: el eje no empieza en cero, así que no se usan barras."""
    claves = [("teleportacion", "Teleportación"), ("grover", "Grover"), ("deutsch", "Deutsch")]
    fig, ejes = plt.subplots(1, 2, figsize=(8, 2.8), sharey=True)
    y = np.arange(len(claves))
    for ax, (campo, titulo) in zip(ejes, [("acierto_ruido", "Simulador con ruido (FakeTorino)"),
                                         ("acierto_real", f"Equipo real ({circ['equipo']})")]):
        for version, color, nombre, dy in [("modular", AZUL, "Modular", 0.14), ("una_pieza", NARANJA, "Una pieza", -0.14)]:
            vals = [circ["casos"][c][version][campo] * 100 for c, _ in claves]
            ax.scatter(vals, y + dy, s=60, color=color, edgecolor="white", linewidth=2, zorder=3, label=nombre)
            for v, yy in zip(vals, y + dy):
                ax.text(v - 0.25, yy, f"{v:.1f}", ha="right", va="center", fontsize=7.5, color=TINTA)
        ax.set_yticks(y, [t for _, t in claves])
        ax.set_xlim(89, 100.5)
        ax.set_ylim(-0.6, len(claves) - 0.4)
        ax.set_title(titulo, fontsize=9.5)
        ax.grid(axis="x", color=REJILLA, linewidth=0.8)
        ax.set_axisbelow(True)
        for lado in ("top", "right", "left"):
            ax.spines[lado].set_visible(False)
        ax.tick_params(length=0)
        ax.set_xlabel("Acierto (%)")
    mano, nombres = ejes[0].get_legend_handles_labels()
    fig.legend(mano, nombres, loc="upper center", ncol=2, frameon=False, fontsize=8.5, bbox_to_anchor=(0.5, 1.0))
    fig.text(0.5, 0.005, f"{circ['shots']} disparos por circuito; en Deutsch, promedio de sus cuatro funciones.",
             ha="center", color=TINTA_2, fontsize=7.5)
    fig.tight_layout(rect=(0, 0.04, 1, 0.9))
    fig.savefig(FIG / "acierto_modular_vs_una_pieza.png", dpi=300)
    plt.close(fig)


def main(extra: Path | None = None) -> dict:
    FIG.mkdir(parents=True, exist_ok=True)
    mod = parte_modularizacion(extra)
    circ = parte_circuitos()
    figura_matrices(mod)
    figura_acierto(circ)
    limpio = {k: ({kk: vv for kk, vv in v.items() if kk != "_caso"} if v else None) for k, v in mod.items()}
    salida = {"modularizacion": limpio, "circuitos": circ}
    (RES / "comparacion.json").write_text(json.dumps(salida, ensure_ascii=False, indent=2), encoding="utf-8")
    return salida


if __name__ == "__main__":
    r = main(Path(sys.argv[1]) if len(sys.argv) > 1 else None)
    for clave, v in r["modularizacion"].items():
        print(clave, "PENDIENTE" if not v else f"{v['piezas']}S {v['funciones']}F {v['relaciones']}rel "
              f"escala 1/{v['suma_grados']} {v['n_modulos']} módulos coinciden={v['coinciden_libro']} ({v['fuente']})")
    for clave, v in r["circuitos"]["casos"].items():
        print(clave, v)

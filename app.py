# app.py
# Calculadora de Índice de Masa Corporal (IMC) en Streamlit
# Autor: Generated for Sabino
from __future__ import annotations

import math
import textwrap
import datetime as dt
from typing import Tuple

import streamlit as st


# -------------------------
# Utilidades de dominio
# -------------------------
IMC_CATEGORIAS = [
    (0.0, 18.5, "Bajo peso"),
    (18.5, 25.0, "Peso normal"),
    (25.0, 30.0, "Sobrepeso"),
    (30.0, 35.0, "Obesidad I"),
    (35.0, 40.0, "Obesidad II"),
    (40.0, float("inf"), "Obesidad III"),
]


def calcular_imc(peso_kg: float, talla_m: float) -> float:
    """IMC = peso (kg) / talla^2 (m^2)."""
    if talla_m <= 0:
        raise ValueError("La talla debe ser mayor que 0 m.")
    return peso_kg / (talla_m ** 2)


def clasificar_imc(imc: float) -> str:
    for lo, hi, nombre in IMC_CATEGORIAS:
        # [lo, hi) excepto el último rango que incluye infinito
        if lo <= imc < hi:
            return nombre
    return "—"


def rango_peso_saludable(talla_m: float) -> Tuple[float, float]:
    """Rango de peso asociado a IMC 18.5–24.9 para una talla dada."""
    lo = 18.5 * (talla_m ** 2)
    hi = 24.9 * (talla_m ** 2)
    return lo, hi


def lb_a_kg(lb: float) -> float:
    return lb * 0.45359237


def pies_pulgadas_a_m(pies: float, pulgadas: float) -> float:
    total_pulg = pies * 12.0 + pulgadas
    return total_pulg * 0.0254


def cm_a_m(cm: float) -> float:
    return cm / 100.0


# -------------------------
# UI
# -------------------------
st.set_page_config(
    page_title="Calculadora de IMC",
    page_icon="🧮",
    layout="centered",
)

st.title("🧮 Calculadora de Índice de Masa Corporal (IMC)")
st.caption(
    "IMC = peso (kg) ÷ [talla (m)]². "
    "Use el selector de unidades a su preferencia."
)

with st.expander("Fórmula y categorías (referencia rápida)", expanded=False):
    st.markdown(
        "- **Fórmula**: `IMC = peso (kg) / talla² (m²)`\n"
        "- **Categorías**:\n"
        "  - < 18.5: Bajo peso\n"
        "  - 18.5–24.9: Peso normal\n"
        "  - 25.0–29.9: Sobrepeso\n"
        "  - 30.0–34.9: Obesidad I\n"
        "  - 35.0–39.9: Obesidad II\n"
        "  - ≥ 40.0: Obesidad III\n"
    )

st.divider()

# Selección de unidades en la barra lateral
with st.sidebar:
    st.header("Opciones")
    sistema = st.radio(
        "Sistema de unidades",
        options=("Métrico (kg, cm/m)", "Imperial (lb, pies/pulgadas)"),
        index=0,
    )
    mostrar_barra = st.checkbox("Mostrar barra de progreso de IMC", value=True)
    st.markdown("---")
    st.caption("Versión: " + dt.datetime.now().strftime("%Y-%m-%d"))

# Formulario principal
with st.form("form_imc"):
    if sistema.startswith("Métrico"):
        col1, col2, col3 = st.columns([1, 1, 1])
        with col1:
            peso_kg = st.number_input("Peso (kg)", min_value=0.0, max_value=500.0, value=70.0, step=0.1)
        with col2:
            unidad_talla = st.selectbox("Unidad de talla", ["cm", "m"], index=0)
        with col3:
            if unidad_talla == "cm":
                talla_val = st.number_input("Talla (cm)", min_value=0.0, max_value=300.0, value=170.0, step=0.1)
                talla_m = cm_a_m(talla_val)
            else:
                talla_val = st.number_input("Talla (m)", min_value=0.0, max_value=3.0, value=1.70, step=0.01)
                talla_m = talla_val

    else:  # Imperial
        col1, col2, col3 = st.columns([1, 1, 1])
        with col1:
            peso_lb = st.number_input("Peso (lb)", min_value=0.0, max_value=1100.0, value=154.3, step=0.1)
        with col2:
            pies = st.number_input("Talla (pies)", min_value=0, max_value=8, value=5, step=1)
        with col3:
            pulgadas = st.number_input("Talla (pulgadas)", min_value=0.0, max_value=11.99, value=7.0, step=0.1)
        peso_kg = lb_a_kg(peso_lb)
        talla_m = pies_pulgadas_a_m(pies, pulgadas)

    calcular = st.form_submit_button("Calcular IMC")

if calcular:
    # Validaciones simples
    if peso_kg <= 0:
        st.error("Ingrese un **peso** mayor que 0.")
        st.stop()
    if talla_m <= 0:
        st.error("Ingrese una **talla** mayor que 0.")
        st.stop()
    if talla_m < 0.5 or talla_m > 2.5:
        st.warning("La talla ingresada es atípica. Verifique las unidades.")

    imc = calcular_imc(peso_kg, talla_m)
    categoria = clasificar_imc(imc)
    rango_lo, rango_hi = rango_peso_saludable(talla_m)

    # Presentación de resultados
    st.subheader("Resultados")
    colA, colB = st.columns(2)
    with colA:
        st.metric(label="IMC", value=f"{imc:.2f}")
    with colB:
        st.metric(label="Categoría", value=categoria)

    if mostrar_barra:
        # Normalizar IMC en un rango 15–40 para la barra
        base, top = 15.0, 40.0
        progreso = max(0.0, min(1.0, (imc - base) / (top - base)))
        st.progress(progreso, text=f"Escala aproximada 15–40 (su IMC: {imc:.2f})")

    st.info(
        f"**Peso saludable estimado** para su talla: "
        f"{rango_lo:.1f}–{rango_hi:.1f} kg (IMC 18.5–24.9)."
    )

    # Resumen descargable
    resumen = textwrap.dedent(f"""
    Calculadora de IMC — Resumen
    Fecha: {dt.datetime.now().strftime("%Y-%m-%d %H:%M")}

    Sistema: {sistema}
    Peso (kg): {peso_kg:.2f}
    Talla (m): {talla_m:.3f}

    IMC: {imc:.2f}
    Categoría: {categoria}
    Rango de peso saludable (kg): {rango_lo:.1f}–{rango_hi:.1f}
    """).strip()

    st.download_button(
        "Descargar resumen (.txt)",
        data=resumen.encode("utf-8"),
        file_name="resumen_imc.txt",
        mime="text/plain",
    )

else:
    st.caption("Complete los campos y pulse **Calcular IMC**.")

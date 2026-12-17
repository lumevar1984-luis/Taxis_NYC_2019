from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Taxis de Nueva York · Dashboard", page_icon="🚕", layout="wide")

# ============================================================ Constantes
ORDEN_DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
TARJETA = "Tarjeta de crédito"
RUTA_CSV = Path(__file__).parent / "taxis_limpio.csv"

# Paleta (tema claro). Azul = color principal; amarillo/verde = identidad de cada tipo de taxi.
AZUL = "#257de0"
AZUL_OSCURO = "#0e3d7e"
GRIS_BARRA = "#cfd6e0"
AMARILLO = "#f2a600"
VERDE = "#008a17"
TEXTO = "#191919"
TEXTO_SEC = "#666666"
GRILLA = "#e7e7e7"
EJE = "#c2c2c2"
RAMPA_AZUL = [[0, "#cce3fd"], [0.2, "#9dc8f7"], [0.4, "#519ced"], [0.6, "#257de0"], [0.8, "#1757ac"], [1, "#0e3d7e"]]
COLOR_TAXI = {"Amarillo": AMARILLO, "Verde": VERDE}
FUENTE = "Source Sans Pro, system-ui, -apple-system, Segoe UI, sans-serif"

# ============================================================ Estilo (CSS)
st.markdown(
    """
    <style>
      .block-container {padding-top: 3.2rem; max-width: 1400px;}
      footer {visibility: hidden;}
      .banner {
        background: linear-gradient(120deg, #0e3d7e 0%, #1757ac 55%, #257de0 100%);
        border-radius: 14px; padding: 22px 28px; margin-bottom: 16px;
      }
      .banner .titulo {color: #ffffff; font-size: 1.9rem; font-weight: 700; letter-spacing: -0.01em; line-height: 1.2;}
      .banner .subtitulo {color: rgba(255,255,255,0.82); font-size: 0.95rem; margin-top: 4px;}
      [data-testid="stMetricLabel"] p {
        text-transform: uppercase; letter-spacing: 0.06em; font-size: 0.74rem; color: #666666;
      }
      [data-testid="stMetricValue"] {font-weight: 650;}
      .tarjeta-titulo {font-size: 1.05rem; font-weight: 650; color: #191919; margin: 0;}
      .tarjeta-sub {font-size: 0.85rem; color: #666666; margin: 0 0 6px 0;}
      section[data-testid="stSidebar"] h2 {font-size: 1.15rem;}
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================ Datos
@st.cache_data
def cargar_datos() -> pd.DataFrame:
    df = pd.read_csv(
        RUTA_CSV,
        sep=None,  # detecta si el separador es "," o ";"
        engine="python",
        encoding="utf-8-sig",
        parse_dates=["hora_recogida", "hora_llegada"],
    )
    # Red de seguridad: nos quedamos solo con viajes posibles
    df = df[(df["distancia_millas"] > 0) & (df["duracion_min"] > 0)]
    df["dia_semana"] = pd.Categorical(df["dia_semana"], categories=ORDEN_DIAS, ordered=True)
    return df.reset_index(drop=True)


df = cargar_datos()


# ============================================================ Utilidades de gráficos
def estilo(fig: go.Figure, altura: int = 360) -> go.Figure:
    """Estilo común: fondo transparente, rejilla fina, textos secundarios."""
    fig.update_layout(
        height=altura,
        margin=dict(l=8, r=12, t=8, b=8),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FUENTE, size=12, color=TEXTO_SEC),
        hoverlabel=dict(bgcolor="#ffffff", bordercolor=EJE, font=dict(family=FUENTE, size=13, color=TEXTO)),
        legend=dict(orientation="h", yanchor="bottom", y=1.0, xanchor="left", x=0, title_text=""),
    )
    fig.update_xaxes(
        showgrid=False, zeroline=False, linecolor=EJE, tickcolor=EJE, automargin=True,
        title_standoff=10, title_font=dict(color=TEXTO_SEC),
    )
    fig.update_yaxes(
        gridcolor=GRILLA, gridwidth=1, zeroline=False, showline=False, automargin=True,
        title_standoff=10, title_font=dict(color=TEXTO_SEC),
    )
    return fig


def mostrar(fig: go.Figure) -> None:
    st.plotly_chart(fig, theme=None, config={"displaylogo": False, "modeBarButtonsToRemove": ["lasso2d", "select2d"]})


def titulo_tarjeta(titulo: str, subtitulo: str = "") -> None:
    st.markdown(f'<p class="tarjeta-titulo">{titulo}</p>', unsafe_allow_html=True)
    if subtitulo:
        st.markdown(f'<p class="tarjeta-sub">{subtitulo}</p>', unsafe_allow_html=True)


# ============================================================ Barra lateral
colores = sorted(df["color_taxi"].unique())
distritos = sorted(df["distrito_recogida"].unique())

DEFECTOS = {"f_color": colores, "f_distrito": distritos, "f_dia": ORDEN_DIAS, "f_horas": (0, 23)}
for clave, valor in DEFECTOS.items():
    st.session_state.setdefault(clave, valor)


def restablecer_filtros() -> None:
    for clave, valor in DEFECTOS.items():
        st.session_state[clave] = valor


st.sidebar.header("🎛️ Filtros")
st.sidebar.multiselect("Tipo de taxi (color)", colores, key="f_color")
st.sidebar.multiselect("Distrito de recogida", distritos, key="f_distrito")
st.sidebar.multiselect("Día de la semana", ORDEN_DIAS, key="f_dia")
st.sidebar.slider("Rango de horas de recogida", 0, 23, key="f_horas", format="%d h")
st.sidebar.button("↺ Restablecer filtros", on_click=restablecer_filtros)

hora_min, hora_max = st.session_state["f_horas"]
filtrado = df[
    df["color_taxi"].isin(st.session_state["f_color"])
    & df["distrito_recogida"].isin(st.session_state["f_distrito"])
    & df["dia_semana"].isin(st.session_state["f_dia"])
    & df["hora"].between(hora_min, hora_max)
]

st.sidebar.divider()
st.sidebar.metric("Viajes seleccionados", f"{len(filtrado):,}", help=f"De un total de {len(df):,} viajes.")

# ============================================================ Encabezado
st.markdown(
    """
    <div class="banner">
      <div class="titulo">🚕 Taxis de Nueva York</div>
      <div class="subtitulo">Análisis de viajes · Marzo 2019 · Dataset <i>taxis</i> de seaborn, después de la limpieza</div>
    </div>
    """,
    unsafe_allow_html=True,
)

if filtrado.empty:
    st.warning("No hay viajes con los filtros seleccionados. Ajusta los filtros o pulsa «Restablecer filtros».")
    st.stop()


# ============================================================ KPIs
def serie_diaria(datos: pd.DataFrame, columna: str, funcion: str) -> pd.Series | None:
    serie = datos.groupby(datos["hora_recogida"].dt.normalize())[columna].agg(funcion)
    return serie if len(serie) >= 2 else None


def delta_texto(actual: float, base: float, formato: str) -> str | None:
    if round(actual - base, 4) == 0:
        return None
    return f"{formato.format(actual - base)} vs. total"


con_tarjeta = filtrado.assign(es_tarjeta=(filtrado["metodo_pago"] == TARJETA) * 100.0)
pct_tarjeta = con_tarjeta["es_tarjeta"].mean()
pct_tarjeta_total = (df["metodo_pago"] == TARJETA).mean() * 100

k1, k2, k3, k4 = st.columns(4)
k1.metric(
    "Viajes",
    f"{len(filtrado):,}",
    delta=None if len(filtrado) == len(df) else f"{len(filtrado) / len(df) * 100:.0f}% del total",
    delta_color="off",
    delta_arrow="off",
    chart_data=serie_diaria(filtrado.assign(n=1), "n", "sum"),
    chart_type="area",
    border=True,
)
k2.metric(
    "Tarifa promedio",
    f"${filtrado['tarifa'].mean():.2f}",
    delta=delta_texto(filtrado["tarifa"].mean(), df["tarifa"].mean(), "{:+.2f}$"),
    delta_color="off",
    delta_arrow="off",
    chart_data=serie_diaria(filtrado, "tarifa", "mean"),
    chart_type="line",
    border=True,
)
k3.metric(
    "Distancia promedio",
    f"{filtrado['distancia_km'].mean():.2f} km",
    delta=delta_texto(filtrado["distancia_km"].mean(), df["distancia_km"].mean(), "{:+.2f} km"),
    delta_color="off",
    delta_arrow="off",
    chart_data=serie_diaria(filtrado, "distancia_km", "mean"),
    chart_type="line",
    border=True,
)
k4.metric(
    "Pagos con tarjeta",
    f"{pct_tarjeta:.1f}%",
    delta=delta_texto(pct_tarjeta, pct_tarjeta_total, "{:+.1f} pts"),
    delta_color="off",
    delta_arrow="off",
    chart_data=serie_diaria(con_tarjeta, "es_tarjeta", "mean"),
    chart_type="line",
    border=True,
)

st.write("")

# ============================================================ Pestañas
tab_general, tab_bonus = st.tabs(["📊 General", "🎁 Bonus"])

with tab_general:
    col_a, col_b = st.columns(2)

    # ---- Gráfico 1: viajes por hora (con selector de métrica)
    METRICAS_HORA = {
        "Viajes": dict(col="viajes", hover="%{y:,.0f} viajes", prefijo="", fmt=lambda v: f"{v:,.0f} viajes"),
        "Tarifa promedio": dict(col="tarifa_promedio", hover="$%{y:.2f}", prefijo="$", fmt=lambda v: f"${v:.2f}"),
        "Ingresos totales": dict(col="ingreso_total", hover="$%{y:,.0f}", prefijo="$", fmt=lambda v: f"${v:,.0f}"),
    }

    with col_a:
        with st.container(border=True):
            titulo_tarjeta("Demanda por hora del día", "Hora de recogida (0 a 23). Cambia la métrica para explorar.")
            elegida = st.segmented_control(
                "Métrica", list(METRICAS_HORA), default="Viajes", key="metrica_hora", label_visibility="collapsed"
            ) or "Viajes"
            m = METRICAS_HORA[elegida]

            por_hora = (
                filtrado.groupby("hora")
                .agg(viajes=("tarifa", "size"), tarifa_promedio=("tarifa", "mean"), ingreso_total=("total", "sum"))
                .reindex(range(24))
            )
            por_hora[["viajes", "ingreso_total"]] = por_hora[["viajes", "ingreso_total"]].fillna(0)
            valores = por_hora[m["col"]]
            pico = int(valores.idxmax())

            fig_hora = go.Figure(
                go.Bar(
                    x=por_hora.index,
                    y=valores,
                    marker_color=[AZUL if h == pico else GRIS_BARRA for h in por_hora.index],
                    hovertemplate="<b>%{x}:00 h</b><br>" + elegida + ": " + m["hover"] + "<extra></extra>",
                )
            )
            fig_hora.add_annotation(
                x=pico, y=valores.max(), text=f"Pico: {pico}:00", showarrow=False, yshift=14,
                font=dict(color=AZUL_OSCURO, size=13),
            )
            fig_hora.update_layout(bargap=0.3, barcornerradius=4)
            fig_hora.update_xaxes(tickmode="linear", dtick=1, title_text="Hora del día")
            fig_hora.update_yaxes(tickprefix=m["prefijo"], range=[0, valores.max() * 1.15], title_text=elegida)
            estilo(fig_hora)
            mostrar(fig_hora)
            st.caption(f"Hora pico: **{pico}:00** · {m['fmt'](valores.max())}")

    # ---- Gráfico 2: distancia vs tarifa
    with col_b:
        with st.container(border=True):
            corr = filtrado["distancia_km"].corr(filtrado["tarifa"])
            titulo_tarjeta("Distancia y tarifa", "Cada punto es un viaje. La línea muestra la tendencia general.")
            st.write("")  # alinea la altura con la tarjeta de la izquierda

            fig_disp = px.scatter(
                filtrado,
                x="distancia_km",
                y="tarifa",
                color="color_taxi",
                color_discrete_map=COLOR_TAXI,
                category_orders={"color_taxi": ["Amarillo", "Verde"]},
                custom_data=["metodo_pago", "duracion_min"],
                opacity=0.6,
                labels={"distancia_km": "Distancia (km)", "tarifa": "Tarifa (USD)", "color_taxi": "Taxi"},
            )
            fig_disp.update_traces(
                marker=dict(size=7, line=dict(width=0.6, color="#ffffff")),
                hovertemplate=(
                    "<b>%{fullData.name}</b><br>Distancia: %{x:.2f} km<br>Tarifa: $%{y:.2f}"
                    "<br>Duración: %{customdata[1]:.0f} min<br>Pago: %{customdata[0]}<extra></extra>"
                ),
            )
            if len(filtrado) > 2 and filtrado["distancia_km"].nunique() > 1:
                pendiente, intercepto = np.polyfit(filtrado["distancia_km"], filtrado["tarifa"], 1)
                xs = np.array([filtrado["distancia_km"].min(), filtrado["distancia_km"].max()])
                fig_disp.add_trace(
                    go.Scatter(
                        x=xs, y=intercepto + pendiente * xs, mode="lines", name="Tendencia",
                        line=dict(color=TEXTO, width=2), hoverinfo="skip",
                    )
                )
            fig_disp.update_xaxes(title_text="Distancia (km)")
            fig_disp.update_yaxes(tickprefix="$", title_text="Tarifa (USD)")
            estilo(fig_disp)
            mostrar(fig_disp)
            st.caption(f"Correlación de Pearson: **{corr:.3f}**")

    # ---- Tabla de datos filtrados + descarga
    with st.container(border=True):
        titulo_tarjeta("Datos filtrados", f"{len(filtrado):,} viajes con los filtros actuales.")
        st.dataframe(
            filtrado,
            hide_index=True,
            column_config={
                "hora_recogida": st.column_config.DatetimeColumn("Recogida", format="YYYY-MM-DD HH:mm"),
                "hora_llegada": st.column_config.DatetimeColumn("Llegada", format="YYYY-MM-DD HH:mm"),
                "tarifa": st.column_config.NumberColumn("Tarifa", format="$%.2f"),
                "propina": st.column_config.NumberColumn("Propina", format="$%.2f"),
                "peajes": st.column_config.NumberColumn("Peajes", format="$%.2f"),
                "total": st.column_config.NumberColumn("Total", format="$%.2f"),
                "distancia_km": st.column_config.NumberColumn("Distancia (km)", format="%.2f"),
                "duracion_min": st.column_config.NumberColumn("Duración (min)", format="%.1f"),
            },
        )
        st.download_button(
            label="⬇️ Descargar datos filtrados (CSV)",
            data=filtrado.to_csv(index=False).encode("utf-8-sig"),
            file_name="taxis_filtrados.csv",
            mime="text/csv",
        )

with tab_bonus:
    col_c, col_d = st.columns(2)

    # ---- Top 10 zonas
    with col_c:
        with st.container(border=True):
            titulo_tarjeta("Top 10 zonas con más recogidas", "Sin contar los viajes de zona desconocida.")
            top_zonas = (
                filtrado[filtrado["zona_recogida"] != "Desconocido"]["zona_recogida"]
                .value_counts()
                .head(10)
                .rename_axis("zona")
                .reset_index(name="viajes")
                .sort_values("viajes")
            )
            fig_zonas = go.Figure(
                go.Bar(
                    x=top_zonas["viajes"],
                    y=top_zonas["zona"],
                    orientation="h",
                    marker_color=AZUL,
                    hovertemplate="<b>%{y}</b><br>%{x:,.0f} recogidas<extra></extra>",
                )
            )
            fig_zonas.update_layout(bargap=0.35, barcornerradius=4)
            fig_zonas.update_xaxes(title_text="Número de recogidas")
            estilo(fig_zonas, altura=380)
            fig_zonas.update_xaxes(showgrid=True, gridcolor=GRILLA)
            fig_zonas.update_yaxes(showgrid=False)
            mostrar(fig_zonas)

    # ---- Propinas solo con tarjeta
    with col_d:
        with st.container(border=True):
            titulo_tarjeta(
                "Propina sobre la tarifa · solo tarjeta",
                "En efectivo la propina no se registra, por eso se excluye.",
            )
            tarjeta = filtrado[(filtrado["metodo_pago"] == TARJETA) & (filtrado["tarifa"] > 0)].copy()
            if tarjeta.empty:
                st.info("No hay pagos con tarjeta con los filtros actuales.")
            else:
                tarjeta["propina_pct"] = tarjeta["propina"] / tarjeta["tarifa"] * 100
                mediana = tarjeta["propina_pct"].median()
                recorte = tarjeta[tarjeta["propina_pct"] <= 60]
                fig_prop = go.Figure(
                    go.Histogram(
                        x=recorte["propina_pct"],
                        nbinsx=60,
                        marker_color=AZUL,
                        hovertemplate="Propina ≈ %{x:.0f}% de la tarifa<br>%{y:,.0f} viajes<extra></extra>",
                    )
                )
                fig_prop.add_vline(
                    x=mediana, line_color=TEXTO, line_width=2,
                    annotation_text=f"Mediana: {mediana:.1f}%", annotation_font_color=TEXTO,
                )
                fig_prop.update_layout(bargap=0.08)
                fig_prop.update_xaxes(ticksuffix="%", title_text="Propina (% de la tarifa)")
                fig_prop.update_yaxes(title_text="Viajes")
                estilo(fig_prop, altura=380)
                mostrar(fig_prop)
                st.caption("Se muestran los viajes con propina de hasta 60% de la tarifa, para que el gráfico sea legible.")

    # ---- Mapa de calor día x hora
    with st.container(border=True):
        titulo_tarjeta("Mapa de calor: día de la semana × hora", "Cuanto más oscuro el azul, más viajes.")
        matriz = (
            filtrado.pivot_table(index="dia_semana", columns="hora", values="tarifa", aggfunc="count", observed=False)
            .reindex(index=ORDEN_DIAS, columns=range(24))
            .fillna(0)
        )
        fig_calor = px.imshow(
            matriz,
            aspect="auto",
            color_continuous_scale=RAMPA_AZUL,
            labels={"x": "Hora del día", "y": "Día", "color": "Viajes"},
        )
        fig_calor.update_traces(
            xgap=2, ygap=2, hovertemplate="<b>%{y}, %{x}:00 h</b><br>%{z:,.0f} viajes<extra></extra>"
        )
        fig_calor.update_xaxes(dtick=1, side="bottom", title_text="Hora del día")
        fig_calor.update_yaxes(title_text="")
        fig_calor.update_layout(coloraxis_colorbar=dict(title="", thickness=10, len=0.9))
        estilo(fig_calor, altura=360)
        fig_calor.update_yaxes(gridcolor="rgba(0,0,0,0)")
        mostrar(fig_calor)

st.caption("Fuente: dataset *taxis* de seaborn (viajes de taxi en Nueva York, marzo de 2019).")

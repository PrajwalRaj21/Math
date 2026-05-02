import numpy as np
import plotly.graph_objects as go
import streamlit as st

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(page_title="Wave Generator", page_icon="〜", layout="wide")

# ── Math namespace ──────────────────────────────────────────────────────────────
MATH_NS = {
    "sin": np.sin, "cos": np.cos, "tan": np.tan,
    "arcsin": np.arcsin, "arccos": np.arccos, "arctan": np.arctan,
    "sinh": np.sinh, "cosh": np.cosh, "tanh": np.tanh,
    "exp": np.exp, "log": np.log, "log2": np.log2, "log10": np.log10,
    "sqrt": np.sqrt, "abs": np.abs, "floor": np.floor, "ceil": np.ceil,
    "sign": np.sign, "pi": np.pi, "e": np.e,
    "__builtins__": {},
}

PRESETS = [
    "sin(x)",
    "cos(x)",
    "tan(x)",
    "sin(x) + cos(2*x)",
    "sin(x) * cos(x)",
    "abs(sin(x))",
    "sin(x) / x",
    "exp(-x**2) * sin(5*x)",
    "sin(x) + sin(3*x) + sin(5*x)",
    "floor(sin(x) * 2)",
]


def evaluate(expr: str, x: np.ndarray):
    try:
        ns = {**MATH_NS, "x": x}
        y = eval(expr, ns)  # noqa: S307
        y = np.where(np.isfinite(y), y, np.nan)
        return np.broadcast_to(y, x.shape).copy(), None
    except Exception as err:
        return None, str(err)


def build_figure(x, y, expr, theme):
    dark = theme == "Dark"
    bg      = "#111111" if dark else "#ffffff"
    plot_bg = "#161616" if dark else "#f8f8f8"
    grid    = "#2a2a2a" if dark else "#e5e5e5"
    axis    = "#444444" if dark else "#cccccc"
    text    = "#888888" if dark else "#555555"
    wave    = "#1daa7a" if dark else "#0a7a57"

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=x, y=y,
        mode="lines",
        line=dict(color=wave, width=2),
        name=f"f(x) = {expr}",
        connectgaps=False,
    ))
    fig.update_layout(
        paper_bgcolor=bg,
        plot_bgcolor=plot_bg,
        margin=dict(l=50, r=20, t=50, b=40),
        title=dict(text=f"f(x) = {expr}", font=dict(color=text, size=14, family="monospace"), x=0.5),
        xaxis=dict(
            gridcolor=grid, zerolinecolor=axis, zerolinewidth=1,
            tickfont=dict(color=text, size=11), title_font=dict(color=text),
        ),
        yaxis=dict(
            gridcolor=grid, zerolinecolor=axis, zerolinewidth=1,
            tickfont=dict(color=text, size=11), title_font=dict(color=text),
        ),
        legend=dict(font=dict(color=text), bgcolor="rgba(0,0,0,0)"),
        height=420,
    )
    return fig


# ── Sidebar ─────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ⚙️ Controls")

    theme = st.radio("Theme", ["Dark", "Light"], horizontal=True)

    st.markdown("---")
    x_range = st.slider("X Range", 1.0, 20.0, float(2 * np.pi), step=0.1,
                         format="%.1f", key="xrange")

    amplitude = st.slider("Amplitude", 0.1, 5.0, 1.0, step=0.1,
                           format="%.1f", key="amp")

    resolution = st.select_slider("Resolution", options=[500, 1000, 2000, 4000],
                                   value=2000, key="res")

    st.markdown("---")
    st.markdown("**Presets**")
    for preset in PRESETS:
        if st.button(preset, use_container_width=True, key=f"preset_{preset}"):
            st.session_state["equation"] = preset


# ── Main ────────────────────────────────────────────────────────────────────────
st.markdown("# 〜 Math → Wave Generator")
st.markdown("Type any equation using `x` as the variable. Supports `sin`, `cos`, `tan`, `exp`, `log`, `sqrt`, `abs`, `pi`, `e`, and more.")

equation = st.text_input(
    "f(x) =",
    value=st.session_state.get("equation", "sin(x)"),
    placeholder="e.g.  sin(x) + 0.5 * cos(3*x)",
    key="equation",
)

# ── Evaluate & plot ──────────────────────────────────────────────────────────────
x = np.linspace(-x_range, x_range, resolution)
y, err = evaluate(equation, x)

if err:
    st.error(f"**Expression error:** {err}")
else:
    y_scaled = y * amplitude
    fig = build_figure(x, y_scaled, equation, theme)
    st.plotly_chart(fig, use_container_width=True)

    # ── Stats row ───────────────────────────────────────────────────────────────
    yf = y_scaled[~np.isnan(y_scaled)]
    if yf.size:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Min", f"{yf.min():.4f}")
        c2.metric("Max", f"{yf.max():.4f}")
        c3.metric("Mean", f"{yf.mean():.4f}")
        c4.metric("Std Dev", f"{yf.std():.4f}")

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("---")
st.caption("Supported: `sin` `cos` `tan` `exp` `log` `sqrt` `abs` `floor` `ceil` `arcsin` `arctan` `sinh` `cosh` `pi` `e` · Operators: `+` `-` `*` `/` `**` `()`")
import numpy as np
import matplotlib.pyplot as plt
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
    "sin(x)", "cos(x)", "tan(x)", "sin(x) + cos(2*x)",
    "sin(x) * cos(x)", "abs(sin(x))", "sin(x) / x",
    "exp(-x**2) * sin(5*x)", "sin(x) + sin(3*x) + sin(5*x)", "floor(sin(x) * 2)",
]


def evaluate(expr: str, x: np.ndarray):
    try:
        ns = {**MATH_NS, "x": x}
        y = eval(expr, ns)
        y = np.where(np.isfinite(y), y, np.nan)
        return np.broadcast_to(y, x.shape).copy(), None
    except Exception as err:
        return None, str(err)


def build_figure(x, y, expr):
    fig, ax = plt.subplots(figsize=(10, 4))
    fig.patch.set_facecolor("#111111")
    ax.set_facecolor("#161616")
    ax.plot(x, y, color="#1daa7a", linewidth=1.8)
    ax.axhline(0, color="#333333", linewidth=0.8)
    ax.axvline(0, color="#333333", linewidth=0.8)
    ax.grid(True, color="#222222", linewidth=0.5)
    for spine in ax.spines.values():
        spine.set_color("#333333")
    ax.tick_params(colors="#666666", labelsize=9)
    ax.set_title(f"f(x) = {expr}", color="#888888", fontsize=12, pad=10, family="monospace")
    ax.set_xlabel("x", color="#666666")
    ax.set_ylabel("f(x)", color="#666666")
    plt.tight_layout()
    return fig


# ── Sidebar ─────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ⚙️ Controls")
    x_range   = st.slider("X Range",    1.0, 20.0, float(2 * np.pi), step=0.1, format="%.1f")
    amplitude = st.slider("Amplitude",  0.1,  5.0, 1.0,              step=0.1, format="%.1f")
    resolution = st.select_slider("Resolution", options=[500, 1000, 2000, 4000], value=2000)
    st.markdown("---")
    st.markdown("**Presets**")
    for preset in PRESETS:
        if st.button(preset, use_container_width=True, key=f"preset_{preset}"):
            st.session_state["equation"] = preset

# ── Main ────────────────────────────────────────────────────────────────────────
st.markdown("# 〜 Math → Wave Generator")
st.markdown("Type any equation using `x` as the variable.")

equation = st.text_input(
    "f(x) =",
    value=st.session_state.get("equation", "sin(x)"),
    placeholder="e.g.  sin(x) + 0.5 * cos(3*x)",
    key="equation",
)

x = np.linspace(-x_range, x_range, resolution)
y, err = evaluate(equation, x)

if err:
    st.error(f"**Expression error:** {err}")
else:
    y_scaled = y * amplitude
    fig = build_figure(x, y_scaled, equation)
    st.pyplot(fig)
    plt.close(fig)

    yf = y_scaled[~np.isnan(y_scaled)]
    if yf.size:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Min",     f"{yf.min():.4f}")
        c2.metric("Max",     f"{yf.max():.4f}")
        c3.metric("Mean",    f"{yf.mean():.4f}")
        c4.metric("Std Dev", f"{yf.std():.4f}")

st.markdown("---")
st.caption("Supported: `sin` `cos` `tan` `exp` `log` `sqrt` `abs` `floor` `ceil` `arcsin` `arctan` `sinh` `cosh` `pi` `e`  ·  Operators: `+` `-` `*` `/` `**` `()`")
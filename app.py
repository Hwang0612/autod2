"""AUTO2DPRINT — Intelligent Workspace & AI Copilot Platform.

Upload a vector PDF floor plan (or load built-in demo geometry) to generate
continuous 3D concrete printing toolpaths with interactive WebGL 3D visualization,
AI copilot parameter optimization, and 3D element highlighting.

v3.0 — Intelligent Workspace Architecture with Slim Navigation Rail, Top Command Bar,
Collapsible Parameters Panel, Bottom Telemetry Deck, and AI Copilot 3D Highlighting.
"""

import tempfile, math
from pathlib import Path
from typing import Dict, Any, List

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
import streamlit as st

from printplan_ai.config import M1Params, M2Params, M3Params, M4Params
from printplan_ai.stages import parse_pdf, reconstruct, generate_toolpath, synthesise_gcode
from printplan_ai.utils.theme import inject_custom_css, render_header
from printplan_ai.utils.sample_data import get_demo_stage1
from printplan_ai.utils.visualizer_3d import (
    build_3d_toolpath_webgl,
    build_3d_toolpath_fig,
    build_layer_2d_fig,
    build_3d_nozzle_anim,
    calc_material_metrics,
)
from printplan_ai.utils.copilot import AICopilotEngine, get_copilot_quick_prompts

# ── Column Detection Module ───────────────────────────────────────
from column_detection import detect_columns, render_columns_tab

# ── Opening Detection Module ──────────────────────────────────────
from opening_detection import (
    ProjectConfig,
    FloorPlanParser,
    LayerScheduler,
    GCodeGenerator,
    LinteldType,
    OpeningType,
    PrintAction,
    synthesise_gcode_with_openings,
)


# ── Password Protection ───────────────────────────────────────────
def check_password() -> bool:
    """Simple password gate."""
    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False

    if st.session_state.authenticated:
        return True

    st.markdown("<h1 style='text-align: center; color: #38bdf8;'>🏗️ AUTO2DPRINT </h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: #94a3b8;'>Enter password to access 3D Concrete Printing G-Code Platform</p>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        password = st.text_input("Access Password", type="password")
        if st.button("Unlock Platform", type="primary", use_container_width=True):
            correct = st.secrets.get("password", "printplan2025") if hasattr(st, "secrets") else "printplan2025"
            try:
                correct = st.secrets["password"]
            except Exception:
                correct = "printplan2025"

            if password == correct:
                st.session_state.authenticated = True
                st.rerun()
                return True
            else:
                st.error("Incorrect password")
    return False


# ── Page Configuration ───────────────────────────────────────────
st.set_page_config(
    page_title="Automated Toolpath Platform of Large scale 3D Concrete Printing",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded",
)

if not check_password():
    st.stop()

# Inject custom theme CSS
inject_custom_css()

# ── Session State Initialisation ─────────────────────────────────
if "pipeline_run" not in st.session_state:
    st.session_state.pipeline_run = False
if "openings_detected" not in st.session_state:
    st.session_state.openings_detected = False
if "pdf_path_for_openings" not in st.session_state:
    st.session_state.pdf_path_for_openings = None
if "gcode_file1" not in st.session_state:
    st.session_state.gcode_file1 = None
if "gcode_file2" not in st.session_state:
    st.session_state.gcode_file2 = None
if "highlight_target" not in st.session_state:
    st.session_state.highlight_target = None
if "copilot_messages" not in st.session_state:
    st.session_state.copilot_messages = []
if "param_scale" not in st.session_state:
    st.session_state.param_scale = 50
if "param_layers" not in st.session_state:
    st.session_state.param_layers = 20
if "param_layer_h" not in st.session_state:
    st.session_state.param_layer_h = 20.0
if "param_bead_w" not in st.session_state:
    st.session_state.param_bead_w = 40.0
if "param_speed" not in st.session_state:
    st.session_state.param_speed = 60.0


# ── Sidebar: Intelligent Navigation Rail & Parameters Drawer ──────
with st.sidebar:
    st.markdown("### 🧭 Major Modules")
    active_module = st.radio(
        "Navigation Module",
        options=[
            "📐 Toolpath Pipeline",
            "🚪 Openings & Lintels",
            "🏛️ Structural Columns",
            "🧊 3D CAD Model",
            "📊 Material Analytics",
            "📜 G-Code Studio",
            "🤖 AI Copilot Engine",
            "ℹ️ Architecture Specs",
        ],
        index=0,
        label_visibility="collapsed",
    )

    st.divider()

    st.markdown("### ⚙️ Quick Presets & Config")
    preset = st.selectbox(
        "Configuration Preset",
        options=[
            "Custom Parameters",
            "Residential House (10x8m)",
            "Tiny House Prototype (4x4m)",
            "High-Speed Contours",
        ],
        index=1,
    )

    if preset == "Residential House (10x8m)":
        st.session_state.param_scale, st.session_state.param_layers = 50, 20
        st.session_state.param_layer_h, st.session_state.param_bead_w, st.session_state.param_speed = 20.0, 40.0, 60.0
    elif preset == "Tiny House Prototype (4x4m)":
        st.session_state.param_scale, st.session_state.param_layers = 20, 15
        st.session_state.param_layer_h, st.session_state.param_bead_w, st.session_state.param_speed = 15.0, 30.0, 80.0
    elif preset == "High-Speed Contours":
        st.session_state.param_scale, st.session_state.param_layers = 100, 40
        st.session_state.param_layer_h, st.session_state.param_bead_w, st.session_state.param_speed = 25.0, 50.0, 100.0

    with st.expander("🛠️ Collapsible Parameters Panel", expanded=False):
        scale = st.number_input("Drawing scale (1:N)", value=st.session_state.param_scale, min_value=1, step=1, key="input_scale")
        n_layers = st.number_input("Number of layers", value=st.session_state.param_layers, min_value=1, step=1, key="input_layers")
        layer_h = st.number_input("Layer height (mm)", value=float(st.session_state.param_layer_h), min_value=1.0, step=1.0, key="input_layer_h")
        bead_w = st.number_input("Bead width (mm)", value=float(st.session_state.param_bead_w), min_value=5.0, step=5.0, key="input_bead_w")
        speed = st.number_input("Print speed (mm/s)", value=float(st.session_state.param_speed), min_value=10.0, step=10.0, key="input_speed")
        wall_regex = st.text_input(
            "Wall layer CAD pattern", value=".*wall.*",
            help="Regex pattern matching CAD wall layer name (e.g. 'Wall', '2D Walls', 'A-WALL')"
        )

    st.markdown("### 📥 Input Source")
    pdf_file = st.file_uploader(
        "Upload Vector PDF Floor Plan",
        type=["pdf"],
        help="Vector CAD PDF floor plan with wall layer matching pattern above"
    )

    st.markdown("<br>", unsafe_allow_html=True)
    run_clicked = st.button("▶ Run Full Pipeline", type="primary", use_container_width=True)

    st.divider()
    st.caption("Auto2DPrint · Hoang Khieu · RMIT University")


# ── Pipeline Execution ───────────────────────────────────────────
if run_clicked or not st.session_state.pipeline_run:
    with st.spinner("Processing continuous toolpath pipeline..."):
        if pdf_file is not None:
            with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
                tmp.write(pdf_file.read())
                pdf_path = tmp.name
            stage1 = parse_pdf(pdf_path, M1Params(drawing_scale=scale, wall_layer_pattern=wall_regex))
            # Only reset opening detection when the uploaded PDF filename changes
            # (same file re-processed should keep the detected openings in the 3D view)
            new_pdf_name = getattr(pdf_file, "name", None)
            if st.session_state.get("_last_pdf_name") != new_pdf_name:
                st.session_state.openings_detected = False
                st.session_state.gcode_file1 = None
                st.session_state.gcode_file2 = None
                st.session_state["_last_pdf_name"] = new_pdf_name
            st.session_state.pdf_path_for_openings = pdf_path
        else:
            if run_clicked:
                st.warning("⚠️ Please upload a vector PDF floor plan first!")
                st.stop()
            else:
                # Default initial state on startup before user uploads PDF
                stage1 = get_demo_stage1(preset_name="Residential Pavilion (10x8m)")
                st.session_state.pdf_path_for_openings = None
                st.session_state.openings_detected = False

        stage2  = reconstruct(stage1, M2Params())
        stage3  = generate_toolpath(stage2, M3Params(layer_height_mm=layer_h), n_layers=int(n_layers))
        gcode   = synthesise_gcode(stage3, M4Params(bead_width_mm=bead_w, print_speed_mm_s=speed))
        metrics = calc_material_metrics(stage3, bead_width_mm=bead_w, layer_height_mm=layer_h, print_speed_mm_s=speed)

        st.session_state.stage1       = stage1
        st.session_state.stage2       = stage2
        st.session_state.stage3       = stage3
        st.session_state.gcode        = gcode
        st.session_state.metrics      = metrics
        st.session_state.pipeline_run = True


# ── Contextual Top Command Bar ────────────────────────────────────
status_text = "Toolpath Ready" if st.session_state.pipeline_run else "Waiting Execution"
status_type = "success" if st.session_state.pipeline_run else "info"

cmd_bar_col1, cmd_bar_col2 = st.columns([3, 2])
with cmd_bar_col1:
    render_header(status_text=status_text, status_type=status_type)

with cmd_bar_col2:
    st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)
    c_b1, c_b2, c_b3 = st.columns(3)
    with c_b1:
        if st.button("⚡ Auto-Tune", use_container_width=True, help="AI parameter optimization"):
            current_params = {
                "layer_h": layer_h,
                "bead_w": bead_w,
                "speed": speed,
            }
            opt_updates, msg = AICopilotEngine.auto_optimize_parameters(current_params)
            st.session_state.param_layer_h = opt_updates["layer_h"]
            st.session_state.param_bead_w = opt_updates["bead_w"]
            st.session_state.param_speed = opt_updates["speed"]
            st.session_state.highlight_target = "all"
            st.session_state.copilot_messages.append({"role": "ai", "text": msg})
            st.success("AI Parameters Optimized! Re-run pipeline to apply.")
            st.rerun()

    with c_b2:
        if st.button("🔍 Highlight 3D", use_container_width=True, help="Cycle AI visual highlights"):
            targets = ["lintels", "openings", "travel", "columns", "all", None]
            curr_idx = targets.index(st.session_state.highlight_target) if st.session_state.highlight_target in targets else -1
            next_target = targets[(curr_idx + 1) % len(targets)]
            st.session_state.highlight_target = next_target
            st.rerun()

    with c_b3:
        if st.session_state.pipeline_run:
            st.download_button(
                label="📥 G-code",
                data=st.session_state.gcode,
                file_name="printplan_output.gcode",
                mime="text/plain",
                use_container_width=True,
            )
        else:
            st.button("📥 G-code", disabled=True, use_container_width=True)

if not st.session_state.pipeline_run:
    st.info("👆 Select geometry source or upload a vector PDF in the sidebar and click **▶ Run Full Pipeline**.")
    st.stop()

# ── Retrieve Active Session State ────────────────────────────────
stage1  = st.session_state.stage1
stage2  = st.session_state.stage2
stage3  = st.session_state.stage3
gcode   = st.session_state.gcode
metrics = st.session_state.metrics
hl_target = st.session_state.highlight_target


# ═══════════════════════════════════════════════════════════════════
# MODULE 1 — Pipeline & Overview
# ═══════════════════════════════════════════════════════════════════
if active_module in ["📐 Toolpath Pipeline", "🚀 Pipeline Overview"]:
    st.markdown("### ⚡ Pipeline Execution Summary")

    col_m1, col_m2, col_m3, col_m4 = st.columns(4)
    with col_m1:
        st.metric("M1 Ingestion", f"{stage1.meta.get('segment_count', 0)} segs", help="Extracted CAD segments")
    with col_m2:
        closed_cnt = sum(1 for z in stage2.zones if z.is_closed_loop)
        st.metric("M2 Reconstruction", f"{len(stage2.zones)} zones", f"{closed_cnt} closed loops")
    with col_m3:
        st.metric("M3 Toolpath", f"{len(stage3.layers)} layers", f"{metrics['total_print_m']:.0f} m print")
    with col_m4:
        n_cmds = sum(1 for l in gcode.splitlines() if l.strip() and not l.startswith(";"))
        st.metric("M4 G-code", f"{n_cmds} lines", f"{len(gcode)/1024:.1f} KB")

    st.markdown("<br>", unsafe_allow_html=True)

    col_preview, col_log = st.columns([3, 2])
    with col_preview:
        st.markdown("#### 📐 Interactive 2D Toolpath Canvas")
        max_l = len(stage3.layers) - 1
        sel_layer_2d = st.slider("Select Layer to Inspect in 2D", min_value=0, max_value=max_l, value=0, key="overview_2d_slider")
        layer_obj = stage3.layers[sel_layer_2d]
        fig_2d = build_layer_2d_fig(
            layer_obj, sel_layer_2d,
            stage3.coordinate_frame.page_bbox_world_mm,
            show_travel=True
        )
        st.plotly_chart(fig_2d, use_container_width=True)

    with col_log:
        st.markdown("#### 📝 Execution Log")
        m1_meta = stage1.meta
        st.code(
            f"M1 · Ingest:   {m1_meta.get('segment_count', 0)} segments, {m1_meta.get('total_length_m', 0):.1f} m\n"
            f"M2 · Zones:    {len(stage2.zones)} zones ({closed_cnt} closed), {stage2.meta.get('total_trails', 0)} trails/layer\n"
            f"M3 · Toolpath: {stage3.meta.get('n_layers', 0)} layers, "
            f"print={stage3.meta.get('total_print_length_m', 0):.1f} m, "
            f"travel={stage3.meta.get('total_travel_length_m', 0):.1f} m\n"
            f"M4 · G-code:   {n_cmds} commands, {len(gcode)/1024:.1f} KB",
            language=None
        )


# ═══════════════════════════════════════════════════════════════════
# MODULE 2 — Opening Detection
# ═══════════════════════════════════════════════════════════════════
elif active_module in ["🚪 Openings & Lintels", "🚪 Opening Detection"]:
    st.markdown("### 🚪 Opening Detection — Doors & Windows")
    st.caption("Detects door and window openings from vector PDF floor plans and synthesises Z-aware toolpaths.")

    pdf_available = st.session_state.pdf_path_for_openings is not None

    if not pdf_available:
        st.info("ℹ️ Opening detection requires an uploaded vector PDF floor plan. Please upload a PDF in the sidebar.")
    else:
        st.markdown("#### ⚙️ Structural Z Parameters")
        col_p1, col_p2, col_p3 = st.columns(3)
        with col_p1:
            wall_height_mm  = st.number_input("Wall height (mm)", value=2700, min_value=1000, max_value=6000, step=100)
            op_layer_h      = st.number_input("Layer height (mm)", value=int(layer_h), min_value=10, max_value=200, step=5)
        with col_p2:
            door_head_mm    = st.number_input("Door head height (mm)", value=2100, min_value=1500, max_value=3000, step=50)
            win_sill_mm     = st.number_input("Window sill height (mm)", value=900, min_value=0, max_value=2000, step=50)
            win_head_mm     = st.number_input("Window head height (mm)", value=2100, min_value=500, max_value=3000, step=50)
        with col_p3:
            lintel_thick_mm = st.number_input("Lintel thickness (mm)", value=200, min_value=50, max_value=500, step=25)
            lintel_type_sel = st.selectbox("Lintel type", ["timber", "steel", "precast", "none"])
            pause_lintel    = st.checkbox("Pause G-code at lintel level", value=True)

        op_config = ProjectConfig(
            layer_height_mm=float(op_layer_h),
            wall_height_mm=float(wall_height_mm),
            wall_thickness_mm=float(bead_w),
            lintel_thickness_mm=float(lintel_thick_mm),
            lintel_type=LinteldType(lintel_type_sel),
            pause_for_lintel=pause_lintel,
            door_head_height_mm=float(door_head_mm),
            window_sill_height_mm=float(win_sill_mm),
            window_head_height_mm=float(win_head_mm),
            drawing_scale=int(scale),
        )

        detect_clicked = st.button("🔍 Detect Openings from PDF", type="primary")
        if detect_clicked:
            with st.spinner("Scanning floor plan..."):
                try:
                    parser = FloorPlanParser(st.session_state.pdf_path_for_openings, op_config)
                    openings = parser.detect_openings(include_unmatched_as_windows=False)
                    st.session_state.openings = openings
                    st.session_state.op_config = op_config
                    st.session_state.openings_detected = True
                    st.success(f"Detected {len(openings)} openings!")
                except Exception as e:
                    st.error(f"Detection failed: {e}")

        if st.session_state.get("openings_detected"):
            openings = st.session_state.openings
            # ── Sync current UI config to stored openings every render ─────
            # Keeps 3D viewer, opening list z_resume, split_z_preview, and
            # generate button all consistent with the current sliders.
            for _op in openings:
                if not getattr(_op, "is_user_overridden", False):
                    _op.lintel_thickness_mm = op_config.lintel_thickness_mm
                    _op.lintel_type         = op_config.lintel_type
                    _op.pause_for_lintel    = op_config.pause_for_lintel
                    if _op.opening_type.value == "door":
                        _op.z_void_top_mm    = op_config.door_head_height_mm
                        _op.z_void_bottom_mm = 0.0
                    else:  # window
                        _op.z_void_bottom_mm = op_config.window_sill_height_mm
                        _op.z_void_top_mm    = op_config.window_head_height_mm
            # ──────────────────────────────────────────────────────────────
            st.markdown(f"#### 📋 Detected Openings ({len(openings)})")
            for op in openings:
                z_resume = op.z_void_top_mm + op.lintel_thickness_mm
                st.write(
                    f"- **{op.opening_id}**: {op.opening_type.value.title()} "
                    f"| Width: {op.width_mm:.0f} mm "
                    f"| Void Z: {op.z_void_bottom_mm:.0f}–{op.z_void_top_mm:.0f} mm "
                    f"| Lintel top (split_z): **{z_resume:.0f} mm**"
                )

            # ── Split G-code generation ───────────────────────────
            st.divider()
            st.markdown("#### ⚙️ Generate Split G-code (2 Files)")

            op_config_stored = st.session_state.get("op_config")
            if op_config_stored and st.session_state.get("pipeline_run"):
                # Preview uses current UI config, not stale detection-time values
                split_z_preview = max(
                    (
                        (op_config.door_head_height_mm if op.opening_type.value == "door"
                         else op_config.window_head_height_mm)
                        + op_config.lintel_thickness_mm
                        for op in openings
                    ),
                    default=0.0,
                )
                st.caption(
                    f"**split\_z = {split_z_preview:.0f} mm** (shared lintel top)  "
                    f"· File 1: Z=0 → {split_z_preview:.0f} mm  "
                    f"· File 2: Z={split_z_preview:.0f} mm → wall top"
                )
                if st.button("⚙️ Generate 2-File G-code", type="primary", use_container_width=True):
                    with st.spinner("Generating split G-code…"):
                        try:
                            # ── Sync current UI config to stored openings ────────────────
                            # Openings were created at detection time and may carry stale
                            # lintel_thickness / head-height values from the sliders at that
                            # moment.  Update them now so split_z matches what the user sees.
                            for op in openings:
                                op.lintel_thickness_mm = op_config.lintel_thickness_mm
                                op.lintel_type         = op_config.lintel_type
                                op.pause_for_lintel    = op_config.pause_for_lintel
                                if op.opening_type.value == "door":
                                    op.z_void_top_mm    = op_config.door_head_height_mm
                                    op.z_void_bottom_mm = 0.0
                                else:  # window
                                    op.z_void_bottom_mm = op_config.window_sill_height_mm
                                    op.z_void_top_mm    = op_config.window_head_height_mm
                            # ────────────────────────────────────────────────────────────
                            split_z_actual = max(
                                (op.z_void_top_mm + op.lintel_thickness_mm for op in openings),
                                default=0.0,
                            )
                            _layers = getattr(st.session_state.get("stage3"), "layers", [])
                            wall_h = _layers[-1].z_mm if _layers else float("inf")
                            if split_z_actual >= wall_h - 1.0:
                                st.warning(
                                    f"⚠️ split\_z ({split_z_actual:.0f} mm) ≥ wall height "
                                    f"({wall_h:.0f} mm). File 2 will be empty — "
                                    "reduce Lintel Thickness or Head Height."
                                )
                            gf1, gf2 = synthesise_gcode_with_openings(
                                st.session_state.stage3,
                                M4Params(bead_width_mm=bead_w, print_speed_mm_s=speed),
                                openings,
                                include_travel=True,
                            )
                            st.session_state.gcode_file1 = gf1
                            st.session_state.gcode_file2 = gf2
                            st.success("✅ Split G-code generated — download both files below.")
                        except Exception as exc:
                            st.error(f"G-code generation failed: {exc}")
            else:
                st.info("ℹ️ Run the main pipeline first (▶ Run Full Pipeline) to enable G-code generation.")

            if st.session_state.gcode_file1:
                split_z_val = max(
                    (op.z_void_top_mm + op.lintel_thickness_mm for op in openings),
                    default=0.0,
                )
                dl_col1, dl_col2 = st.columns(2)
                with dl_col1:
                    st.download_button(
                        label=f"⬇ File 1 — Floor → Lintel Top ({split_z_val:.0f} mm)",
                        data=st.session_state.gcode_file1,
                        file_name="printplan_file1_floor_to_lintel.gcode",
                        mime="text/plain",
                        use_container_width=True,
                        help="Opening-aware: SPLIT_PIERS at voids, retract/resume at edges, M0 pause at lintel seat.",
                    )
                with dl_col2:
                    st.download_button(
                        label=f"⬇ File 2 — Lintel Top ({split_z_val:.0f} mm) → Wall Top",
                        data=st.session_state.gcode_file2,
                        file_name="printplan_file2_lintel_to_top.gcode",
                        mime="text/plain",
                        use_container_width=True,
                        help="Fully continuous: no opening suppression above the lintel.",
                    )


# ═══════════════════════════════════════════════════════════════════
# MODULE 3 — Column Details
# ═══════════════════════════════════════════════════════════════════
elif active_module in ["🏛️ Structural Columns", "🏛️ Column Details"]:
    render_columns_tab(
        pdf_path=st.session_state.pdf_path_for_openings,
        drawing_scale=int(scale),
    )


# ═══════════════════════════════════════════════════════════════════
# MODULE 4 — 3D Workspace & Model
# ═══════════════════════════════════════════════════════════════════
elif active_module in ["🧊 3D CAD Model", "🧊 3D Workspace & Model"]:
    st.markdown("### 🧊 WebGL Interactive 3D Toolpath & Structure Model")

    c_mode, c_color, c_range, c_travel = st.columns([2, 2, 3, 2])
    with c_mode:
        render_mode = st.selectbox("3D Render Mode", options=["Extruded Concrete Beads", "Wireframe Toolpath"], index=0)
    with c_color:
        color_mode = st.selectbox("3D Color Scheme", options=["Concrete Material Grey", "Layer Stack", "Trail ID", "Print vs Travel"], index=0)
    with c_range:
        max_l = len(stage3.layers) - 1
        layer_range = st.slider("Inspect Layer Height Range", min_value=0, max_value=max_l, value=(0, max_l))
    with c_travel:
        st.markdown("<br>", unsafe_allow_html=True)
        show_travel = st.checkbox("Show Nozzle Travel Moves", value=True)

    active_openings = st.session_state.get("openings", []) if st.session_state.get("openings_detected") else []

    if render_mode == "Extruded Concrete Beads":
        build_3d_toolpath_webgl(
            stage3,
            color_mode=color_mode,
            render_mode=render_mode,
            show_travel=show_travel,
            layer_range=layer_range,
            bead_width_mm=bead_w,
            layer_height_mm=layer_h,
            height_px=680,
            openings=active_openings,
            drawing_scale=int(scale),
            highlight_target=hl_target,
        )
    else:
        fig_3d = build_3d_toolpath_fig(
            stage3,
            color_mode=color_mode,
            render_mode=render_mode,
            show_travel=show_travel,
            layer_range=layer_range,
            bead_width_mm=bead_w,
        )
        st.plotly_chart(fig_3d, use_container_width=True)


# ═══════════════════════════════════════════════════════════════════
# MODULE 5 — Analytics & Concrete Estimator
# ═══════════════════════════════════════════════════════════════════
elif active_module in ["📊 Material Analytics", "📊 Analytics & Estimator"]:
    st.markdown("### 📊 Concrete Material & Production Analytics")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Concrete Volume", f"{metrics['volume_m3']} m³")
    c2.metric("Concrete Mass", f"{metrics['mass_tonnes']} tonnes", f"{metrics['mass_kg']} kg")
    c3.metric("Print Time", metrics["time_str"])
    c4.metric("Extrusion Efficiency", f"{metrics['efficiency_pct']}%")


# ═══════════════════════════════════════════════════════════════════
# MODULE 6 — G-Code Inspector
# ═══════════════════════════════════════════════════════════════════
elif active_module in ["📜 G-Code Studio", "📜 G-Code Inspector"]:
    st.markdown("### 📜 Continuous G-code Inspector & Syntax Viewer")
    st.download_button(
        label="⬇ Download Complete G-code (.gcode)",
        data=gcode,
        file_name="printplan_output.gcode",
        mime="text/plain",
        type="primary",
    )
    gcode_lines = gcode.splitlines()
    st.caption(f"Showing first 500 lines of {len(gcode_lines)} lines")
    st.code("\n".join(gcode_lines[:500]), language="gcode")


# ═══════════════════════════════════════════════════════════════════
# MODULE 7 — AI Copilot Panel
# ═══════════════════════════════════════════════════════════════════
elif active_module == "🤖 AI Copilot Engine":
    st.markdown("### 🤖 AI Copilot & Parametric Optimization Panel")

    # Diagnostic Rule Evaluation
    openings_data = st.session_state.get("openings", [])
    diagnostics = AICopilotEngine.run_diagnostics(
        layer_h=layer_h,
        bead_w=bead_w,
        speed=speed,
        openings_data=openings_data,
        stage3_data=stage3,
    )

    with st.expander("⚠️ Real-Time Structural & Print Diagnostics", expanded=True):
        for diag in diagnostics:
            st.markdown(diag)

    # Prompt Chips Shortcuts
    st.markdown("#### 💡 Quick Prompt Shortcuts")
    chips = get_copilot_quick_prompts()
    chip_cols = st.columns(len(chips))
    selected_chip = None
    for idx, chip in enumerate(chips):
        with chip_cols[idx % len(chip_cols)]:
            if st.button(chip, key=f"chip_{idx}", use_container_width=True):
                selected_chip = chip

    # Command Input
    user_cmd = st.text_input("💬 Ask AI Copilot (e.g. 'Set layer height to 15mm' or 'Highlight lintels')", key="copilot_text_input")
    active_cmd = user_cmd or selected_chip

    if active_cmd:
        current_params = {"layer_h": layer_h, "bead_w": bead_w, "speed": speed}
        result = AICopilotEngine.process_command(active_cmd, current_params, stage3_data=stage3, openings_data=openings_data)

        if result.get("highlight_target"):
            st.session_state.highlight_target = result["highlight_target"]

        if result.get("updates"):
            up = result["updates"]
            if "layer_h" in up: st.session_state.param_layer_h = up["layer_h"]
            if "bead_w" in up: st.session_state.param_bead_w = up["bead_w"]
            if "speed" in up: st.session_state.param_speed = up["speed"]

        st.session_state.copilot_messages.append({"role": "user", "text": active_cmd})
        st.session_state.copilot_messages.append({"role": "ai", "text": result["message"]})
        st.rerun()

    # Chat History
    st.markdown("#### 💬 Copilot Interaction Log")
    for msg in reversed(st.session_state.copilot_messages[-10:]):
        if msg["role"] == "user":
            st.markdown(f"<div class='copilot-msg-user'>👤 <b>User:</b> {msg['text']}</div>", unsafe_allow_html=True)
        else:
            st.markdown(f"<div class='copilot-msg-ai'>🤖 <b>AI Copilot:</b><br>{msg['text']}</div>", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════
# MODULE 8 — Technical Specs & Architecture
# ═══════════════════════════════════════════════════════════════════
elif active_module in ["ℹ️ Architecture Specs", "ℹ️ Technical Specs"]:
    st.markdown("### ℹ️ PrintPlan AI System Architecture & Technical Specifications")
    st.markdown("""
    #### Architectural Overview
    PrintPlan AI converts 2D architectural CAD floor plan drawings into optimized continuous toolpaths for 3D Concrete Printing (3DCP).

    #### Algorithmic Innovations
    1. **Eulerian Graph Matching**: Continuous single-stroke perimeter toolpaths without retractions.
    2. **Z-Aware Opening Detection**: Gap + arc matching identifies doors and windows.
    3. **AI Copilot & 3D Highlighting Engine**: WebGL Three.js emissive element highlighting for real-time visual design feedback.
    """)


# ═══════════════════════════════════════════════════════════════════
# CLEAN BOTTOM TELEMETRY & TIMELINE DECK
# ═══════════════════════════════════════════════════════════════════
st.markdown("<br><hr>", unsafe_allow_html=True)
st.markdown("#### ⏱️ Bottom Status & Layer Timeline Deck")
b_col1, b_col2, b_col3, b_col4 = st.columns([3, 2, 2, 2])
with b_col1:
    max_l = len(stage3.layers) - 1
    selected_layer = st.slider("Timeline Layer Inspection", min_value=0, max_value=max_l, value=max_l, key="bottom_layer_slider")
    layer_obj = stage3.layers[selected_layer]
    st.caption(f"Inspecting Layer #{selected_layer} — Z Height: {layer_obj.z_mm:.1f} mm | Traces: {layer_obj.n_print_traces}")

with b_col2:
    st.metric("Total Volume", f"{metrics['volume_m3']} m³")
with b_col3:
    st.metric("Total Mass", f"{metrics['mass_tonnes']} tonnes")
with b_col4:
    st.metric("Nozzle Efficiency", f"{metrics['efficiency_pct']}%")

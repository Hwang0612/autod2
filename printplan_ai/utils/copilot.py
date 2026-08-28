"""PrintPlan AI — Intelligent Copilot & Design Optimization Engine.

Provides natural-language command processing, structural problem identification,
parametric auto-tuning, design recommendations, and 3D element highlighting.
"""

from __future__ import annotations
import re
from typing import Dict, Any, List, Optional, Tuple


class AICopilotEngine:
    """Intelligent AI Copilot for 3D Concrete Printing design & toolpath optimization."""

    @staticmethod
    def process_command(
        command: str,
        current_params: Dict[str, Any],
        stage3_data: Optional[Any] = None,
        openings_data: Optional[List[Any]] = None,
    ) -> Dict[str, Any]:
        """
        Parse natural language command, adjust parameters, run diagnostics,
        and generate recommended 3D highlight target.
        """
        cmd_lower = command.lower().strip()
        updates: Dict[str, Any] = {}
        messages: List[str] = []
        highlight_target: Optional[str] = None
        status = "info"

        # 1. Parameter modification patterns
        # Layer height
        lh_match = re.search(r'(?:layer\s*height|lh|height)\s*(?:to|=)?\s*(\d+(?:\.\d+)?)', cmd_lower)
        if lh_match:
            new_lh = float(lh_match.group(1))
            updates["layer_h"] = new_lh
            messages.append(f"Updated Layer Height to **{new_lh:.1f} mm**.")

        # Bead width
        bw_match = re.search(r'(?:bead\s*width|bw|width)\s*(?:to|=)?\s*(\d+(?:\.\d+)?)', cmd_lower)
        if bw_match:
            new_bw = float(bw_match.group(1))
            updates["bead_w"] = new_bw
            messages.append(f"Updated Bead Width to **{new_bw:.1f} mm**.")

        # Print speed
        speed_match = re.search(r'(?:print\s*speed|speed|feedrate)\s*(?:to|=)?\s*(\d+(?:\.\d+)?)', cmd_lower)
        if speed_match:
            new_speed = float(speed_match.group(1))
            updates["speed"] = new_speed
            messages.append(f"Updated Print Speed to **{new_speed:.1f} mm/s**.")

        # Wall height
        wh_match = re.search(r'(?:wall\s*height)\s*(?:to|=)?\s*(\d+(?:\.\d+)?)', cmd_lower)
        if wh_match:
            new_wh = float(wh_match.group(1))
            updates["wall_height_mm"] = new_wh
            messages.append(f"Updated Wall Height to **{new_wh:.0f} mm**.")

        # Door head
        dh_match = re.search(r'(?:door\s*head|door\s*height)\s*(?:to|=)?\s*(\d+(?:\.\d+)?)', cmd_lower)
        if dh_match:
            new_dh = float(dh_match.group(1))
            updates["door_head_mm"] = new_dh
            messages.append(f"Updated Door Head Height to **{new_dh:.0f} mm**.")

        # 2. Highlight intent recognition
        if any(w in cmd_lower for w in ["lintel", "lintels", "beam"]):
            highlight_target = "lintels"
            messages.append("🔍 Highlighting all door/window **lintel beams** in 3D WebGL viewer.")
            status = "success"
        elif any(w in cmd_lower for w in ["opening", "openings", "door", "window"]):
            highlight_target = "openings"
            messages.append("🚪 Highlighting all **door & window opening voids** in 3D WebGL viewer.")
            status = "success"
        elif any(w in cmd_lower for w in ["travel", "retraction", "dry move", "efficiency"]):
            highlight_target = "travel"
            messages.append("⚡ Highlighting **nozzle travel & retraction paths** in 3D WebGL viewer.")
            status = "info"
        elif any(w in cmd_lower for w in ["column", "columns", "pier"]):
            highlight_target = "columns"
            messages.append("🏛️ Highlighting structural **column positions** in 3D WebGL viewer.")
            status = "success"
        elif any(w in cmd_lower for w in ["all", "everything", "overview", "show all"]):
            highlight_target = "all"
            messages.append("✨ Highlighting **all structural features** (lintels, voids, columns, travel).")
            status = "success"

        # 3. Optimization intent
        if any(w in cmd_lower for w in ["optimize", "auto-tune", "fast", "speed up", "best parameters"]):
            opt_updates, opt_msg = AICopilotEngine.auto_optimize_parameters(current_params)
            updates.update(opt_updates)
            messages.append(opt_msg)
            highlight_target = highlight_target or "all"
            status = "success"

        # 4. Diagnostic intent
        if any(w in cmd_lower for w in ["check", "problem", "issue", "diagnose", "risk", "overhang", "aspect ratio"]):
            diagnostics = AICopilotEngine.run_diagnostics(
                layer_h=updates.get("layer_h", current_params.get("layer_h", 20.0)),
                bead_w=updates.get("bead_w", current_params.get("bead_w", 40.0)),
                speed=updates.get("speed", current_params.get("speed", 60.0)),
                openings_data=openings_data,
                stage3_data=stage3_data,
            )
            messages.extend(diagnostics)
            highlight_target = highlight_target or "lintels"

        if not messages:
            messages.append(
                f"Understood command: *'{command}'*. Parameters remain unchanged. "
                "Try asking to *'optimize parameters'*, *'highlight lintels'*, or *'set layer height to 15mm'*."
            )

        return {
            "updates": updates,
            "message": "\n\n".join(messages),
            "highlight_target": highlight_target,
            "status": status,
        }

    @staticmethod
    def auto_optimize_parameters(current_params: Dict[str, Any]) -> Tuple[Dict[str, Any], str]:
        """
        Calculate optimal parameter combination for 3D concrete printing stability and speed.
        Aspect ratio target: Bead Width / Layer Height = 2.0 to 2.5 for optimal layer bonding.
        """
        curr_bw = current_params.get("bead_w", 40.0)
        curr_lh = current_params.get("layer_h", 20.0)

        # Calculate optimal layer height for aspect ratio ~2.0
        opt_lh = round(curr_bw / 2.0, 1)
        opt_bw = max(30.0, min(60.0, curr_bw))
        opt_speed = 75.0  # Balanced print speed (mm/s)

        updates = {
            "layer_h": opt_lh,
            "bead_w": opt_bw,
            "speed": opt_speed,
        }
        msg = (
            f"⚡ **AI Optimization Complete**:\n"
            f"- Set Layer Height = **{opt_lh:.1f} mm** (Aspect ratio: {opt_bw/opt_lh:.2f})\n"
            f"- Set Bead Width = **{opt_bw:.1f} mm**\n"
            f"- Set Print Speed = **{opt_speed:.1f} mm/s** (Yields optimal slump stability & high continuous deposition)."
        )
        return updates, msg

    @staticmethod
    def run_diagnostics(
        layer_h: float,
        bead_w: float,
        speed: float,
        openings_data: Optional[List[Any]] = None,
        stage3_data: Optional[Any] = None,
    ) -> List[str]:
        """Evaluate structural and print toolpath safety rules."""
        findings = []

        # Rule A: Aspect ratio check (Bead Width / Layer Height)
        aspect_ratio = bead_w / max(1.0, layer_h)
        if aspect_ratio < 1.5:
            findings.append(
                f"⚠️ **Structural Warning (Aspect Ratio)**: Bead width / layer height ratio is **{aspect_ratio:.2f}** (< 1.5). "
                "Layers may collapse or wobble due to narrow contact surface. Recommend increasing bead width or reducing layer height."
            )
        elif aspect_ratio > 3.5:
            findings.append(
                f"ℹ️ **Efficiency Note**: Aspect ratio is **{aspect_ratio:.2f}** (> 3.5). "
                "Wall construction will be slow with high bead squish. Consider increasing layer height."
            )
        else:
            findings.append(
                f"✅ **Aspect Ratio Optimal**: {aspect_ratio:.2f} (Bead {bead_w:.0f}mm / Layer {layer_h:.1f}mm). Excellent mechanical bonding surface."
            )

        # Rule B: Speed check vs bead width
        if speed > 90.0 and bead_w < 35.0:
            findings.append(
                f"⚠️ **Extrusion Warning**: High print speed ({speed:.0f} mm/s) with narrow bead ({bead_w:.0f} mm) may cause filament tearing or void gaps."
            )

        # Rule C: Lintel span overhang check
        if openings_data:
            large_spans = [op for op in openings_data if getattr(op, "width_mm", 0) > 1600]
            if large_spans:
                spans_str = ", ".join(f"{op.opening_id} ({op.width_mm:.0f}mm)" for op in large_spans)
                findings.append(
                    f"🛑 **Lintel Overhang Risk**: Openings [{spans_str}] exceed 1600mm span. "
                    "Precast lintel placement with pause command (M0) is strongly recommended before resuming upper wall layers."
                )
            else:
                findings.append(f"✅ **Lintels Verified**: {len(openings_data)} openings detected within standard precast/supported span limits.")

        # Rule D: Travel distance efficiency check
        if stage3_data:
            try:
                tot_print = getattr(stage3_data.meta, "total_print_length_m", 0) or 0
                tot_travel = getattr(stage3_data.meta, "total_travel_length_m", 0) or 0
                if tot_print + tot_travel > 0:
                    efficiency = (tot_print / (tot_print + tot_travel)) * 100.0
                    if efficiency < 75.0:
                        findings.append(
                            f"⚠️ **Travel Overhead Warning**: Extrusion efficiency is **{efficiency:.1f}%** ({tot_travel:.1f}m travel). "
                            "Consider Eulerian path loop re-ordering to minimize dry nozzle travel."
                        )
                    else:
                        findings.append(f"✅ **High Printing Efficiency**: {efficiency:.1f}% continuous deposition.")
            except Exception:
                pass

        return findings


def get_copilot_quick_prompts() -> List[str]:
    """Return pre-configured smart prompt shortcuts for the UI."""
    return [
        "⚡ Optimize parameters for fast print",
        "🚪 Highlight all door and window openings",
        "🔍 Highlight lintel support beams",
        "⚡ Highlight nozzle travel paths",
        "⚠️ Run full structural diagnostic check",
        "📏 Set layer height to 15mm and bead width to 35mm",
    ]

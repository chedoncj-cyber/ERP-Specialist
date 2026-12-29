"""
Logo Generator — WAT framework tool layer.
Generates placeholder SVG logos for ERP systems missing static logo files,
and validates all ERP logos at startup.
"""

from pathlib import Path


def generate_placeholder_svg(name: str, abbreviation: str, color1: str, color2: str) -> str:
    """
    Generate a valid SVG placeholder logo for an ERP system.

    Args:
        name:         Full ERP system name (displayed in small text below abbreviation)
        abbreviation: 2-4 character abbreviation shown prominently
        color1:       Primary brand hex color (gradient start)
        color2:       Secondary brand hex color (gradient end)

    Returns:
        SVG string ready to write to a file or serve directly.
    """
    grad_id = f"grad_{abbreviation.replace(' ', '_').replace('/', '_')}"
    # Abbreviation max 4 chars, pick font size based on length
    abbr = abbreviation[:4].upper()
    font_size = 72 if len(abbr) <= 2 else (58 if len(abbr) == 3 else 44)
    # Name max 14 chars
    display_name = name[:14]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200">
  <defs>
    <linearGradient id="{grad_id}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:{color1}"/>
      <stop offset="100%" style="stop-color:{color2}"/>
    </linearGradient>
  </defs>
  <rect width="200" height="200" rx="20" fill="url(#{grad_id})"/>
  <text x="100" y="118" font-family="Arial,Helvetica,sans-serif" font-weight="900" font-size="{font_size}" fill="#ffffff" text-anchor="middle" letter-spacing="-2">{abbr}</text>
  <text x="100" y="164" font-family="Arial,Helvetica,sans-serif" font-weight="600" font-size="16" fill="rgba(255,255,255,0.75)" text-anchor="middle">{display_name}</text>
</svg>'''


def validate_and_fix_logos(erp_systems: dict, static_dir: Path) -> list:
    """
    Validate that all ERP systems have a logo file. Generate placeholders for any missing ones.

    Args:
        erp_systems: The ERP_SYSTEMS dict from document_builder.py
        static_dir:  Path to the static/images/erp-logos/ directory

    Returns:
        List of warning/action strings describing what was checked and fixed.
    """
    messages = []
    static_dir.mkdir(parents=True, exist_ok=True)

    for erp_name, erp_info in erp_systems.items():
        logo_path = erp_info.get("logo", "")
        if not logo_path:
            messages.append(f"SKIP  '{erp_name}' — no 'logo' key in ERP_SYSTEMS entry")
            continue

        # Extract just the filename from the path (e.g. /api/erp-logo/sap.svg → sap.svg)
        filename = Path(logo_path).name
        if not filename.endswith(".svg"):
            messages.append(f"SKIP  '{erp_name}' — logo path '{logo_path}' is not an SVG")
            continue

        file_path = static_dir / filename
        if file_path.exists():
            messages.append(f"OK    '{erp_name}' — {filename}")
        else:
            # Generate a placeholder
            abbr = erp_info.get("logo_abbr", filename.replace(".svg", "")[:3].upper())
            color1 = erp_info.get("logo_color1", "#1A3C5A")
            color2 = erp_info.get("logo_color2", "#003366")
            svg_content = generate_placeholder_svg(erp_name, abbr, color1, color2)
            try:
                file_path.write_text(svg_content, encoding="utf-8")
                messages.append(
                    f"GENERATED placeholder for '{erp_name}' → {filename} "
                    f"(abbr={abbr}, colors={color1}/{color2})"
                )
            except OSError as exc:
                messages.append(f"ERROR  could not write placeholder for '{erp_name}': {exc}")

    return messages

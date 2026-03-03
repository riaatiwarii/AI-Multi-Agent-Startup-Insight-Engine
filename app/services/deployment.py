from __future__ import annotations

from pathlib import Path


class DeploymentService:
    """Generates product artifacts locally.

    Replace with:
    - Hosting provider API integrations
    - CI/CD pipeline dispatches
    """

    def generate_landing_page(self, product_name: str, markdown: str, out_dir: Path) -> Path:
        out_dir.mkdir(parents=True, exist_ok=True)
        path = out_dir / "landing_page.md"
        path.write_text(f"# {product_name}\n\n{markdown}\n", encoding="utf-8")
        return path

    def generate_backend_plan(self, steps: list[str], out_dir: Path) -> Path:
        out_dir.mkdir(parents=True, exist_ok=True)
        path = out_dir / "backend_plan.txt"
        path.write_text("\n".join(f"- {step}" for step in steps), encoding="utf-8")
        return path

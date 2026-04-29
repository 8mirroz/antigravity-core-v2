# Example Stable Skill

id: figma_export_pdf_v1
name: Export current Figma frame as PDF
type: workflow
target_apps:
- Figma
risk_level: R1
version: 1.0.0

## Preconditions
- Figma is open
- target file is already open
- user is authenticated
- export does not publish or overwrite source

## Landmarks
- Export
- Layers
- Design

## Steps
1. Focus Figma main window.
2. Verify current tab is a design file.
3. Select target frame or page.
4. Open export panel.
5. Choose PDF format.
6. Export to approved output path.
7. Verify file exists.

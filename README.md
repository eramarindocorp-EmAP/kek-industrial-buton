# BIIEH — Buton Integrated Industrial & Energy Hub

Public website and project-information layer for the BIIEH concept. This repository is deliberately limited to public-facing content.

## Deploy on GitHub Pages
The workflow in `.github/workflows/pages.yml` uses GitHub Actions. It includes Pages enablement. After the first successful workflow run, check **Settings → Pages** for the published URL and confirm the source is **GitHub Actions**.

## Public pages
- `index.html` — main project presentation, clusters, masterplan, site-context and governance.
- `investment-dashboard.html` — public financial-governance overview, investor ecosystem categories and project-readiness gates.
- `data/public-dashboard.json` — machine-readable public status summary.
- `.github/workflows/pages.yml` — GitHub Pages deployment.

## Data classification
This repository is public. Do **not** upload internal financial model workbooks, detailed CAPEX/OPEX, revenue assumptions, NPV/IRR, debt/DSCR schedules, named investor registers, contact information, outreach notes, NDAs, due diligence files or internal decision papers. Keep those in access-controlled internal storage and only publish an approved, redacted summary.

## Accuracy and project status
BIIEH remains a concept / pre-feasibility preparation initiative. Galanti–Wolowa and any previously discussed area dimensions are candidate planning inputs only, not a final boundary, land-control proof or KEK designation. No investor commitment, financing close, resource reserve, construction approval or operating permit is claimed here.

Public project content must distinguish verified external references from internal assumptions. Photos are illustrative/source-referenced materials and are not proof of project ownership or site conditions. Verify image usage rights before commercial reuse.

## Project delivery framework
- `project-delivery.html` — public PMO, seven-cluster operating model, site screening, technical due diligence, ESG/HAM and 90-day plan.
- `docs/` — public governance and study frameworks, risk register, evidence register template, PIM framework and acceptance matrix.
- `scripts/validate_site.py` — static validation of HTML structure, internal links and public JSON data.

## Regulatory status
The repository references PP 40/2021 and PP 22/2021 using official BPK JDIH records as checked on 14 December 2026. Obtain current Indonesian legal advice before any formal KEK application or environmental/permitting action.

## Project Control Center
- `project-control.html` — public interactive dashboard for seven workstreams, 22 work packages, decision gates and KPI dictionary.
- `data/project-control.json` — source of truth for public planning status; no confidential financial, investor or land data.
- All work packages initially remain `Belum dimulai`; actual progress is zero until the PMO accepts evidence.
- `docs/11-project-controls-kpi-framework.md` — KPI formula and reporting rules.
- `docs/12-procurement-readiness-framework.md` — procurement and contracting governance.
- `docs/13-hse-operational-readiness-framework.md` — HSE and operational readiness requirements.

## Updating project status
Only update `data/project-control.json` after the underlying activity is authorized and evidence is submitted and accepted. Record owner, evidence reference, actual date and reviewer. Never infer progress from planning documents or meetings alone.

## 13-language and day/night interface
All four public pages now share a language selector and day/night theme control. Supported locales:
1. Indonesian (id)
2. English (en)
3. German (de)
4. French (fr)
5. Spanish (es)
6. Portuguese (pt)
7. Arabic (ar, RTL)
8. Hebrew (he, RTL)
9. Simplified Chinese (zh)
10. Japanese (ja)
11. Korean (ko)
12. Hindi (hi)
13. Russian (ru)

Language and theme preferences are stored locally in the visitor's browser. Arabic and Hebrew use right-to-left layout. Principal navigation, page titles, key headings, dashboard labels and summaries are localized. Detailed technical/legal reference documents remain in their controlled source language until specialist translation and review are completed.

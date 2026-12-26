# SMIV — Serious Mental Illness with High Risk to Violence

ระบบรายงานเหตุการณ์ความรุนแรงในสังคมและแดชบอร์ดวิเคราะห์ข้อมูลเชิงพื้นที่ สำหรับงานสุขภาพจิต เขตสุขภาพที่ 7 (ขอนแก่น, ร้อยเอ็ด, มหาสารคาม, กาฬสินธุ์) กระทรวงสาธารณสุข

> **Note:** This public repository contains **source code and empty document templates only**. No real patient records, production credentials, or internal datasets are included.

## ✨ Key Features

- **Executive Dashboard (Aurora Glassmorphism Theme)**
  - KPI Summary Cards, Multi-Year Trend Comparison (Chart.js), and 4 Time-Slot Analytics
  - Interactive Spatial GIS Map (Leaflet + GeoJSON Health Region 7)
  - Clinical & Operational Insights: Perpetrator Gender & Age Group, Psychiatric History (Section 4), Trigger Factors (Section 5), 5 Warning Signs (Section 6), Affected Assistance (Section 10), Coordinating Agencies (Section 11), and 4-Group Impact Matrix
- **11-Section Official Form & Dual-Engine Document Export**
  - WebView A4 Live Preview synchronized with server-side **Word (`.docx`)** & **PDF** export (LibreOffice + TH Sarabun fonts)
- **Unified RBAC Workflow + Ownership Delete Protection + Final Approval Gate**
  - Database-backed `users` table with PBKDF2-HMAC-SHA256 password hashing
  - All authenticated agencies (`ศูนย์สุขภาพจิตที่ 7`, `รพ.จิตเวชขอนแก่นราชนครินทร์`, `ส.เด็กอีสาน`, `Admin 07`) can view, import Excel (Append mode with auto-skip duplicates), create, and edit all 11 sections
  - **Ownership Protection**: Agencies can only delete records they created/imported (`Admin 07` can manage all records and use Excel `Replace` mode)
  - **Exclusive Final Approval Gate**: Only **รพ.จิตเวชขอนแก่นราชนครินทร์ (`psychiatric_hospital`)** can grant Final Approve to unlock `.docx` and `.pdf` exports
- **Super Admin User Management Console (`/admin/users`)**
  - Add, edit, reset passwords, switch roles, toggle Active/Disabled status, and delete users from the web UI

## 🏗️ Tech Stack

- **Frontend:** Nuxt 3 (Vue 3 Composition API) + Tailwind CSS + Chart.js + Leaflet + Lucide Icons
- **Backend:** FastAPI (Python 3.11) + SQLAlchemy + python-docx + LibreOffice (PDF conversion)
- **Database:** MySQL 8.0 (production) / SQLite fallback (local dev)
- **Reverse Proxy:** Nginx (Single-origin path-based routing: `/` → Nuxt, `/api/` → FastAPI) in Docker Compose

## 🚀 Quick Start (Docker Compose)

1. Copy environment template and configure strong secrets:
   ```bash
   cp .env.example .env
   ```
   Edit `.env` to set `SECRET_KEY`, `MYSQL_ROOT_PASSWORD`, and `MYSQL_PASSWORD`.

2. Start the stack:
   ```bash
   docker compose up -d --build
   ```

3. Open the application:
   - Web UI: `http://localhost:3095/svirs/` (or change `NUXT_APP_BASE_URL=/` in `.env`)
   - API Docs: `http://localhost:3095/api/docs` (via internal backend)

## 🔐 Default Demo Accounts

When the database starts empty, 4 default accounts are seeded with password `password123`:

| Username | Role | Permissions |
| :--- | :--- | :--- |
| `mhc_officer` | ศูนย์สุขภาพจิตที่ 7 | View, Import Excel (Append), Create/Edit 1–11, Delete own |
| `psych_officer` | รพ.จิตเวชขอนแก่นราชนครินทร์ | Same as above + **Exclusive Final Approve** (unlocks Word/PDF export) |
| `child_psych_officer` | ส.เด็กอีสาน | View, Import Excel (Append), Create/Edit 1–11, Delete own |
| `admin07` | Admin 07 (Super Admin) | Full data management, Excel Replace, Delete any, User Management (`/admin/users`) |

> ⚠️ **Security Warning:** Immediately change all default passwords (via `/admin/users`) and set a strong random `SECRET_KEY` in `.env` before deploying to production.

## 📄 License

Released under the [MIT License](LICENSE).

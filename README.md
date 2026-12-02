# Student Performance Analysis System

A modular, zero-dependency Python application engineered for academic performance tracking, statistical evaluation, multi-tier grade assignment, automated reporting, and interactive HTML5/SVG data visualization — built purely with **Python's Standard Library** (no `pandas`, `matplotlib`, `flask`, or `pytest` required).

---

## 👥 Project Contributors

This application was developed as a collaborative academic project by:

| Contributor Name | Enrollment Number | Role & Responsibilities |
| :--- | :--- | :--- |
| **Maanit Juneja** | `S26CSEU0554` | Phase 1: CSV Data Ingestion & Data Validation Architecture |
| **Vandit Sharma** | `S26CSEU0552` | Phase 2: Statistical Computation Engine & Class Metrics |
| **Vanshit Garg** | `S26CSEU0551` | Phase 3: Grading Logic, Performance Filtering & Benchmarking |
| **Aashirwad** | `S26CSEU0549` | Phase 4: Reporting Framework & CSV Exporter |
| **Arjun Singh** | `S26CSEU0559` | Phase 4: SVG Analytics Visualization, Web UI & CLI Integration |

---

## 🚀 Key Features

- **Phase 1: Robust Data Ingestion & Validation (`csv`)**
  - Seamless ingestion of CSV student records using Python's built-in `csv` module.
  - Schema integrity checks (verifies presence of `Student_ID`, `Name`, and academic subjects).
  - Data hygiene & bounds validation (ensures marks are numeric and within `0 - 100`).
  - Fast individual student retrieval by ID with whitespace sanitization.

- **Phase 2: Descriptive Statistics Engine (`statistics`)**
  - Individual cumulative student totals and row-wise averages.
  - Column-wise subject averages across the entire class.
  - Comprehensive class-level statistics: Mean, Median, Sample Standard Deviation, Min, and Max averages.

- **Phase 3: Automated Grading & Performance Classification**
  - Standardized letter grade assignments (`A+, A, B+, B, C, D, F`).
  - Dynamic extraction of Top `N` and Bottom `N` performers.
  - Automatic detection of weak subjects where the class average falls below a configurable benchmark (default `60.0%`).
  - Frequency distribution calculation across all grade tiers.

- **Phase 4: Comprehensive Reporting & Data Export**
  - Formatted terminal report cards for individual students detailing subject scores and pass/fail indicators.
  - Full class performance summary cards.
  - Data export facility preserving original records enriched with `Total`, `Average`, and `Grade` columns.

- **Phase 4: Pure-Python SVG Visualizations**
  - **Subject Averages Bar Chart**: Clear visualization of subject marks with benchmark reference line (`output/subject_averages.svg`).
  - **Grade Distribution Chart**: Distribution of grades with student counts and percentages (`output/grade_distribution.svg`).
  - **Student Comparison Chart**: Grouped bar chart comparing multiple students side-by-side (`output/student_comparison.svg`).
  - **Top Performers Chart**: Horizontal ranked bar chart highlighting top-tier academic achievers (`output/top_performers.svg`).

- **Interactive Terminal Menu & HTML5 Web Dashboard (`http.server`)**
  - User-friendly, loop-driven CLI (`main.py`).
  - **Browser-Ready HTML Front End (`run_web.py` / `app.py`)**: Self-contained HTML/CSS/JS/SVG dashboard running on Python's built-in `ThreadingHTTPServer`, featuring interactive charts, real-time search, sorting, filtering, printable report cards, add/delete student functionality, and automatic Google Chrome launch.

---

## 📁 Project Architecture & Directory Structure

```text
python project/
├── README.md                      # Comprehensive project documentation
├── requirements.txt               # Zero external dependencies notice
├── main.py                        # Interactive CLI application entry point
├── app.py                         # Pure-Python HTTP server & REST API backend
├── run_web.py                     # Browser launcher (auto-opens Google Chrome)
├── templates/
│   └── index.html                 # Self-contained HTML/CSS/JS/SVG dashboard
├── data/
│   └── students.csv               # Sample dataset (20 realistic student records)
├── src/
│   ├── __init__.py                # Package metadata and shared constants
│   ├── data_loader.py             # CSV loading, validation & record retrieval
│   ├── statistics.py              # Individual & class-level statistical calculations
│   ├── grading.py                 # Grade mapping, rankings & benchmark filtering
│   ├── reporting.py               # Formatted report cards, summaries & CSV export
│   └── visualization.py           # Pure-Python SVG chart generator
├── tests/
│   ├── __init__.py                # Test package identifier
│   ├── test_analysis.py           # unittest suite for core analytics
│   └── test_web.py                # unittest suite for HTTP endpoints
└── output/                        # Generated SVG charts and exported CSV reports
```

---

## 🛠️ Technology Stack

- **Language:** Python 3.10+ (Standard Library only: `csv`, `statistics`, `math`, `http.server`, `json`, `pathlib`, `unittest`)
- **Frontend:** Pure HTML5, CSS3, Vanilla JavaScript, Inline SVG (zero external CDNs)

---

## 💻 Usage

### Launch the Web Dashboard (Google Chrome)
```bash
cd "D:\python project"
python run_web.py
```

### Launch the Terminal CLI
```bash
cd "D:\python project"
python main.py
```

### Run the Test Suite (`unittest`)
```bash
cd "D:\python project"
python -m unittest discover -s tests -v
```

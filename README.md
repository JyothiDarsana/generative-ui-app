# Generative UI App

A Streamlit application that accepts **multimodal inputs** (files, images, or text prompts) and uses an LLM to dynamically generate a fully structured user interface — no hardcoded layouts.

---

## How It Works

1. You upload a file **or** type a prompt
2. The app sends the content to OpenAI's `gpt-5.4-mini` model
3. The model returns a **JSON layout specification** describing which widgets to render
4. The app parses the JSON and renders the interface live using Streamlit widgets

The LLM acts as a **UI architect** — it decides layout style, tabs, charts, metrics, filters, and interactive controls based entirely on what you give it.

---

## Project Requirements

| Requirement | Status | Notes |
|---|---|---|
| **Multimodal input handling** | Satisfied | Handles CSV, Excel, code files, JSON, text, markdown, and images via base64 vision |
| **Generative UI via structured JSON** | Satisfied | LLM returns a JSON spec that drives the entire layout — nothing hardcoded in the frontend |
| **Streaming responses** | Satisfied | `stream=True` with a live progress bar updating on every chunk |
| **Robust prompt engineering** | Satisfied | System prompt defines 23 widget types, 4 layout styles, file-type routing rules, and strict output constraints |
| **Strict JSON parsing** | Satisfied | 4-tier fallback chain: direct parse → strip fences → regex extract → truncation repair |
| **Model: `gpt-5.4-mini`** | Satisfied | Model is set to `gpt-5.4-mini` as required |

---

## Getting Started

### 1. Clone / download the project

```bash
git clone <your-repo-url>
cd generative-ui-app
```

### 2. Install dependencies

```bash
pip install streamlit openai plotly pandas pillow python-dotenv openpyxl
```

### 3. Set your OpenAI API key

Create a `.env` file in the project root:

```env
OPENAI_API_KEY=sk-your-key-here
```

Or export it in your shell:

```bash
export OPENAI_API_KEY=sk-your-key-here
```

### 4. Run the app

```bash
streamlit run generative_ui_app.py
```

---

## Project Structure

```
generative-ui-app/
├── generative_ui_app.py   # Main application (single file)
├── .env                   # API key (not committed to git)
├── requirements.txt       # Python dependencies
└── README.md
```

### `requirements.txt`

```
streamlit
openai
plotly
pandas
pillow
python-dotenv
openpyxl
```

---

## Supported Input Types

| Input Type | Supported Formats | Generated Layout |
|---|---|---|
| **CSV / Excel** | `.csv`, `.xlsx`, `.xls` | 4-tab layout: Overview, Charts, Data Explorer, Raw Data |
| **Code files** | `.py`, `.js`, `.ts`, `.html`, `.css`, `.java`, `.cpp`, `.c`, `.go`, `.rb`, `.rs` | 4-tab layout: Source, HTML View, Explanation, Structure |
| **JSON** | `.json` | 3-tab layout: Viewer, Analysis, Raw |
| **Text / Markdown** | `.txt`, `.md` | 2-tab layout: Content, Insights |
| **Images** | `.png`, `.jpg`, `.jpeg` | Default layout: image info + markdown analysis |
| **Text prompt** | — | Dashboard (tabs) or form/tool (default), based on intent |

---

## Widget System

The LLM can generate **23 widget types**, split into three categories:

### Display
| Widget | Description |
|---|---|
| `header` | Section heading (levels 1–3) |
| `text` | Plain text |
| `markdown` | Markdown-formatted content |
| `metric` | Single KPI with optional delta |
| `metrics_row` | Row of multiple KPI cards |
| `bar_chart` | Vertical bar chart |
| `line_chart` | Line/time-series chart |
| `pie_chart` | Donut pie chart (Plotly) |
| `scatter_plot` | Scatter plot (Plotly) |
| `dataframe` | Styled data table |
| `code` | Syntax-highlighted code block |
| `info_box` | Alert box (info / success / warning / error) |
| `json_viewer` | Collapsible JSON tree |
| `image_info` | Image caption and detail bullets |
| `html_viewer` | Scrollable iframe for raw HTML content |

### Interactive
| Widget | Description |
|---|---|
| `slider` | Numeric range slider |
| `selectbox` | Single-select dropdown |
| `multiselect` | Multi-select dropdown |
| `date_range` | From / To date pickers |
| `toggle` | Boolean on/off switch |

### Layout
| Widget | Description |
|---|---|
| `two_columns` | Side-by-side column split |
| `divider` | Horizontal rule |
| `spacer` | Vertical whitespace |

---

## Layout Styles

The LLM picks one of four top-level layout styles:

| Style | When Used |
|---|---|
| `tabs` | All file uploads; dashboards from text prompts |
| `default` | Images; simple forms and tools from text prompts |
| `sidebar_filters` | Filter-heavy dashboards where sidebar controls drive the main view |
| `cards_grid` | Compact card-per-item displays |

---

## Key Implementation Details

### Streaming + JSON Mode
The OpenAI call uses `stream=True` with a live progress bar. For non-image requests, `response_format: {"type": "json_object"}` is set to guarantee the model returns valid JSON.

### 4-Tier JSON Parsing
If the raw stream output is not directly parseable, the app attempts:
1. Direct `json.loads()`
2. Strip markdown code fences
3. Extract the first `{...}` block with regex
4. Auto-repair truncated JSON by balancing open brackets

### HTML Safety Guard
Any `text` or `markdown` widget whose content looks like raw HTML is silently suppressed — the `html_viewer` widget is the only one that renders HTML, preventing tag soup from appearing in the UI.

### Plotly Chart Styling
Pie charts and scatter plots use a custom Plotly theme (`#5b5ef4` accent, transparent backgrounds, Outfit font) that matches the overall design system.

---

## License

MIT — free to use, modify, and distribute.

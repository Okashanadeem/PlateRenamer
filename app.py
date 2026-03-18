import streamlit as st
import os
import re
import tempfile
import zipfile
import io
import json
from datetime import datetime

# ─────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────
st.set_page_config(
    page_title="PlateRenamer Studio",
    page_icon="🔖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────
# CUSTOM CSS
# ─────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;700&family=Sora:wght@300;400;600;700&display=swap');

/* ── Root vars ── */
:root {
    --bg:        #0d0f14;
    --surface:   #151820;
    --panel:     #1b1f2b;
    --border:    #252a38;
    --accent:    #4f8ef7;
    --accent2:   #7c5ff7;
    --green:     #3dd68c;
    --red:       #f76e6e;
    --yellow:    #f7c24f;
    --text:      #e8ecf4;
    --muted:     #6b7594;
    --mono:      'JetBrains Mono', monospace;
    --sans:      'Sora', sans-serif;
}

/* ── Global reset ── */
html, body, [class*="css"] {
    font-family: var(--sans) !important;
    background-color: var(--bg) !important;
    color: var(--text) !important;
}

/* ── Hide streamlit chrome ── */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 1.5rem 2rem 3rem !important; max-width: 100% !important; }

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background: var(--surface) !important;
    border-right: 1px solid var(--border);
}
section[data-testid="stSidebar"] .stMarkdown h1,
section[data-testid="stSidebar"] .stMarkdown h2,
section[data-testid="stSidebar"] .stMarkdown h3 {
    color: var(--text) !important;
}

/* ── App header ── */
.app-header {
    display: flex;
    align-items: center;
    gap: 14px;
    padding: 18px 24px;
    background: linear-gradient(135deg, #1a1f30 0%, #141828 100%);
    border: 1px solid var(--border);
    border-radius: 12px;
    margin-bottom: 24px;
}
.app-header .logo {
    font-size: 2rem;
}
.app-header h1 {
    font-family: var(--sans) !important;
    font-size: 1.5rem !important;
    font-weight: 700 !important;
    margin: 0 !important;
    background: linear-gradient(90deg, var(--accent), var(--accent2));
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.app-header p {
    font-size: 0.78rem;
    color: var(--muted);
    margin: 2px 0 0 0;
}

/* ── Cards / panels ── */
.card {
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 20px 22px;
    margin-bottom: 18px;
}
.card-title {
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 14px;
    display: flex;
    align-items: center;
    gap: 8px;
}

/* ── Code editor textarea ── */
.stTextArea textarea {
    font-family: var(--mono) !important;
    font-size: 0.82rem !important;
    line-height: 1.65 !important;
    background: #0a0c11 !important;
    color: #c9d1e0 !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
    caret-color: var(--accent) !important;
}
.stTextArea textarea:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 2px rgba(79,142,247,0.15) !important;
}

/* ── Inputs ── */
.stTextInput input, .stSelectbox select, div[data-baseweb="select"] {
    background: var(--surface) !important;
    color: var(--text) !important;
    border: 1px solid var(--border) !important;
    border-radius: 7px !important;
    font-family: var(--sans) !important;
}
.stTextInput input:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 2px rgba(79,142,247,0.15) !important;
}

/* ── Buttons ── */
.stButton > button {
    font-family: var(--sans) !important;
    font-weight: 600 !important;
    font-size: 0.85rem !important;
    border-radius: 8px !important;
    border: none !important;
    padding: 10px 22px !important;
    transition: all 0.2s ease !important;
}
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, var(--accent), var(--accent2)) !important;
    color: white !important;
}
.stButton > button[kind="primary"]:hover {
    opacity: 0.88 !important;
    transform: translateY(-1px) !important;
}
.stButton > button[kind="secondary"] {
    background: var(--surface) !important;
    color: var(--text) !important;
    border: 1px solid var(--border) !important;
}
.stButton > button[kind="secondary"]:hover {
    border-color: var(--accent) !important;
    color: var(--accent) !important;
}

/* ── Toggle / checkbox ── */
.stCheckbox label {
    color: var(--text) !important;
    font-size: 0.88rem !important;
}

/* ── Log output ── */
.log-box {
    background: #080a0f;
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 14px 16px;
    font-family: var(--mono);
    font-size: 0.78rem;
    line-height: 1.8;
    max-height: 380px;
    overflow-y: auto;
    white-space: pre-wrap;
    color: #8a95b0;
}
.log-renamed  { color: var(--green); }
.log-preview  { color: var(--accent); }
.log-skip     { color: var(--yellow); }
.log-error    { color: var(--red); }
.log-info     { color: var(--muted); }

/* ── Stats chips ── */
.stats-row {
    display: flex;
    gap: 12px;
    flex-wrap: wrap;
    margin-top: 6px;
}
.stat-chip {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 20px;
    padding: 5px 14px;
    font-size: 0.78rem;
    display: flex;
    align-items: center;
    gap: 6px;
}
.stat-chip .val { font-weight: 700; color: var(--text); }
.stat-chip .lbl { color: var(--muted); }

/* ── Badge ── */
.badge {
    display: inline-block;
    padding: 2px 10px;
    border-radius: 20px;
    font-size: 0.7rem;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
}
.badge-blue  { background: rgba(79,142,247,0.15); color: var(--accent); border: 1px solid rgba(79,142,247,0.3); }
.badge-green { background: rgba(61,214,140,0.15); color: var(--green); border: 1px solid rgba(61,214,140,0.3); }
.badge-red   { background: rgba(247,110,110,0.15); color: var(--red); border: 1px solid rgba(247,110,110,0.3); }

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    background: var(--surface) !important;
    border-radius: 8px !important;
    padding: 4px !important;
    gap: 4px !important;
    border: 1px solid var(--border) !important;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 6px !important;
    color: var(--muted) !important;
    font-weight: 500 !important;
    font-size: 0.84rem !important;
}
.stTabs [aria-selected="true"] {
    background: var(--panel) !important;
    color: var(--text) !important;
}

/* ── Expander ── */
.streamlit-expanderHeader {
    background: var(--panel) !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    font-size: 0.85rem !important;
    color: var(--text) !important;
    border: 1px solid var(--border) !important;
}

/* ── Divider ── */
hr { border-color: var(--border) !important; }

/* ── Alert overrides ── */
.stAlert {
    border-radius: 8px !important;
    font-size: 0.85rem !important;
}

/* ── File uploader ── */
[data-testid="stFileUploadDropzone"] {
    background: var(--surface) !important;
    border: 2px dashed var(--border) !important;
    border-radius: 10px !important;
    color: var(--muted) !important;
}
[data-testid="stFileUploadDropzone"]:hover {
    border-color: var(--accent) !important;
}

/* ── Sliders ── */
.stSlider [data-baseweb="slider"] div[role="slider"] {
    background: var(--accent) !important;
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: var(--bg); }
::-webkit-scrollbar-thumb { background: var(--border); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: var(--muted); }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────
# SESSION STATE INIT
# ─────────────────────────────────────────
DEFAULT_PATTERN = r"^plate_(.+)_\d{8}_\d{6}_\d+$"
DEFAULT_CODE = '''import os
import re

def extract_plate_name(filename):
    """
    Extracts plate name from filename.
    Example:
    plate_AFT_155_20260213_141236_248.jpg → AFT_155.jpg
    """
    name, ext = os.path.splitext(filename)
    pattern = r"^plate_(.+)_\\d{8}_\\d{6}_\\d+$"
    match = re.match(pattern, name)
    if not match:
        return None
    plate = match.group(1)
    return plate + ext

def rename_files_in_folder(folder_path, dry_run=False):
    """
    Renames files in the given folder.
    """
    results = []
    for file in os.listdir(folder_path):
        old_path = os.path.join(folder_path, file)
        if not os.path.isfile(old_path):
            continue
        new_name = extract_plate_name(file)
        if not new_name:
            results.append(("skip", file, None))
            continue
        new_path = os.path.join(folder_path, new_name)
        counter = 1
        base, ext2 = os.path.splitext(new_name)
        while os.path.exists(new_path):
            new_name = f"{base}_{counter}{ext2}"
            new_path = os.path.join(folder_path, new_name)
            counter += 1
        if dry_run:
            results.append(("preview", file, new_name))
        else:
            os.rename(old_path, new_path)
            results.append(("renamed", file, new_name))
    return results
'''

for key, val in {
    "code": DEFAULT_CODE,
    "pattern": DEFAULT_PATTERN,
    "prefix": "plate_",
    "group_index": 1,
    "log_lines": [],
    "stats": {"renamed": 0, "skipped": 0, "preview": 0, "errors": 0},
    "last_run": None,
    "code_saved": True,
}.items():
    if key not in st.session_state:
        st.session_state[key] = val


# ─────────────────────────────────────────
# CORE LOGIC (driven by sidebar config)
# ─────────────────────────────────────────
def build_pattern(prefix: str, group_idx: int) -> str:
    """Reconstruct regex from UI config fields."""
    return rf"^{re.escape(prefix)}(.+)_\d{{8}}_\d{{6}}_\d+$"


def extract_name_dynamic(filename: str, pattern: str, group_idx: int) -> str | None:
    name, ext = os.path.splitext(filename)
    try:
        match = re.match(pattern, name)
    except re.error:
        return None
    if not match:
        return None
    try:
        plate = match.group(group_idx)
    except IndexError:
        return None
    return plate + ext


def run_rename(folder_path, files_bytes, pattern, group_idx, dry_run, use_custom_code):
    """Execute rename logic; returns (log_lines, stats)."""
    log = []
    stats = {"renamed": 0, "skipped": 0, "preview": 0, "errors": 0}

    if use_custom_code:
        # Execute the user's custom code in a sandbox namespace
        namespace = {}
        try:
            exec(compile(st.session_state.code, "<editor>", "exec"), namespace)
        except Exception as e:
            log.append(("error", f"❌ Code error: {e}"))
            return log, stats

        rename_fn = namespace.get("rename_files_in_folder")
        if not rename_fn:
            log.append(("error", "❌ Function 'rename_files_in_folder' not found in code."))
            return log, stats

        if folder_path and os.path.isdir(folder_path):
            results = rename_fn(folder_path, dry_run)
        else:
            log.append(("error", "❌ Folder path not valid for custom code execution."))
            return log, stats

        for kind, old, new in results:
            if kind == "renamed":
                log.append(("renamed", f"✓ {old}  →  {new}"))
                stats["renamed"] += 1
            elif kind == "preview":
                log.append(("preview", f"⟶ {old}  →  {new}"))
                stats["preview"] += 1
            elif kind == "skip":
                log.append(("skip", f"⊘ {old}  [skipped]"))
                stats["skipped"] += 1
    else:
        # Use uploaded files (virtual rename)
        seen_names = set()
        for fname, fdata in files_bytes:
            new_name = extract_name_dynamic(fname, pattern, group_idx)
            if not new_name:
                log.append(("skip", f"⊘ {fname}  [no match]"))
                stats["skipped"] += 1
                continue

            base, ext = os.path.splitext(new_name)
            candidate = new_name
            counter = 1
            while candidate in seen_names:
                candidate = f"{base}_{counter}{ext}"
                counter += 1
            seen_names.add(candidate)

            if dry_run:
                log.append(("preview", f"⟶ {fname}  →  {candidate}"))
                stats["preview"] += 1
            else:
                log.append(("renamed", f"✓ {fname}  →  {candidate}"))
                stats["renamed"] += 1

    return log, stats


# ─────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='padding:16px 0 10px; border-bottom:1px solid #252a38; margin-bottom:18px;'>
        <div style='font-size:1.1rem; font-weight:700; color:#e8ecf4; display:flex; align-items:center; gap:8px;'>
            🔖 PlateRenamer
        </div>
        <div style='font-size:0.72rem; color:#6b7594; margin-top:3px;'>File Rename Studio</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("#### ⚙️ Pattern Config")
    prefix = st.text_input("Filename Prefix", value=st.session_state.prefix, key="prefix_input",
                           help="The leading text before the plate data (e.g. 'plate_')")
    st.session_state.prefix = prefix

    group_idx = st.number_input("Regex Group Index", min_value=1, max_value=9,
                                 value=st.session_state.group_index,
                                 help="Which capture group holds the output name")
    st.session_state.group_index = int(group_idx)

    auto_pattern = build_pattern(prefix, group_idx)
    use_custom_pattern = st.checkbox("Custom regex pattern", value=False)
    if use_custom_pattern:
        pattern = st.text_input("Regex Pattern", value=st.session_state.pattern)
        st.session_state.pattern = pattern
    else:
        st.session_state.pattern = auto_pattern
        st.code(auto_pattern, language="text")

    st.markdown("---")
    st.markdown("#### 🛠 Run Options")
    dry_run = st.checkbox("Dry Run (preview only)", value=True)
    use_custom_code = st.checkbox("Execute custom code", value=False,
                                  help="Runs your edited code in the editor directly")
    folder_path = ""
    if use_custom_code:
        folder_path = st.text_input("Folder Path", placeholder="/path/to/images",
                                    help="Absolute folder path on this machine")

    st.markdown("---")
    st.markdown("#### 📤 Export")
    if st.button("⬇ Export Config (JSON)", use_container_width=True):
        cfg = {
            "prefix": st.session_state.prefix,
            "pattern": st.session_state.pattern,
            "group_index": st.session_state.group_index,
            "dry_run": dry_run,
        }
        st.download_button(
            "Download config.json",
            data=json.dumps(cfg, indent=2),
            file_name="renamer_config.json",
            mime="application/json",
        )

    if st.button("⬇ Export Code (.py)", use_container_width=True):
        st.download_button(
            "Download main.py",
            data=st.session_state.code,
            file_name="main.py",
            mime="text/plain",
        )


# ─────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────
st.markdown("""
<div class="app-header">
    <div class="logo">🔖</div>
    <div>
        <h1>PlateRenamer Studio</h1>
        <p>Dynamic file rename engine · live code editor · pattern builder</p>
    </div>
</div>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────
# MAIN TABS
# ─────────────────────────────────────────
tab_run, tab_editor, tab_test = st.tabs(["▶  Run & Logs", "✏️  Code Editor", "🧪  Pattern Tester"])


# ══════════════════════════════
# TAB 1 — RUN & LOGS
# ══════════════════════════════
with tab_run:
    col_upload, col_run = st.columns([3, 2], gap="large")

    with col_upload:
        st.markdown('<div class="card-title">📂 Input Files</div>', unsafe_allow_html=True)

        if not use_custom_code:
            uploaded = st.file_uploader(
                "Upload files to rename",
                accept_multiple_files=True,
                label_visibility="collapsed",
            )
            if uploaded:
                st.markdown(f'<span class="badge badge-blue">{len(uploaded)} file(s) loaded</span>',
                            unsafe_allow_html=True)
                with st.expander("Preview uploaded files", expanded=False):
                    for f in uploaded[:50]:
                        st.markdown(f"`{f.name}`")
        else:
            st.info(f"Using folder path from sidebar: `{folder_path or '(not set)'}`")
            uploaded = []

    with col_run:
        st.markdown('<div class="card-title">🚀 Execute</div>', unsafe_allow_html=True)

        mode_label = "DRY RUN" if dry_run else "RENAME"
        mode_color = "badge-blue" if dry_run else "badge-red"
        st.markdown(f'Mode: <span class="badge {mode_color}">{mode_label}</span>', unsafe_allow_html=True)
        st.markdown("")

        run_btn = st.button("▶ Run Renamer", type="primary", use_container_width=True)
        clear_btn = st.button("🗑 Clear Logs", type="secondary", use_container_width=True)

        if clear_btn:
            st.session_state.log_lines = []
            st.session_state.stats = {"renamed": 0, "skipped": 0, "preview": 0, "errors": 0}
            st.rerun()

    if run_btn:
        files_bytes = [(f.name, f.read()) for f in (uploaded or [])]
        logs, stats = run_rename(
            folder_path=folder_path,
            files_bytes=files_bytes,
            pattern=st.session_state.pattern,
            group_idx=st.session_state.group_index,
            dry_run=dry_run,
            use_custom_code=use_custom_code,
        )
        st.session_state.log_lines = logs
        st.session_state.stats = stats
        st.session_state.last_run = datetime.now().strftime("%H:%M:%S")

    # Stats row
    s = st.session_state.stats
    lr = st.session_state.last_run
    st.markdown(f"""
    <div class="stats-row">
        <div class="stat-chip"><span class="val" style="color:var(--green)">{s['renamed']}</span><span class="lbl">renamed</span></div>
        <div class="stat-chip"><span class="val" style="color:var(--accent)">{s['preview']}</span><span class="lbl">preview</span></div>
        <div class="stat-chip"><span class="val" style="color:var(--yellow)">{s['skipped']}</span><span class="lbl">skipped</span></div>
        <div class="stat-chip"><span class="val" style="color:var(--red)">{s['errors']}</span><span class="lbl">errors</span></div>
        {"<div class='stat-chip'><span class='lbl'>last run</span><span class='val'>" + lr + "</span></div>" if lr else ""}
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Log output
    if st.session_state.log_lines:
        html_lines = []
        for kind, msg in st.session_state.log_lines:
            cls = {"renamed": "log-renamed", "preview": "log-preview",
                   "skip": "log-skip", "error": "log-error"}.get(kind, "log-info")
            html_lines.append(f'<span class="{cls}">{msg}</span>')
        log_html = "\n".join(html_lines)
        st.markdown(f'<div class="log-box">{log_html}</div>', unsafe_allow_html=True)

        # Download results as CSV
        csv_rows = ["old_name,new_name,status"]
        for kind, msg in st.session_state.log_lines:
            parts = msg.split("→")
            old = parts[0].strip().lstrip("✓⟶⊘❌ ") if len(parts) >= 1 else ""
            new = parts[1].strip() if len(parts) == 2 else ""
            csv_rows.append(f'"{old}","{new}","{kind}"')
        st.download_button("⬇ Download Results CSV", "\n".join(csv_rows),
                           file_name="rename_results.csv", mime="text/csv")
    else:
        st.markdown('<div class="log-box log-info">No logs yet. Hit ▶ Run Renamer to start.</div>',
                    unsafe_allow_html=True)


# ══════════════════════════════
# TAB 2 — CODE EDITOR
# ══════════════════════════════
with tab_editor:
    col_edit, col_meta = st.columns([3, 1], gap="large")

    with col_edit:
        st.markdown('<div class="card-title">✏️ Edit Python Code</div>', unsafe_allow_html=True)
        new_code = st.text_area(
            "code_area",
            value=st.session_state.code,
            height=520,
            label_visibility="collapsed",
            key="code_textarea",
        )

        col_save, col_reset = st.columns(2)
        with col_save:
            if st.button("💾 Save Changes", type="primary", use_container_width=True):
                st.session_state.code = new_code
                st.session_state.code_saved = True
                st.success("✓ Code saved to session")
        with col_reset:
            if st.button("↺ Reset to Default", type="secondary", use_container_width=True):
                st.session_state.code = DEFAULT_CODE
                st.rerun()

    with col_meta:
        st.markdown('<div class="card-title">📋 Code Info</div>', unsafe_allow_html=True)
        lines = new_code.count("\n") + 1
        chars = len(new_code)
        fns = len(re.findall(r"^def\s+\w+", new_code, re.MULTILINE))
        st.markdown(f"""
        <div class="card" style="padding:14px 16px;">
            <div style="margin-bottom:10px;">
                <div style="font-size:0.72rem;color:var(--muted);margin-bottom:2px;">Lines</div>
                <div style="font-size:1.4rem;font-weight:700;color:var(--accent)">{lines}</div>
            </div>
            <div style="margin-bottom:10px;">
                <div style="font-size:0.72rem;color:var(--muted);margin-bottom:2px;">Characters</div>
                <div style="font-size:1.4rem;font-weight:700;color:var(--text)">{chars:,}</div>
            </div>
            <div>
                <div style="font-size:0.72rem;color:var(--muted);margin-bottom:2px;">Functions</div>
                <div style="font-size:1.4rem;font-weight:700;color:var(--accent2)">{fns}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<div class="card-title" style="margin-top:16px;">🔍 Validate</div>',
                    unsafe_allow_html=True)
        if st.button("Check Syntax", use_container_width=True):
            try:
                compile(new_code, "<editor>", "exec")
                st.markdown('<span class="badge badge-green">✓ Syntax OK</span>', unsafe_allow_html=True)
            except SyntaxError as e:
                st.markdown(f'<span class="badge badge-red">✗ Line {e.lineno}: {e.msg}</span>',
                            unsafe_allow_html=True)

        st.markdown('<div class="card-title" style="margin-top:16px;">🔧 Functions</div>',
                    unsafe_allow_html=True)
        fn_names = re.findall(r"^def\s+(\w+)", new_code, re.MULTILINE)
        for fn in fn_names:
            st.markdown(f'<code style="font-size:0.76rem;color:var(--accent2)">def {fn}()</code>',
                        unsafe_allow_html=True)


# ══════════════════════════════
# TAB 3 — PATTERN TESTER
# ══════════════════════════════
with tab_test:
    st.markdown('<div class="card-title">🧪 Live Pattern Tester</div>', unsafe_allow_html=True)

    col_a, col_b = st.columns(2, gap="large")
    with col_a:
        st.markdown("**Test Filenames** (one per line)")
        test_input = st.text_area(
            "test_filenames",
            value="\n".join([
                "plate_AFT_155_20260213_141236_248.jpg",
                "plate_XYZ_999_20250101_083000_001.png",
                "image_001.jpg",
                "plate_CAM_007_20241231_235959_042.tif",
                "random_file.jpg",
            ]),
            height=200,
            label_visibility="collapsed",
        )

    with col_b:
        st.markdown("**Active Pattern**")
        st.code(st.session_state.pattern, language="text")
        st.markdown(f"**Group Index**: `{st.session_state.group_index}`")

    if st.button("▶ Test Pattern", type="primary"):
        fnames = [l.strip() for l in test_input.strip().splitlines() if l.strip()]
        rows = []
        for fn in fnames:
            result = extract_name_dynamic(fn, st.session_state.pattern, st.session_state.group_index)
            rows.append((fn, result or "—", "✓" if result else "✗"))

        st.markdown("<br>", unsafe_allow_html=True)
        tbl_html = """
        <table style="width:100%;border-collapse:collapse;font-family:var(--mono);font-size:0.8rem;">
          <thead>
            <tr style="border-bottom:1px solid #252a38;">
              <th style="text-align:left;padding:8px 12px;color:#6b7594;font-weight:600;">Input</th>
              <th style="text-align:left;padding:8px 12px;color:#6b7594;font-weight:600;">Output</th>
              <th style="text-align:center;padding:8px 12px;color:#6b7594;font-weight:600;">Match</th>
            </tr>
          </thead><tbody>
        """
        for inp, out, status in rows:
            color = "#3dd68c" if status == "✓" else "#f76e6e"
            tbl_html += f"""
            <tr style="border-bottom:1px solid #1b1f2b;">
              <td style="padding:9px 12px;color:#8a95b0;">{inp}</td>
              <td style="padding:9px 12px;color:#c9d1e0;">{out}</td>
              <td style="padding:9px 12px;text-align:center;color:{color};font-weight:700;">{status}</td>
            </tr>"""
        tbl_html += "</tbody></table>"
        st.markdown(tbl_html, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("**Try a custom sample filename:**")
    single_test = st.text_input("Filename", placeholder="plate_CAM_007_20241231_235959_042.tif")
    if single_test:
        result = extract_name_dynamic(single_test, st.session_state.pattern, st.session_state.group_index)
        if result:
            st.success(f"✓ Matched → **{result}**")
        else:
            st.error("✗ No match — check your pattern or filename format")






# pip install streamlit
# streamlit run FileRename.py
"""Web page for the file recovery tool.  Run on your computer:  python app.py"""
import csv, io, os, re, shutil, smtplib, ssl, subprocess, sys, tempfile, time, zipfile
from collections import deque
from datetime import datetime
from email.message import EmailMessage
from pathlib import Path

import pandas as pd
import streamlit as st
from streamlit import runtime

# "python app.py" starts Streamlit with the right settings, for this computer only
if __name__ == "__main__" and not runtime.exists():
    try:
        sys.exit(subprocess.call([
            sys.executable, "-m", "streamlit", "run", os.path.abspath(__file__),
            "--server.address", "localhost",
            "--theme.base", "light",
            "--theme.primaryColor", "#4F52E8",
            "--theme.backgroundColor", "#F3F4FA",
            "--theme.secondaryBackgroundColor", "#FFFFFF",
            "--theme.textColor", "#1D2142"]))
    except KeyboardInterrupt:      # Ctrl + C stops the app without a traceback
        sys.exit(0)
import evaluate
import recovery_tool

HERE = Path(__file__).resolve().parent
REQUESTS = HERE / "requests.csv"
LAST = HERE / "last_run.txt"     # folder of the latest recovery

st.set_page_config(page_title="File Recovery", page_icon="🗂️", layout="wide")
st.markdown("""<style>
[data-testid="stSidebar"]{border-right:1px solid #E4E6F2}
[data-testid="stVerticalBlockBorderWrapper"]{background:#fff;border-radius:10px}
[data-testid="stMetric"]{background:#1D2142;border-radius:10px;padding:14px 18px}
[data-testid="stMetric"] *{color:#fff}
h1{font-size:1.6rem} h3{font-size:1.05rem}
/* hide Deploy, the three-dot menu and the running / Stop indicator */
[data-testid="stAppDeployButton"],.stDeployButton,#MainMenu,
[data-testid="stMainMenu"],[data-testid="stStatusWidget"]{display:none !important}
</style>""", unsafe_allow_html=True)


def secret(name, default=None):
    try:
        return st.secrets.get(name, default)
    except Exception:          # secrets file is missing or has a typing mistake
        return default


# drive tools are shown only when other computers cannot open this page
LOCAL = st.get_option("server.address") in ("localhost", "127.0.0.1")


def send_email(ext, value, offset, samples):
    sender, password = secret("EMAIL_ADDRESS"), secret("EMAIL_APP_PASSWORD")
    if not sender or not password:
        return "EMAIL_ADDRESS or EMAIL_APP_PASSWORD is missing in .streamlit/secrets.toml"
    msg = EmailMessage()
    msg["Subject"] = f"New file type request: .{ext}"
    msg["From"] = sender
    msg["To"] = secret("EMAIL_TO", "anuraggoyal001156@gmail.com")
    msg.set_content(f"Extension: {ext}\nHeader (hex): {value.hex(' ')}\n"
                    f"Position: {offset}\nSample files: {len(samples)}")
    size = 0
    for i, sample in enumerate(samples, 1):
        data = sample.getvalue()
        size += len(data)
        if size <= 10 * 1024 * 1024:     # keep the email small
            # .bin name, because Gmail blocks some file types
            msg.add_attachment(data, maintype="application", subtype="octet-stream",
                               filename=f"sample{i}_{ext}.bin")
    try:
        with smtplib.SMTP("smtp.gmail.com", 587, timeout=30) as smtp:
            smtp.starttls(context=ssl.create_default_context())
            smtp.login(sender, password.replace(" ", ""))
            smtp.send_message(msg)
        return ""
    except (smtplib.SMTPException, OSError) as e:
        print("Email failed:", e)
        return f"{type(e).__name__}: {e}"


def run_recovery(cmd, folder):
    bar, box, lines = st.progress(0.0, "Scanning"), st.empty(), deque(maxlen=12)
    proc = subprocess.Popen(cmd, cwd=folder, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True, errors="replace")
    try:
        for line in proc.stdout:
            lines.append(line.rstrip())
            box.code("\n".join(lines), language=None)
            if found := re.search(r"Progress: ([\d.]+)%", line):
                bar.progress(min(float(found[1]) / 100, 1.0), "Scanning")
        ok = proc.wait() == 0 and not any("| ERROR |" in x for x in lines)
    finally:
        if proc.poll() is None:
            proc.kill()
    bar.progress(1.0 if ok else 0.0, "Scan finished" if ok else "Scan failed. Read the log below.")
    return ok


def collect(folder):
    rows = []
    for p in folder.rglob("*"):
        if p.is_file() and p.suffix != ".log":
            parts = p.name.split("_")
            offset = int(parts[1]) if len(parts) > 3 and parts[1].isdigit() else 0
            rows.append({"File": p.name, "Type": p.parent.name,
                         "Size (KB)": round(p.stat().st_size / 1024, 1),
                         "Position (MB)": round(offset / 1048576, 2)})
    return pd.DataFrame(rows)


def log_stats(folder):
    """Read the Recovery Summary that the tool wrote in this run's log."""
    text = "".join(p.read_text(errors="replace") for p in folder.glob("recovery_*.log"))
    labels = {"Skipped candidates": "False positives detected and skipped",
              "Data scanned": "Total data scanned", "Time taken": "Time elapsed"}
    stats = {}
    for name, label in labels.items():
        found = re.search(label + r": (.+)", text)
        stats[name] = found[1].strip() if found else "n/a"
    return stats, "Recovery Summary" in text


DEMO_TYPES = ["jpg", "png", "gif", "pdf", "zip", "docx", "xlsx", "pptx"]
DEMO_LIMIT_MB = 20


def demo_scan(image, types):
    """Online version: scan an uploaded image in a private temporary folder."""
    for old in Path(tempfile.gettempdir()).glob("demo_*"):     # remove old visitors' files
        if time.time() - old.stat().st_mtime > 3600:
            shutil.rmtree(old, ignore_errors=True)
    folder = Path(tempfile.mkdtemp(prefix="demo_"))
    source = folder.with_name(folder.name + ".img")
    source.write_bytes(image)
    try:
        ok = run_recovery([sys.executable, "-u", str(HERE / "recovery_tool.py"),
                           str(source), str(folder), "-d", "--timeout", "2",
                           "-t", *types], folder)
    finally:
        source.unlink(missing_ok=True)
    return folder, ok


def demo_recover():
    st.title("Try file recovery")
    st.info(f"Online demo: upload a test disk image (up to {DEMO_LIMIT_MB} MB). "
            "It is processed on a public server, so don't upload private files. "
            "To scan a real drive, download the project and run it on your computer.")
    with st.container(border=True):
        up = st.file_uploader("Disk image", type=["img", "dd", "raw", "bin"])
        types = st.multiselect("File types", DEMO_TYPES, default=["jpg", "png", "pdf", "zip"])
        start = st.button("Start recovery", type="primary")
    if start:
        if not up or not types:
            st.error("Upload a disk image and choose at least one file type.")
        elif up.size > DEMO_LIMIT_MB * 1024 * 1024:
            st.error(f"The image is larger than {DEMO_LIMIT_MB} MB. Use a smaller one.")
        else:
            if old := st.session_state.get("folder"):
                shutil.rmtree(old, ignore_errors=True)
            folder, ok = demo_scan(up.getvalue(), types)
            st.session_state["folder"] = str(folder)
            if ok:
                st.success(f"{len(collect(folder))} files recovered. Open Dashboard to see them.")
    folder = st.session_state.get("folder")
    if folder and Path(folder).is_dir():
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as z:
            for p in Path(folder).rglob("*"):
                if p.is_file() and p.suffix != ".log":
                    z.write(p, p.relative_to(folder))
        st.download_button("Download recovered files", buffer.getvalue(), "recovered.zip")


def dashboard():
    st.title("Recovery dashboard")
    # online, each visitor sees only their own run
    saved = (LAST.read_text(encoding="utf-8") if LOCAL and LAST.exists()
             else st.session_state.get("folder", ""))
    if not saved or not Path(saved).is_dir():
        st.info("No results yet. Open Recover files and run a scan.")
        return
    folder = Path(saved)
    df = collect(folder)
    stats, complete = log_stats(folder)
    if LOCAL:
        st.caption(f"Last recovery: {folder}")
    if not complete:
        st.warning("This scan did not finish, so some numbers are missing.")

    metrics = {"Files recovered": len(df),
               "File types": df["Type"].nunique() if len(df) else 0,
               "Recovered size (MB)": f"{df['Size (KB)'].sum() / 1024:.2f}" if len(df) else "0",
               **stats}
    cols = st.columns(3)
    for n, (name, value) in enumerate(metrics.items()):
        cols[n % 3].metric(name, value)

    by_type = None
    if len(df):
        by_type = df.groupby("Type")["Size (KB)"].agg(["count", "sum", "mean"]).round(1)
        by_type.columns = ["Files", "Total KB", "Average KB"]
        left, right = st.columns(2)
        with left.container(border=True):
            st.subheader("Files by type")
            st.bar_chart(by_type["Files"], color="#4F52E8")
        with right.container(border=True):
            st.subheader("Size by type (KB)")
            st.bar_chart(by_type["Total KB"], color="#8B8DF2")
        with st.container(border=True):
            st.subheader("Where files were found on the drive")
            st.scatter_chart(df, x="Position (MB)", y="Size (KB)", color="Type")
        st.dataframe(df, hide_index=True)

    st.subheader("Recovery success")
    ups = st.file_uploader("Add your original test files to measure success in percent",
                           accept_multiple_files=True)
    accuracy = []
    if ups:
        outputs = [p.read_bytes() for p in folder.rglob("*")
                   if p.is_file() and p.suffix != ".log"]
        rows = []
        for up in ups:
            original = up.getvalue()
            best = max((evaluate.compare(original, o) for o in outputs), default=0)
            rows.append({"File": up.name, "Result": evaluate.LABELS[best]})
        result = pd.DataFrame(rows)
        counts = result["Result"].value_counts().reindex(evaluate.LABELS[::-1], fill_value=0)
        a, b = st.columns(2)
        exact = evaluate.percent(counts["Exact"], len(result))
        full = evaluate.percent(counts["Exact"] + counts["Extra data"], len(result))
        a.metric("Exact recovery", exact)
        b.metric("Complete content", full)
        st.bar_chart(counts, color="#4F52E8")
        accuracy = [f"Exact recovery: {exact}", f"Complete content: {full}", ""]
        accuracy += [f"- {r['File']}: {r['Result']}" for r in rows]

    report = ["# File Recovery Report", f"Run: {folder.name}", "", "## Summary"]
    report += [f"- {k}: {v}" for k, v in metrics.items()]
    if by_type is not None:
        report += ["", "## By file type", "| Type | Files | Total KB | Average KB |", "|---|---|---|---|"]
        report += [f"| {t} | {int(r['Files'])} | {r['Total KB']} | {r['Average KB']} |"
                   for t, r in by_type.iterrows()]
    report += ["", "## Recovery success"]
    report += accuracy or ["Not measured: original files were not provided."]
    st.download_button("Download report", "\n".join(report) + "\n",
                       f"report_{folder.name}.md", type="primary")


def recover():
    st.title("Recover files")
    with st.container(border=True):
        source = st.text_input("Drive or disk image", placeholder=r"\\.\E:  or  /dev/sdb1  or  disk.img")
        output = st.text_input("Save results to (use a different drive)", "recovered")
        types = st.multiselect("File types", sorted(recovery_tool.FILE_SIGNATURES),
                               default=["jpg", "png", "pdf", "zip"])
        a, b, c = st.columns(3)
        block = a.selectbox("Block size (bytes)", [512, 1024, 4096])
        limit = b.number_input("Scan limit in MB (0 = all)", 0, step=100)
        timeout = c.number_input("Time limit in minutes (0 = none)", 0, step=5)
        deep = st.toggle("Deep scan (use end markers for JPG, PDF, GIF)", True)
        start = st.button("Start recovery", type="primary")

    if start:
        source, output = source.strip().strip('"'), output.strip().strip('"')
        if re.fullmatch(r"[A-Za-z]:\\?", source):      # G: or G:\ means the whole drive
            source = "\\\\.\\" + source[:2]
        raw = source.startswith(("\\\\.\\", "/dev/"))
        if not source or not types:
            st.error("Enter a drive or image and choose at least one file type.")
        elif not raw and not Path(source).is_file():
            st.error("That disk image was not found. Check the path.")
        else:
            folder = Path(output).resolve() / datetime.now().strftime("run_%Y%m%d_%H%M%S")
            folder.mkdir(parents=True, exist_ok=True)
            cmd = [sys.executable, "-u", str(HERE / "recovery_tool.py"),
                   source if raw else str(Path(source).resolve()), str(folder),
                   "-b", str(block), "-t", *types]
            if deep: cmd.append("-d")
            if limit: cmd += ["--max-size", str(limit)]
            if timeout: cmd += ["--timeout", str(timeout)]
            else: cmd += ["--timeout", "0"]
            ok = run_recovery(cmd, folder)
            st.session_state["folder"] = str(folder)
            LAST.write_text(str(folder), encoding="utf-8")
            if ok:
                st.success(f"{len(collect(folder))} files recovered. Open Dashboard to see them.")

def request_type():
    st.title("Request a new file type")
    with st.form("request", border=True):
        ext = st.text_input("Extension", placeholder="abc").strip().lower().lstrip(".")
        header = st.text_input("Header bytes in hex", placeholder="89 50 4E 47")
        offset = st.number_input("Header position in the file (bytes)", 0)
        samples = st.file_uploader("Sample files", accept_multiple_files=True)
        send = st.form_submit_button("Send request", type="primary")
    if send:
        try:
            value = bytes.fromhex(header)
        except ValueError:
            value = b""
        if not re.fullmatch(r"[a-z0-9]{1,10}", ext) or len(value) < 4:
            st.error("Use a short extension and at least 4 header bytes.")
        elif ext in recovery_tool.FILE_SIGNATURES:
            st.error("That file type is already supported.")
        elif not samples or any(s.getvalue()[offset:offset + len(value)] != value for s in samples):
            st.error("Every sample file must contain these bytes at that position.")
        else:
            new = not REQUESTS.exists()
            with REQUESTS.open("a", newline="") as f:
                w = csv.writer(f)
                if new: w.writerow(["extension", "hex", "offset", "date"])
                w.writerow([ext, value.hex(), offset, datetime.now().date()])
            error = send_email(ext, value, offset, samples)
            if not error:
                st.success("Request sent. An admin will review it.")
            else:
                st.error("The request was saved, but the email could not be sent.")
                if LOCAL:      # visitors on a public site do not see the details
                    st.caption(error)
    if LOCAL and REQUESTS.exists():
        st.subheader("Waiting for review")
        st.dataframe(pd.read_csv(REQUESTS, dtype=str), hide_index=True)
        st.caption("Admin: to approve, add the signature to signatures.csv and restart the app.")


st.sidebar.header("File Recovery")
pages = [st.Page(dashboard, title="Dashboard", default=True),
         st.Page(recover if LOCAL else demo_recover, title="Recover files"),
         st.Page(request_type, title="Request file type")]
st.navigation(pages).run()

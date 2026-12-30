"""Lightweight local HTTP server providing one-click browser download links for all project deliverables."""
import mimetypes
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote

SERVE_DIR = Path(r"C:\Users\neela\Downloads\Stock_Market_Project")
PORT = 8502

FILES = [
    ("STOCK_MARKET_ANALYSIS_AND_PREDICTION_REPORT.docx", "Editable Word Report (.docx)", "51 pages • 39 chapters + 5 appendices • Auto-updated TOC"),
    ("STOCK_MARKET_ANALYSIS_AND_PREDICTION_PRESENTATION.pptx", "Editable PowerPoint Deck (.pptx)", "20 widescreen slides • Speaker notes on every slide"),
    ("STOCK_MARKET_ANALYSIS_AND_PREDICTION_REPORT.pdf", "Final Academic Report (.pdf)", "Exact 50 A4 pages • Print-ready"),
    ("PRESENTATION_SLIDES_BACKUP.pdf", "Slides Backup (.pdf)", "20 slides • Instant PDF preview"),
]


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return

    def do_GET(self):
        path = unquote(self.path.split("?", 1)[0])
        if path in ("/", "/index.html"):
            cards = []
            for fname, label, meta in FILES:
                fp = SERVE_DIR / fname
                size_mb = f"{fp.stat().st_size / (1024 * 1024):.2f} MB" if fp.exists() else "Missing"
                cards.append(
                    f"""
                    <div class="card">
                        <div>
                            <div class="title">{label}</div>
                            <div class="meta">{meta} &bull; {size_mb}</div>
                            <div class="fname">{fname}</div>
                        </div>
                        <a class="btn" href="/{fname}" download="{fname}">Download</a>
                    </div>
                    """
                )
            html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Stock Market Analysis &amp; Prediction — Downloads</title>
<style>
  body {{ margin:0; font-family:Inter,Segoe UI,Arial,sans-serif; background:#0B0F19; color:#E6EDF7; display:flex; justify-content:center; padding:48px 20px; }}
  .wrap {{ max-width:760px; width:100%; }}
  h1 {{ margin:0 0 6px; font-size:26px; color:#F8FAFC; }}
  .sub {{ color:#94A3B8; font-size:14px; margin-bottom:28px; }}
  .card {{ background:#131926; border:1px solid #232D42; border-radius:12px; padding:18px 22px; margin-bottom:14px; display:flex; align-items:center; justify-content:space-between; gap:16px; }}
  .title {{ font-weight:700; font-size:16px; color:#F8FAFC; }}
  .meta {{ font-size:13px; color:#94A3B8; margin-top:4px; }}
  .fname {{ font-size:11px; color:#64748B; margin-top:4px; font-family:Consolas,monospace; }}
  .btn {{ background:#38BDF8; color:#0B0F19; text-decoration:none; font-weight:700; padding:10px 18px; border-radius:8px; font-size:14px; white-space:nowrap; }}
  .btn:hover {{ background:#7DD3FC; }}
  .dash {{ margin-top:24px; padding:14px 18px; border-radius:10px; background:#131B2E; border:1px solid #3730A3; font-size:14px; }}
  .dash a {{ color:#818CF8; font-weight:700; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>STOCK MARKET ANALYSIS &amp; PREDICTION</h1>
  <div class="sub">Using Statistical, Machine Learning and Deep Learning Techniques &bull; R25 MDS-308 Deliverables</div>
  {''.join(cards)}
  <div class="dash">Live Interactive Dashboard: <a href="http://localhost:8501" target="_blank">http://localhost:8501</a></div>
</div>
</body>
</html>"""
            body = html.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        fname = path.lstrip("/")
        if fname in {f[0] for f in FILES}:
            fp = SERVE_DIR / fname
            if fp.exists():
                ctype = mimetypes.guess_type(str(fp))[0] or "application/octet-stream"
                data = fp.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Disposition", f'attachment; filename="{fname}"')
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
                return

        self.send_response(404)
        self.end_headers()


if __name__ == "__main__":
    srv = ThreadingHTTPServer(("localhost", PORT), Handler)
    srv.daemon_threads = True
    srv.allow_reuse_address = True
    srv.serve_forever()

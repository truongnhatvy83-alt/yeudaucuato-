"""Create a print-ready QR code after the website has been published."""
import argparse
from pathlib import Path
from urllib.parse import urlparse
import qrcode

parser = argparse.ArgumentParser(description="Create a QR code for your Christmas gift website.")
parser.add_argument("url", help="The public HTTPS URL of the published gift website")
parser.add_argument("--output", default="christmas_gift_qr.png", help="Output PNG filename")
args = parser.parse_args()
parsed = urlparse(args.url)
if parsed.scheme != "https" or not parsed.netloc:
    raise SystemExit("Please enter the full public HTTPS website URL, e.g. https://username.github.io/christmas-gift/")
qr = qrcode.QRCode(version=None, error_correction=qrcode.constants.ERROR_CORRECT_H, box_size=14, border=4)
qr.add_data(args.url)
qr.make(fit=True)
img = qr.make_image(fill_color="#142018", back_color="white").convert("RGB")
img.save(Path(args.output))
print(f"QR saved to: {Path(args.output).resolve()}")

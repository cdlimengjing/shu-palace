raise RuntimeError("Historical cloud code for review only. No billing or execution from archive.")
"""Identical Linux release. No deployment, stored datasets or third-party Blender builds."""
import modal
from decimal import Decimal
SHA="dacb8264197a3f7fda6001285a5a506fc97ee943881261c2c3bd63c882f22e05"
URL="https://download.blender.org/release/Blender5.3/blender-5.3.0-linux-x64.tar.xz"
def runtime():
 return (modal.Image.debian_slim(python_version="3.11")
     .apt_install("xz-utils","curl","ca-certificates","libxrender1","libxi6","libxfixes3","libxkbcommon0","libxext6","libxxf86vm1","libsm6","libxrandr2","libgl1","libegl1","libgomp1","libfontconfig1","libdbus-1-3","libwayland-client0")
     .run_commands(f"curl --fail -L --max-time 400 --retry 1 '{URL}' -o /tmp/b.tar.xz && echo '{SHA}  /tmp/b.tar.xz' | sha256sum -c - && mkdir /opt/bl && tar -xf /tmp/b.tar.xz --strip-components=1 -C /opt/bl && /opt/bl/blender --version && unlink /tmp/b.tar.xz")
     .env({"LANG":"C.UTF-8","PYTHONUNBUFFERED":"1","NVIDIA_DRIVER_CAPABILITIES":"compute,utility,graphics"}))
if __name__=="__main__":
 b=modal.Workspace.from_context().billing.summary()
 print("Metered",b.metered_cost,"billed",b.billed_cost,flush=True)
 if Decimal(b.metered_cost)>Decimal("2.00") or Decimal(b.billed_cost)>0:raise SystemExit("Preflight stopped")
 with modal.enable_output():
  with modal.App("jincheng-blender53-build").run() as app:
   print("Image ready",runtime().build(app).object_id,flush=True)

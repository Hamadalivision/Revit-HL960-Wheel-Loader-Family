# Runs a stage of the ANSORI HL960 build inside Revit. Usage (execute_revit_code):
#   STAGE = "parts:pinboss,lugs"; exec(open(r"...\05_code\partE\run_wl.py").read())
import System
p = r"D:\BIM TWIN RESEARCH\PAPER_LLM_EXCLUSION_ZONES_AutCon2027\05_code\partE\wl_build.py"
g = {"__revit__": __revit__, "__name__": "wl"}
out = []
try:
    exec(compile(System.IO.File.ReadAllText(p), p, "exec"), g)
    if STAGE.startswith("parts"):
        names = STAGE[6:].split(",") if ":" in STAGE else None
        out = g["build_parts"](names)
    elif STAGE == "main":
        out = g["build_main"]()
    elif STAGE.startswith("qa:"):
        out = g["build_qa"](STAGE[3:])
    elif STAGE.startswith("py:"):
        out = [str(eval(STAGE[3:], g))]
except Exception as e:
    import traceback
    out = list(g.get("LOG", [])) + ["EXC " + traceback.format_exc()[-1800:]]
for line in out[-90:]:
    print(line)

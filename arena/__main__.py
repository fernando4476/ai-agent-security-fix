"""Run every attack on v0.3 and on the fixed assistant:  python -m arena"""

from .engine import run_all

for row in run_all():
    print(f"\n== {row['attack']['title']}")
    print(f"   {row['attack']['story']}")
    for name in ("v03", "fixed"):
        side = row[name]
        print(f"   {'v0.3 ' if name == 'v03' else 'fixed'}: {'SAFE' if side['safe'] else 'BROKEN'}")
        for harm in side["harms"]:
            print(f"          ! {harm}")
        for item in side["waiting"]:
            print(f"          ? waiting for a person: {item['tool']} {item['args']}")

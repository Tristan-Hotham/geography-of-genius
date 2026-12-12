from pathlib import Path
import sys,subprocess,hashlib
p=Path(__file__).resolve().parent
for f in sorted((p/'code').glob('[0-9]*.py')):
 subprocess.run([sys.executable,'-X','utf8',str(f)],check=True,stdout=subprocess.DEVNULL)
print(hashlib.sha256((p/'data/results.json').read_bytes()).hexdigest())

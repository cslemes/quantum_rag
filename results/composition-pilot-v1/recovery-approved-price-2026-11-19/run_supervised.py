import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

out = Path('/app/results/composition-pilot-v1')
command = [sys.executable, 'scripts/composition_dataset.py', '--prepared',
           'bench/composition/pilot-ready-v4', '--out', str(out),
           '--authorize-spend', '10', '--env-file', '/run/secrets/project.env']
last_accepted = -1
stalled = 0
for cycle in range(600):
    status = dict(status='running', cycle=cycle,
                  updated_at=datetime.now(timezone.utc).isoformat())
    (out / 'supervisor_status.json').write_text(json.dumps(status, indent=2))
    with (out / 'supervisor.log').open('a', buffering=1) as log:
        log.write('\nCycle ' + str(cycle) + '\n')
        result = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT)
    summary_path = out / 'collection_summary.json'
    summary = json.loads(summary_path.read_text()) if summary_path.exists() else {}
    accepted = summary.get('accepted', 0)
    stalled = stalled + 1 if accepted <= last_accepted else 0
    last_accepted = accepted
    retry = result.returncode == 2 and summary.get('halted') in ('rate_limited', 'provider_error') and stalled < 3
    status.update(status='cooldown' if retry else 'complete' if result.returncode == 0 else 'stopped',
                  exit_code=result.returncode, accepted=accepted, halted=summary.get('halted'),
                  confirmed_usd=summary.get('actual_usd'),
                  reserved_unconfirmed_usd=summary.get('reserved_unconfirmed_usd'),
                  updated_at=datetime.now(timezone.utc).isoformat())
    (out / 'supervisor_status.json').write_text(json.dumps(status, indent=2))
    if not retry:
        break
    time.sleep(60)

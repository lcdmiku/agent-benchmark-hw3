from pathlib import Path
import subprocess,tempfile
for stage in ['initial','revision']:
 s=Path('tasks/task-018/steps',stage).resolve()
 with tempfile.TemporaryDirectory() as w:
  subprocess.run(['python','-I',s/'solution/solve.py'],cwd=w,check=True)
  p=Path(w,'billing.py')
  old='state["cancellations"][booking_id] = event'
  assert old in p.read_text()
  p.write_text(p.read_text().replace(old,'''start = datetime.fromisoformat(event["starts_at"])
        state["cancellations"][booking_id] = [event["venue"], (datetime.fromisoformat(event["ends_at"])-start).total_seconds(), (start-datetime.fromisoformat(event["cancelled_at"])).total_seconds()]'''))
  print(stage,'duration only',subprocess.run(['python','-I',s/'tests/verify.py'],cwd=w).returncode)

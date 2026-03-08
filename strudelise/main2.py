import argparse
from pathlib import Path
from parse_midi import parse_midi
from markov_model import MarkovModel

p = argparse.ArgumentParser()
p.add_argument("--path", required=True)
p.add_argument("--num_files", type=int, default=200)
args = p.parse_args()

path = Path(args.path)

midi_files = []
if path.is_dir():
  midi_files.extend(path.rglob("*.mid"))
  midi_files.extend(path.rglob("*.midi"))
  midi_files = midi_files[:args.num_files]
else:
  midi_files.append(path)
  
inp = ""
stack = []

while inp != "exit":
  part = input("Enter part (drum, piano, bass)")
  order = int(input("Enter markov model order"))
  num_bars = int(input("Enter the number of bars"))
  min_length = int(input("Enter the minimum length of a bar"))
  max_length = int(input("Enter the maximum length of a bar"))
  maintain_tempo = bool(input("Maintain tempo across bars? (True, False)"))
  overlay_bars = bool(input("Overlay bars? (True, False)"))
  
  sequences = []
  
  for file in midi_files:
    try:
      tracks = parse_midi(file, part=part)
      flattened_track = [note for track in tracks for note in track]
      sequences.append(flattened_track)
    except:
      continue
  
  print(f" === Loaded sequences ===")
  print(f"""
    Part: {part}
    Markov Order: {order}
    Bars: {num_bars}
    Min length: {min_length}
    Max length: {max_length}
    Overlay bars: {overlay_bars}
        """)
  
  print(f"=== Training Model ===")
  
  model = MarkovModel(order=order)
  model.train(sequences)
  
  bars = model.generate(num_bars=num_bars, min_length=min_length, max_length=max_length)
  bars = [f"[{" ".join(bar)}]{f'@{len(bar)}' if maintain_tempo else ""}" for bar in bars]
  
  if overlay_bars:
    strudel_sequence = ", ".join(bars)
  else:
    strudel_sequence = f"<{" ".join(bars)}>"
    
  if part == "piano":
    strudel_sequence = f'note("{strudel_sequence}").sound("piano")'
  elif part == "bass":
    strudel_sequence = f'note("{strudel_sequence}").sound("sine")'
  elif part == "drum":
    strudel_sequence = f'sound("{strudel_sequence}")'
    
  stack.append(strudel_sequence)
  
  inp = input("Add another track to the stack? ('exit' to quit)")
  
strudel_code = f'''stack(
  {",\n".join(stack)}
)'''
  
print(strudel_code)
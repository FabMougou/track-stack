import argparse
from pathlib import Path
from parse_midi import parse_midi
from markov_model import MarkovModel

p = argparse.ArgumentParser()
p.add_argument("--path", required=True)
p.add_argument("--order", type=int, default=1)
p.add_argument("--parts", nargs="+", choices=["piano", "drum", "bass"], default="drum")
p.add_argument("--num_bars", type=int, default=1)
p.add_argument("--min_length", type=int, default=4)
p.add_argument("--max_length", type=int, default=4)
p.add_argument("--overlay_bars", action="store_true")
args = p.parse_args()


# === Load MIDI files ====
path = Path(args.path)
parts = args.parts

print(parts)

midi_files = []
if path.is_dir():
  midi_files.extend(path.rglob("*.mid"))
  midi_files = midi_files[:200]
  print(len(midi_files))
else:
  midi_files.append(path)
  

part_sequences = {
  "piano": [],
  "drum": [],
  "bass": [],
}

for file in midi_files:
  for part in parts:
    try:
      tracks = parse_midi(file, part=part)
      flattened_track = [note for track in tracks for note in track]
      part_sequences[part].append(flattened_track)
    except Exception as e:
      continue

print(f"=== Loaded sequences tracks from {path} ===")
print(f"Drum: {len(part_sequences["drum"])}")
print(f"Piano: {len(part_sequences["piano"])}")
print(f"Bass: {len(part_sequences["bass"])}")

# === Generate melody ===


part_bars = {
  "piano": [],
  "drum": [],
  "bass": [],
}

for part in parts:
  model = MarkovModel(order=args.order)
  model.train(part_sequences[part])
  
  bars = model.generate(num_bars=args.num_bars, min_length=args.min_length, max_length=args.max_length)
  part_bars[part] = [f"[{" ".join(bar)}]" for bar in bars]
  
  if args.overlay_bars == True:
    print(f"{part}: {", ".join(part_bars[part])}")
  else:
    print(f"{part}: <{" ".join(part_bars[part])}>")
    
# model = MarkovModel(order=args.order)
# model.train(sequences)

# overlayed = False

# bars = model.generate(num_bars=args.num_bars, min_length=args.min_length, max_length=args.max_length)
# bars = [f"[{" ".join(bar)}]" for bar in bars]

# if overlayed:
#   print(", ".join(bars))
# else:
#   print(f"<{" ".join(bars)}>")

# # DRUMS python main.py --path datasets/groove --order 2 --num_bars 4 --min_length 2 --max_length 8 --drums True
# # DRUMS 2 python main.py --path datasets/groove --order 2 --num_bars 3 --min_length 12 --max_length 16 --drums True


# python main.py --path datasets/groove  --order 2 --num_bars 3 --min_length 2 --max_length 6 --parts drum piano --overlay_bars False
# python main.py --path datasets/lmd_matched  --order 2 --num_bars 3 --min_length 2 --max_length 6 --parts drum piano --overlay_bars
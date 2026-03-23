import mido

NOTES = ["c", "c#", "d", "d#", "e", "f", "f#", "g", "g#", "a", "a#", "b"]

# Drum map obtained from https://musescore.org/sites/musescore.org/files/General%20MIDI%20Standard%20Percussion%20Set%20Key%20Map.pdf
DRUM_MAP = {
    35: "bd",   # Acoustic Bass Drum
    36: "bd",   # Bass Drum 1
    38: "sd",   # Acoustic Snare
    40: "sd",   # Electric Snare
    39: "cp",   # Hand Clap
    42: "hh",   # Closed Hi-Hat
    44: "hh",   # Pedal Hi-Hat
    45: "lt",   # Low Tom
    46: "oh",   # Open Hi-Hat
    47: "mt",   # Low-Mid Tom
    48: "mt",   # High-Mid Tom
    49: "cr",   # Crash Cymbal 1
    50: "ht",   # High Tom
    51: "rd",   # Ride Cymbal 1
    57: "cr",   # Crash Cymbal 2
    59: "rd",   # Ride Cymbal 2
}

# [REFERENCE 2]
def midi_to_note(n):
  # Clipping to match strudel's octaves 1-8
  octave = max(1, min(8, n // 12))
  octave = "" if octave == 1 else octave
  
  return f"{NOTES[n % 12]}{octave}"

# [REFERENCE 1]
def track_notes(track, instrument_group="all"):
  notes = []
  channel_programs = {}  # Track program for each channel
  
  for msg in track:
    # Make note of program change
    if msg.type == 'program_change':
      channel_programs[msg.channel] = msg.program
    
    # Only process note_on events
    if msg.type == 'note_on' and msg.velocity > 0:
      program = channel_programs.get(msg.channel, 0)
      
      # Percussion reserved for channel 9
      if instrument_group == "drum":
        if msg.channel == 9:
          notes.append(DRUM_MAP.get(msg.note, "~"))
      
      # Piano reserved for programs 0 - 7
      elif instrument_group == "piano":
        if 0 <= program <= 7:
          notes.append(midi_to_note(msg.note))
      
      # Bass reserved for programs 32 - 39
      elif instrument_group == "bass":
        if 32 <= program <= 39:
          notes.append(midi_to_note(msg.note))
          
      # No filtering otherwise
      else:
        notes.append(midi_to_note(msg.note))
  
  return notes

def parse_midi(path, instrument_group="all"):
  midi = mido.MidiFile(path)
  all_tracks = [track_notes(t, instrument_group) for t in midi.tracks]
  
  return all_tracks

def get_sequences(midi_files, instrument_group):
  sequences = []
  errors = 0
  for file in midi_files:
    try:
      tracks = parse_midi(file, instrument_group=instrument_group)
      # Flatten tracks into one sequence
      flattened = [note for track in tracks for note in track]
      if flattened:
        sequences.append(flattened)
    except Exception:
      errors += 1

  return sequences, errors
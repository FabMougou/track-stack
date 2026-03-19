import numpy as np

def _maintain_tempo(bars):
  return [f"{bar}{'@' + str(len(bar))}" for bar in bars]

def adjust_instrument_group(strudel_sequence, instrument_group):
  if instrument_group == "piano":
    strudel_sequence = f'note("{strudel_sequence}").sound("piano")'
  elif instrument_group == "bass":
    strudel_sequence = f'note("{strudel_sequence}").sound("sine")'
  elif instrument_group == "drum":
    strudel_sequence = f'sound("{strudel_sequence}")'
  
  return strudel_sequence

def apply_delay(strudel_sequence, min_delay, max_delay):
  if min_delay == max_delay == 0:
    return strudel_sequence
  
  delay = "{:.2f}".format(np.random.uniform(min_delay, max_delay))
  strudel_sequence += f".delay({delay})" 
  
  return strudel_sequence

def apply_speed(strudel_sequence, min_speed, max_speed):
  if min_speed == max_speed == 1:
    return strudel_sequence
  
  speed = "{:.2f}".format(np.random.uniform(min_speed, max_speed))
  strudel_sequence += f".speed({speed})" 
  
  return strudel_sequence

def apply_bpm(strudel_sequence, bpm):
  if bpm == 120:
    return strudel_sequence
  else:
    return strudel_sequence + f".cpm({bpm})"
  
def to_strudel(bars, bpm, min_delay, max_delay, min_speed, max_speed, maintain_tempo, overlay_bars, instrument_group):
  
  # Join notes in each bar and adjust tempo if mainain_tempo
  # formatted_bars = [f"[{' '.join(bar)}]" for bar in bars]
  
  formatted_bars = [
    f"[{' '.join(bar)}]{'@' + str(len(bar)) if maintain_tempo else ''}"
    for bar in bars
  ]
  
  # Adjust tempo
  # if maintain_tempo:
  #   formatted_bars = _maintain_tempo(formatted_bars)
  
  # Join bars into a strudel sequence
  if overlay_bars:
    strudel_sequence = ", ".join(formatted_bars)
  else:
    strudel_sequence = f"<{' '.join(formatted_bars)}>"

  # Add sound based on instrument_group to strudel sequence
  strudel_sequence = adjust_instrument_group(strudel_sequence, instrument_group)
  strudel_sequence = apply_delay(strudel_sequence, min_delay, max_delay)
  strudel_sequence = apply_speed(strudel_sequence, min_speed, max_speed)
  strudel_sequence = apply_bpm(strudel_sequence, bpm)
  
  return strudel_sequence
  
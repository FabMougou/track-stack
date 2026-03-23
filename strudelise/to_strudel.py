import numpy as np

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

def apply_cpm(strudel_sequence, cpm):
  if cpm == 30:
    return strudel_sequence
  
  return strudel_sequence + f".cpm({cpm})"
  
def to_strudel(bars, cpm, min_delay, max_delay, min_speed, max_speed, overlay_bars, instrument_group):

  # Whitespace-separate tokens in each bar, and wrap it in []
  formatted_bars = [f"[{' '.join(bar)}]" for bar in bars]
  
  # Join bars with comma if overlayed, or whitespace and wrap in <> if sequential
  if overlay_bars:
    strudel_sequence = ", ".join(formatted_bars)
  else:
    strudel_sequence = f"<{' '.join(formatted_bars)}>"

  # Add instrument semantics based on instrument_group to strudel sequence
  strudel_sequence = adjust_instrument_group(strudel_sequence, instrument_group)
  #Add delay, speed and cpm transforms to strudel sequence
  strudel_sequence = apply_delay(strudel_sequence, min_delay, max_delay)
  strudel_sequence = apply_speed(strudel_sequence, min_speed, max_speed)
  strudel_sequence = apply_cpm(strudel_sequence, cpm)
  
  return strudel_sequence
  
import numpy as np

def _maintain_tempo(bars):
  return [f"{bar}{'@' + str(len(bar))}" for bar in bars]

def _adjust_style(strudel_sequence, style):
  if style == "piano":
    strudel_sequence = f'note("{strudel_sequence}").sound("piano")'
  elif style == "bass":
    strudel_sequence = f'note("{strudel_sequence}").sound("sine")'
  elif style == "drum":
    strudel_sequence = f'sound("{strudel_sequence}")'
  
  return strudel_sequence

def _apply_delay(strudel_sequence, min_delay, max_delay):
  if min_delay == max_delay == 0:
    return strudel_sequence
  
  delay = "{:.2f}".format(np.random.uniform(min_delay, max_delay))
  strudel_sequence += f".delay({delay})" 
  
  return strudel_sequence

def _apply_speed(strudel_sequence, min_speed, max_speed):
  if min_speed == max_speed == 1:
    return strudel_sequence
  
  speed = "{:.2f}".format(np.random.uniform(min_speed, max_speed))
  strudel_sequence += f".speed({speed})" 
  
  return strudel_sequence
  
def to_strudel(bars, min_delay, max_delay, min_speed, max_speed, maintain_tempo, overlay_bars, style):
  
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

  # Add sound based on style to strudel sequence
  strudel_sequence = _adjust_style(strudel_sequence, style)
  
  strudel_sequence = _apply_delay(strudel_sequence, min_delay, max_delay)
  
  strudel_sequence = _apply_speed(strudel_sequence, min_speed, max_speed)
  
  return strudel_sequence
  
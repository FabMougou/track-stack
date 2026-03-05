import numpy as np
import random
from collections import defaultdict, namedtuple
import mido

# Adapted from https://github.com/omgimanerd/markov-music/blob/master/src/markov_chain.py
NOTES = ["a", "a#", "b", "c", "c#", "c", "d#", "e", "f", "f#", "g", "g#"]

class MarkovModel():
  def __init__(self, order=2):
    self.order = order
    self.counts = defaultdict(lambda: defaultdict(int))
    self.probs = defaultdict(lambda: defaultdict(float))
    self.starts = []
    
  def train(self, sequences):
    for seq in sequences:
      if len(seq) > self.order:
        self.starts.append(tuple(seq[:self.order]))
      
      for i in range(len(seq) - self.order):
        self.counts[tuple(seq[i:i+self.order])][seq[i+self.order]] += 1
        
    self.probs = {state: {note: count/sum(dist.values()) for note, count in dist.items()}
                  for state, dist in self.counts.items()}
    
  def generate(self, num_bars=1, min_length=4, max_length=4):
    
    if self.order > min_length:
      print(f"min_length must be larger than the order of the markov model ({self.order})")
      return
    
    melody = []

    for b in range(num_bars):
      length = random.randint(min_length, max_length)
      bar = list(random.choice(self.starts))
      for _ in range(length - self.order):
        state = tuple(bar[-self.order:])
        dist = self.probs.get(state)
        
        if dist is None:
          bar.append(random.choices(NOTES))
          continue
        
        notes, weights = zip(*dist.items())
        bar.append(random.choices(notes, weights)[0])
      
      melody.append(bar)
    return melody
        
      
import numpy as np
import random
from collections import defaultdict, Counter
from itertools import combinations
import nltk
import math
import mido


# Improvements to markov model
# [ ] Temperature
# [x] Smoothing (add small epsilon to all counts)
# Need to get all possible combinations of order x notes/sounds
# [ ] Add rest token
# [ ] Repetition penalty (force restart of loop using new start state?)

def add_octaves_to_notes(notes, to=8):
  new_notes = []
  for note in notes:
    new_notes.append(note)
    for i in range(2, to+1):
      new_notes.append(note + str(i))

  return new_notes

NOTES = add_octaves_to_notes(["c", "c#", "d", "d#", "e", "f", "f#", "g", "g#", "a", "a#", "b"])
BASS_NOTES = add_octaves_to_notes(["c", "c#", "d", "d#", "e", "f", "f#", "g", "g#", "a", "a#", "b"], to=3)
# NOTES = ["c", "c#", "d", "d#", "e", "f", "f#", "g", "g#", "a", "a#", "b"]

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
    "rest_placeholder": "~"
}

# Kneser-Ney Model adapted from https://github.com/smilli/kneser-ney/blob/master/kneser_ney.py
class MarkovModel():
  def __init__(self, order=2, discount=0.75, instrument_group="all"):
    self.order = order
    self.discount = discount
    self.instrument_group = instrument_group
    self.vocab = self._instrument_group_vocab()
    
  # [REFERENCE 3]
  def _instrument_group_vocab(self):
    if self.instrument_group == "drum":
      return sorted(set(DRUM_MAP.values()))
    elif self.instrument_group == "bass":
      return BASS_NOTES
    else:
      return NOTES
    
  
  def train(self, sequences):
    self.starts = self._get_starts(sequences)
    kgram_counts = [self._get_kgram_count(sequences, k) for k in range(self.order + 1, 0, -1)]
    self.probs = self._calc_probs(kgram_counts)
  
  def _get_starts(self, sequences):
    starts = []
    for seq in sequences:
      if len(seq) > self.order:
        starts.append(tuple(seq[:self.order]))
    
    return starts
  
  def _get_kgram_count(self, sequences, k):
    kgram_count = Counter()
    for seq in sequences:
      kgram_count.update(nltk.ngrams(seq, k))
      
    return kgram_count
  
  def _calc_probs(self, orders):
    backoffs = []
    for order in orders[:-1]:
      backoff = self._calc_order_backoff_probs(order)
      backoffs.append(backoff)
    
    # Unigrams excluded from loop as they have no prefix
    orders[-1] = self._calc_unigram_probs(orders[-1])
    backoffs.append(defaultdict(int))
    self._interpolate(orders, backoffs)
    return orders
  
  def _calc_unigram_probs(self, unigrams):
    sum_vals = sum(v for v in unigrams.values())
    unigrams = {k: v/sum_vals for k, v in unigrams.items()}
    return unigrams
     
  def _calc_order_backoff_probs(self, order):
    prefix_sums = defaultdict(int)
    backoffs = defaultdict(int)
    for kgram in order.keys():
      prefix = kgram[:-1]
      count = order[kgram]
      prefix_sums[prefix] += count
      backoffs[prefix] += self.discount
    
    for kgram in order.keys():
      order[kgram] = max(order[kgram] - self.discount, 1e-8)
      
    # Convert counts to probabilities
    for kgram in order.keys():
      prefix = kgram[:-1]
      order[kgram] = order[kgram]/prefix_sums[prefix]
    
    for prefix in backoffs.keys():
      backoffs[prefix] = backoffs[prefix]/prefix_sums[prefix]
    
    return backoffs
  
  def _interpolate(self, orders_counts, backoffs):
    for prev_order, order, backoff in zip(
      reversed(orders_counts), reversed(orders_counts[:-1]), reversed(backoffs[:-1])):
      for kgram in order.keys():
        prefix, suffix = kgram[:-1], kgram[1:]
        
        prev_order_prob = prev_order.get(suffix, 1e-8)
        lambd = backoff.get(prefix, 1e-8)
        # [REFERENCE 11]
        order[kgram] = order[kgram] + lambd * prev_order_prob

  def generate(self, num_bars=1, min_length=4, max_length=4):
    melody = []

    # [REFERENCE 5]
    for b in range(num_bars):
      length = random.randint(min_length, max_length)
      bar = list(random.choice(self.starts))

      for _ in range(length - self.order):
        context = tuple(bar[-self.order:])
        bar.append(self._generate_next(context))

      melody.append(bar)
    return melody

  def _generate_next(self, context):
    tokens = list(self.vocab)
    weights = [self._prob(context, token) for token in tokens]
    return random.choices(tokens, weights=weights, k=1)[0]

  def _prob(self, context, token):
    for i, order in enumerate(self.probs):
      kgram = context[i:] + (token,)
      if kgram in order:
        return order[kgram]

    # fallback to unigrams
    return self.probs[-1].get((token,), 1e-8)

  # --- to_dict and from_dict generated by Claude Sonnet 4.6 ---
  def to_dict(self):
      return {
          "order": self.order,
          "discount": self.discount,
          "instrument_group": self.instrument_group,
          "starts": [list(s) for s in self.starts],
          "probs": [
            {str(k): v for k, v in order.items()}
            for order in self.probs
          ],
      }

  @classmethod
  def from_dict(cls, data):
      import ast

      model = cls(
        order=data["order"],
        discount=data["discount"],
        instrument_group=data["instrument_group"],
      )

      model.starts = [tuple(s) for s in data["starts"]]
      model.probs = [
        {ast.literal_eval(k): v for k, v in order.items()}
        for order in data["probs"]
      ]
      return model
  # ---

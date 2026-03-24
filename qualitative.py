import matplotlib.pyplot as plt

stacks = [1, 2, 3, 4, 5]
scores = [
  [3, 1, 2, 4, 4], # Lucy
  [5, 2, 4, 3, 5] # Heath
  ]

means = [sum(col) / len(col) for col in zip(*scores)]
global_mean = sum(sum(row) for row in scores) / sum(len(row) for row in scores)

bars = plt.bar(stacks, means, color="#149dff")
plt.bar_label(bars, fmt="%.2f")
plt.axhline(global_mean, color="grey", linestyle="--")
plt.text(1.75, global_mean + 0.1, f"Overall mean = {global_mean:.2f}", color="grey")
plt.xticks(stacks)
plt.yticks(range(0, 6))
plt.xlabel("Stack")
plt.ylabel("Mean score")
plt.title("Mean score per stack")
plt.tight_layout()
plt.show()

# Track Stack

Generate multi-track [Strudel](https://strudel.cc/) patterns from MIDI files using instrument-aware Markov models, with a Plotly Dash web interface.

## Run

Requires Python 3.12+ and an internet connection.

```bash
pip install -r requirements.txt
python src/main.py
```

1. Enter the path to a folder of MIDI files and click **Upload**.
2. Choose model settings and click **Train Model**.
3. Click **Generate Track**, then **play/update**.

<img width="2904" height="1468" alt="image" src="https://github.com/user-attachments/assets/e8eb9fd2-3dc3-40a3-9097-53763441273f" />

See the [project report](paper/report.pdf) for method and evaluation.

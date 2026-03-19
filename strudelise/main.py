import argparse
from pathlib import Path
from parse_midi import get_sequences
from markov_model import MarkovModel
from to_strudel import to_strudel
import random

import dash
from dash import dcc, html, Input, Output, State, ctx, clientside_callback, ClientsideFunction
import dash_bootstrap_components as dbc

# === Track settings checklist ===
# [x] Dataset path
# [x] Number of files used

# [x] Instrument class
# [x] Order

# [x] Number of bars
# [x] Bar length range
# [x] Maintain tempo
# [x] Overlay bars
# [x] BPM
# ===

app = dash.Dash(__name__, external_stylesheets=[dbc.themes.LUX])

app.layout = dbc.Container([
  # Loading spinner
  dcc.Loading(
    [html.Div(id="loading-output")],
    id="loading",
    type="default",
    fullscreen=True,
    color="rgb(45, 55, 105)",
    delay_show=500,
    # overlay_style={"visibility":"visible", "filter": "blur(2px)"},
    style={"background-color":"transparent", "transform":"scale(2)"}
  ),
  
  dbc.Row([
    dbc.Col([
      dbc.Row([
        html.Div([
          html.Span("Strudel Code", className="h4 text-light me-5 mb-0"),
          html.Span([
            html.Span("●", id="dataset-status", className="me-1 inactive-status"),
            html.Span("Dataset", className="roboto-font text-light me-4"),
          ]),
          html.Span([
            html.Span("●", id="model-status", className="me-1 inactive-status"),
            html.Span("Model", className="roboto-font text-light"),
          ]),
        ], className="d-flex align-items-center mb-2"),
        
        html.Div([
          dcc.Textarea(
            placeholder="Stack is empty.",
            readOnly=True,
            id="strudel-code",
            className="crt-text"
          ),
          html.Div([
            html.Button("play/update", id="play-btn", className="playback-button"),
            html.Button("stop", id="stop-btn", className="playback-button mx-4"),
            html.Button("clear", id="clear-btn", className="playback-button ms-auto"),
          ], className="d-flex mt-3 px-1")
        ], className="crt p-3")
      ], className="mb-3"),
      
      dbc.Row([
        html.Span("Logs", className="h4 text-light"),
        html.Div([
          dcc.Textarea(
            value="",
            readOnly=True,
            id="logs",
            className="mt-0 crt-text"
          )
        ], className="crt")
      ])
    ], width=6, className="my-5"),
    
    
    #=== MODEL CONFIG COLUMN ===
    dbc.Col([
      dbc.Card([
        dbc.Row([
          # Configs
          html.Span("Model Config", className="h4 text-light"),
          dbc.Accordion([
            dbc.AccordionItem([
              dbc.Label("Path", className="roboto-font text-light"),
              dcc.Input(
                id="dataset-path",
                type="text",
                placeholder="path/to/dataset",
                className="dropdown mb-3"
              ),
              
              dbc.Label("Number of files", className="roboto-font text-light"),
              dbc.Input(id="num-files", type="number",
                value=10,
                min=1, 
                className="dropdown mb-3"
              ),
              
              dbc.Button("Upload", id="upload-dataset-btn", className="dropdown-button"),
            ], title="Dataset")
          ], start_collapsed=False, className="mb-3"),
          
          dbc.Accordion([
            dbc.AccordionItem([
              dbc.Label("Instrument group", className="roboto-font text-light"),
              dbc.Select(
                id="instrument-class",
                options=[
                  {"label": "Piano", "value": "piano"},
                  {"label": "Bass", "value": "bass"},
                  {"label": "Drum", "value": "drum"},
                  {"label": "All", "value": "all"},
                ],
                value="piano",
                className="dropdown mb-3"
              ),
              
              dbc.Label("Order", className="roboto-font text-light"),
              dbc.Input(id="order", type="number",
                value=2,
                min=1, max=25,
                className="dropdown mb-3"
              ),
              
              dbc.Label("Smoothing", className="roboto-font text-light"),
              dbc.Input(id="smoothing", type="number",
                value=0,
                min=1, max=1000000,
                className="dropdown mb-3"
              ),
              
              dbc.Button("Train Model", id="train-btn", className="dropdown-button"),
            ], title="Model")
          ], start_collapsed=True, className="mb-3"),
        ], className="bg-black")
      ])
    ], width=2, className="mx-3 my-5"),
    
    # --- TRACK SETTINGS COL ---
    dbc.Col([
      dbc.Card([
        html.Span("Track Config", className="h4 text-light"),
        dbc.Row([
          dbc.Button("Generate Track", id="generate-btn", className="dropdown-button m-auto mb-3", style={"width": "95%"}),
          dbc.Accordion([
            dbc.AccordionItem([
              dbc.Label("BPM"),
              dbc.Input(id="bpm", type="number",
                value=120, 
                min=1, max=100000,
                className="dropdown mb-3"
              ),
              dbc.Label("Number of bars"),
              dbc.Input(id="num-bars", type="number",
                value=4, 
                min=1, max=200,
                className="dropdown mb-3"
              ),

              dbc.Label("Bar length"),
              dbc.Row([
                dbc.Input(id="min-length", type="number",
                  value=4,
                  min=1, max=500,
                  className="dropdown mb-3 third"
                ),
                html.Span("to", className="text-center justify-content-center align-", style={"width":"20%"}),
                dbc.Input(id="max-length", type="number",
                  value=4,
                  min=1, max=500,
                  className="dropdown mb-3 third"
                ),
              ], className="d-flex justify-content-center align-items-center"),

              dbc.Label("Delay"),
              dbc.Row([
                dbc.Input(id="min-delay", type="number",
                  value=0,
                  min=0, max=32, step=0.1,
                  className="dropdown mb-3 third"
                ),
                html.Span("to", className="text-center justify-content-center align-", style={"width":"20%"}),
                dbc.Input(id="max-delay", type="number",
                  value=1,
                  min=0, max=32, step=0.1,
                  className="dropdown mb-3 third"
                ),
              ], className="d-flex justify-content-center align-items-center"),
              
              dbc.Label("Speed"),
              dbc.Row([
                dbc.Input(id="min-speed", type="number",
                  value=1,
                  min=-1000, max=1000, step=0.1,
                  className="dropdown mb-3 third"
                ),
                html.Span("to", className="text-center justify-content-center align-", style={"width":"20%"}),
                dbc.Input(id="max-speed", type="number",
                  value=1,
                  min=-1000, max=1000, step=0.1,
                  className="dropdown mb-3 third"
                ),
              ], className="d-flex justify-content-center align-items-center"),
              
              dbc.Checklist(
                id="flags",
                options=[
                  {"label": " Maintain Tempo", "value": "maintain_tempo"},
                  {"label": " Overlay Bars", "value": "overlay_bars"},
                ],
                value=[],
                # switch=True,
                className="mb-3 flex"
              ),
            ], title="Track settings")
          ], start_collapsed=False, className="mb-3"),
        ])
      ], className="bg-black")
    ], width=3, className="bg-black my-5")
  ], className="flex-nowrap justify-content-center", style={"width": "100%"}),
  
  dcc.Store(id="stack-store", data=[]),
  dcc.Store(id="strudel-pattern-store", data=[]),
  dcc.Store(id="logs-store", data=[]),
  dcc.Store(id="midi-store", data=[]),
  dcc.Store(id="model-store", data=[])
  
], fluid=True)

def format_log(message, type="info"):
  if type == "info":
    return "[i] " + message
  if type == "error":
    return "[⚠] " + message

def append_log(logs, log):
  return logs + f"\n{log}"

@app.callback(
  Output("midi-store", "data"),
  Output("model-store", "data", allow_duplicate=True),
  Output("logs", "value", allow_duplicate=True),
  Output("loading-output", "children", allow_duplicate=True),
  Input("upload-dataset-btn", "n_clicks"),
  State("dataset-path", "value"),
  State("num-files", "value"),
  State("logs", "value"),
  prevent_initial_call=True,
)
def upload_midi_files(upload_clicks, path, num_files, logs):
  if not path:
    log = format_log("No dataset path provided", type="error")
    return [], None, append_log(logs, log), ""
  
  if not num_files:
    log = format_log("Number of files has to be greater than 0", type="error")
    return [], None, append_log(logs, log), ""
  
  path = Path(path)
  midi_files = []
  midi_files.extend(path.rglob("*.mid"))
  midi_files.extend(path.rglob("*.midi"))
  midi_files = midi_files[:num_files]
  
  if len(midi_files) == 0:
    log = format_log(f"No MIDI files found at {path}", type="error")
    return [], None, append_log(logs, log), ""
  else:
    log = format_log(f"Uploaded {len(midi_files)} MIDI files", type="info")

  return [str(f) for f in midi_files], None, append_log(logs, log), ""
  
@app.callback(
  Output("model-store", "data", allow_duplicate=True),
  Output("logs", "value", allow_duplicate=True),
  Output("loading-output", "children", allow_duplicate=True),
  Input("train-btn", "n_clicks"),
  State("instrument-class", "value"),
  State("order", "value"),
  State("smoothing", "value"),
  State("midi-store", "data"),
  State("logs", "value"),
  prevent_initial_call=True
)
def train_model(train_clicks, instrument_group, order, smoothing, midi_files, logs):
  if not midi_files:
    log = format_log(f"No MIDI files loaded", type="error")
    return None, append_log(logs, log), ""
  
  triggered = ctx.triggered_id
  
  if triggered == "train-btn":
    order = int(order)
    
    sequences, errors = get_sequences(midi_files, instrument_group)
    
    if not sequences:
      log = format_log(f"No sequences found for {instrument_group}", type="error")
      return None, append_log(logs, log), ""
    
    model = MarkovModel(order=int(order), smoothing=smoothing, instrument_group=instrument_group)
    model.train(sequences)

    log = format_log(f"Trained model with {len(sequences)} sequences", type="info")
  return model.to_dict(), append_log(logs, log), ""


@app.callback(
  Output("stack-store", "data"),
  Output("logs", "value", allow_duplicate=True),
  Output("loading-output", "children", allow_duplicate=True),
  Input("generate-btn", "n_clicks"),
  State("stack-store", "data"),
  State("model-store", "data"),
  State("bpm", "value"),
  State("num-bars", "value"),
  State("min-length", "value"),
  State("max-length", "value"),
  State("min-delay", "value"),
  State("max-delay", "value"),
  State("min-speed", "value"),
  State("max-speed", "value"),
  State("flags", "value"),
  State("logs", "value"),
  prevent_initial_call = True
)
def generate_track(generate_clicks, stack, model_data, bpm, num_bars, min_length, max_length, min_delay, max_delay, min_speed, max_speed, flags, logs):
    if not model_data:
      log = format_log(f"No model trained", type="error")
      return stack, append_log(logs, log), ""
    
    bpm = int(bpm)
    num_bars = int(num_bars)
    min_length = int(min_length)
    max_length = int(max_length)
    min_delay = float(min_delay)
    max_delay = float(max_delay)
    min_speed = float(min_speed)
    max_speed = float(max_speed)
    maintain_tempo = "maintain_tempo" in flags
    overlay_bars = "overlay_bars" in flags
    
    model = MarkovModel.from_dict(model_data)
    
    if min_length < model.order:
      log = format_log("Generation failed. Check order <= min_length", type="error")
      return stack, append_log(log, logs), ""
    
    bars = model.generate(
      num_bars = num_bars,
      min_length = min_length,
      max_length = max_length,
    )
    
    if bars is None:
      log = format_log("Generation failed", type="error")
      return stack, append_log(log, logs), ""
    
    strudel_sequence = to_strudel(bars, bpm, min_delay, max_delay, min_speed, max_speed, maintain_tempo, overlay_bars, model.instrument_group)
    log = format_log(f"Generated track", type="info")
    
    stack += [strudel_sequence]
    
    return stack, append_log(logs, log), ""
  
  
@app.callback(
  Output("strudel-code", "value", allow_duplicate=True),
  Output("strudel-pattern-store", "data", allow_duplicate=True),
  Output("logs", "value", allow_duplicate=True),
  Input("stack-store", "data"),
  State("logs", "value"),
  prevent_initial_call=True
)
def display_stack(stack, logs):
  if not stack:
    return "", "", logs
  
  strudel_pattern = f"stack(\n  {',\n  '.join(stack)}\n)"
  
  log = format_log("Updated stack", type="info")
  
  return strudel_pattern, strudel_pattern, append_log(logs, log)

@app.callback(
  Output("stack-store", "data", allow_duplicate=True),
  Output("logs", "value", allow_duplicate=True),
  Input("clear-btn", "n_clicks"),
  State("logs", "value"),
  prevent_initial_call=True
)
def clear_stack(clear_clicks, logs):
  log = format_log("Cleared stack", type="info")
  return [], append_log(logs, log)

@app.callback(
  Output("dataset-status", "className"),
  Input("midi-store", "data")
)
def update_dataset_status(midi_files):
  if midi_files:
    return "me-1 active-status"
  return "me-1 inactive-status"

@app.callback(
  Output("model-status", "className"),
  Input("model-store", "data")
)
def update_model_status(model_data):
  if model_data:
    return "me-1 active-status"
  return "me-1 inactive-status"


# --- Callbacks to JS Strudel interface ---
clientside_callback(
  ClientsideFunction(
    namespace="strudel",
    function_name="play"
  ),
  Input("play-btn", "n_clicks"),
  State("strudel-pattern-store", "data"),
  prevent_initial_call=True
)

clientside_callback(
  ClientsideFunction(
    namespace="strudel",
    function_name="stop"
  ),
  Input("stop-btn", "n_clicks"),
  prevent_initial_call=True
)
# ---

if __name__ == "__main__":
  app.run(debug=True)
  
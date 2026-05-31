from pathlib import Path
from uuid import uuid4
from parse_midi import get_sequences
from markov_model import MarkovModel
from to_strudel import to_strudel
import dash
from dash import dcc, html, Input, Output, State, ctx, clientside_callback, ClientsideFunction
from dash.exceptions import PreventUpdate
from dash.dependencies import ALL
import dash_bootstrap_components as dbc

# === Track settings checklist ===
# [x] Dataset path
# [x] Number of files used

# [x] Instrument class
# [x] Order

# [x] Number of bars
# [x] Bar length range
# [x] Overlay bars
# [x] cpm
# ===

# Include Bootstrap Icons so we can use bi-eye / bi-eye-slash
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.LUX, dbc.icons.BOOTSTRAP])
app.title = "Track Stack"

app.layout = dbc.Container([
  # Loading spinner
  dcc.Loading(
    [html.Div(id="loading-output")],
    id="loading",
    type="default",
    fullscreen=True,
    color="rgb(45, 55, 105)",
    delay_show=500,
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
            # placeholder="Stack is empty.",
            readOnly=False,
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
        html.Span("Tracks", className="h4 text-light"),
        html.Div(
          id="track-list",
          className="crt p-3",
          style={"maxHeight": "220px", "overflowY": "auto"},
        ),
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
      ]),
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
                value=100,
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
                min=1, max=50,
                className="dropdown mb-3"
              ),
              
              dbc.Label("Discount", className="roboto-font text-light"),
              dbc.Input(id="discount", type="number",
                value=0.75,
                min=0, max=1,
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
              dbc.Label("CPM"),
              dbc.Input(id="cpm", type="number",
                value=30, 
                min=0, max=500,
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
                  value=0,
                  min=0, max=32, step=0.1,
                  className="dropdown mb-3 third"
                ),
              ], className="d-flex justify-content-center align-items-center"),
              
              dbc.Label("Speed"),
              dbc.Row([
                dbc.Input(id="min-speed", type="number",
                  value=1,
                  min=-32, max=32, step=0.1,
                  className="dropdown mb-3 third"
                ),
                html.Span("to", className="text-center justify-content-center align-", style={"width":"20%"}),
                dbc.Input(id="max-speed", type="number",
                  value=1,
                  min=-32, max=32, step=0.1,
                  className="dropdown mb-3 third"
                ),
              ], className="d-flex justify-content-center align-items-center"),
              
              dbc.Checklist(
                id="flags",
                options=[
                  {"label": " Overlay Bars", "value": "overlay_bars"},
                ],
                value=[],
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


def normalize_stack(stack):
  """Ensure stack-store is a list of {id, code, visible} dicts.

  Back-compat: older runs may have stack as list[str].
  """
  if not stack:
    return []

  if isinstance(stack, list) and len(stack) > 0 and isinstance(stack[0], str):
    return [{"id": str(uuid4()), "code": s, "visible": True} for s in stack]

  normalized = []
  for item in stack:
    if not isinstance(item, dict) or "code" not in item:
      continue
    normalized.append({
      "id": item.get("id", str(uuid4())),
      "code": item["code"],
      "visible": item.get("visible", True),
    })
  return normalized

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
  State("discount", "value"),
  State("midi-store", "data"),
  State("logs", "value"),
  prevent_initial_call=True
)
def train_model(train_clicks, instrument_group, order, discount, midi_files, logs):
  order = int(order)
  discount = float(discount)
  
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
    
    model = MarkovModel(order=int(order), discount=discount, instrument_group=instrument_group)
    model.train(sequences)

    log = format_log(f"Trained model with {len(sequences)} sequences ({errors} errors)", type="info")
  return model.to_dict(), append_log(logs, log), ""


@app.callback(
  Output("stack-store", "data", allow_duplicate=True),
  Output("logs", "value", allow_duplicate=True),
  Output("loading-output", "children", allow_duplicate=True),
  Input("generate-btn", "n_clicks"),
  State("stack-store", "data"),
  State("model-store", "data"),
  State("cpm", "value"),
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
def generate_track(generate_clicks, stack, model_data, cpm, num_bars, min_length, max_length, min_delay, max_delay, min_speed, max_speed, flags, logs):
    if not model_data:
      log = format_log(f"No model trained", type="error")
      return stack, append_log(logs, log), ""
    
    # Bar generation parameters
    num_bars = int(num_bars)
    min_length = int(min_length)
    max_length = int(max_length)
    
    # Strudel pattern construction parameters
    cpm = float(cpm)
    min_delay = float(min_delay)
    max_delay = float(max_delay)
    min_speed = float(min_speed)
    max_speed = float(max_speed)
    overlay_bars = "overlay_bars" in flags
    
    model = MarkovModel.from_dict(model_data)
    
    if min_length < model.order:
      log = format_log("Generation failed. Check order <= min_length", type="error")
      return stack, append_log(logs, log), ""
    
    bars = model.generate(
      num_bars = num_bars,
      min_length = min_length,
      max_length = max_length,
    )
    
    if bars is None:
      log = format_log("Generation failed", type="error")
      return stack, append_log(logs, log), ""
    
    strudel_sequence = to_strudel(bars, cpm, min_delay, max_delay, min_speed, max_speed, overlay_bars, model.instrument_group)
    log = format_log(f"Generated track", type="info")

    stack = normalize_stack(stack)
    stack.append({"id": str(uuid4()), "code": strudel_sequence, "visible": True})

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
  stack = normalize_stack(stack)
  visible_codes = [t["code"] for t in stack if t.get("visible", True)]

  if not visible_codes:
    return "", "", logs

  strudel_pattern = f"stack(\n  {',\n  '.join(visible_codes)}\n)"
  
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
  Output("stack-store", "data", allow_duplicate=True),
  Input("stack-store", "data"),
  prevent_initial_call=True,
)
def ensure_stack_normalized(stack):
  # Only rewrite when we detect the legacy list[str] shape.
  if not stack:
    raise PreventUpdate
  if isinstance(stack, list) and len(stack) > 0 and isinstance(stack[0], str):
    return normalize_stack(stack)
  raise PreventUpdate


@app.callback(
  Output("track-list", "children"),
  Input("stack-store", "data"),
)
def render_track_list(stack):
  print(stack, "here")
  stack = normalize_stack(stack)
  print(stack, "here2")
  
  if not stack:
    return html.Div(
      [
        html.Span("Stack is empty", className="crt-text"),
      ],
      className="crt-text"
    )
  rows = []
  for i, track in enumerate(stack):
    visible = track.get("visible", True)
    status_class = "active-status" if visible else "inactive-status"
    eye_icon = "bi bi-eye" if visible else "bi bi-eye-slash"
    eye_title = "Hide track" if visible else "Show track"

    rows.append(
      html.Div(
        [
          html.Span("●", className=f"me-2 {status_class}"),
          html.Span(f"Track {i + 1}", className="roboto-font text-light me-3"),
          html.Span(
            className="me-auto",
          ),
          html.Button(
            html.I(className=eye_icon),
            id={"type": "track-action", "action": "toggle", "id": track["id"]},
            n_clicks=0,
            className="playback-button me-3",
            title=eye_title,
            **{"aria-label": eye_title},
          ),
          html.Button(
            html.I(className="bi bi-trash"),
            id={"type": "track-action", "action": "remove", "id": track["id"]},
            n_clicks=0,
            className="playback-button",
            title="Remove track",
            **{"aria-label": "Remove track"},
          ),
        ],
        className="d-flex align-items-center",
        style={"gap": "0.5rem", "padding": "0.25rem 0"},
      )
    )

  return rows


@app.callback(
  Output("stack-store", "data", allow_duplicate=True),
  Output("logs", "value", allow_duplicate=True),
  Input({"type": "track-action", "action": ALL, "id": ALL}, "n_clicks"),
  State("stack-store", "data"),
  State("logs", "value"),
  prevent_initial_call=True,
)
def handle_track_actions(_clicks, stack, logs):
  triggered = ctx.triggered_id
  if not triggered:
    raise PreventUpdate

  stack = normalize_stack(stack)
  track_id = triggered.get("id")
  action = triggered.get("action")

  track_index = None
  for i, track in enumerate(stack):
    if track_id == track.get("id"):
      track_index = i
      break

  if action == "toggle":
    for track in stack:
      if track["id"] == track_id:
        track["visible"] = not track.get("visible", True)
        state = "shown" if track["visible"] else "hidden"
        prefix = f"Track {track_index + 1} " if track_index is not None else "Track "
        log = format_log(f"{prefix}{state}", type="info")
        return stack, append_log(logs, log)

  if action == "remove":
    new_stack = [t for t in stack if t["id"] != track_id]
    suffix = f" {track_index + 1}" if track_index is not None else ""
    log = format_log(f"Removed track{suffix}", type="info")
    return new_stack, append_log(logs, log)

  raise PreventUpdate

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
  
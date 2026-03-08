import argparse
from pathlib import Path
from parse_midi import parse_midi
from markov_model import MarkovModel

import dash
from dash import dcc, html, Input, Output, State, ctx
import dash_bootstrap_components as dbc

# --- Argument parsing (same as main2.py) ---
p = argparse.ArgumentParser()
p.add_argument("--path", required=True)
p.add_argument("--num_files", type=int, default=200)
args = p.parse_args()

path = Path(args.path)
midi_files = []
if path.is_dir():
    midi_files.extend(path.rglob("*.mid"))
    midi_files.extend(path.rglob("*.midi"))
    midi_files = midi_files[:args.num_files]
else:
    midi_files.append(path)

# --- Dash App ---
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.DARKLY])

app.layout = dbc.Container([
    html.H2("Strudelise", className="my-4 text-center"),

    dbc.Row([
        # --- Controls ---
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("Track Settings", className="card-title mb-3"),

                    dbc.Label("Part"),
                    dbc.Select(
                        id="part",
                        options=[
                            {"label": "Piano", "value": "piano"},
                            {"label": "Bass", "value": "bass"},
                            {"label": "Drum", "value": "drum"},
                            {"label": "All", "value": "all"},
                        ],
                        value="piano",
                        className="mb-3",
                    ),

                    dbc.Label("Markov Order"),
                    dbc.Input(id="order", type="number", value=2, min=1, max=10, step=1, className="mb-3"),

                    dbc.Label("Number of Bars"),
                    dbc.Input(id="num_bars", type="number", value=4, min=1, max=32, step=1, className="mb-3"),

                    dbc.Label("Min Bar Length"),
                    dbc.Input(id="min_length", type="number", value=4, min=1, max=32, step=1, className="mb-3"),

                    dbc.Label("Max Bar Length"),
                    dbc.Input(id="max_length", type="number", value=8, min=1, max=32, step=1, className="mb-3"),

                    dbc.Checklist(
                        id="flags",
                        options=[
                            {"label": " Maintain Tempo", "value": "maintain_tempo"},
                            {"label": " Overlay Bars", "value": "overlay_bars"},
                        ],
                        value=[],
                        switch=True,
                        className="mb-3",
                    ),

                    dbc.Button("Add Track to Stack", id="add-btn", color="primary", className="w-100 mb-2"),
                    dbc.Button("Clear Stack", id="clear-btn", color="danger", outline=True, className="w-100"),
                ])
            ])
        ], width=4),

        # --- Output ---
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("Status", className="card-title"),
                    html.Div(id="status-message", className="text-muted mb-3 small"),

                    html.H5("Stack"),
                    html.Div(
                        id="stack-display",
                        className="mb-3 small",
                        style={"minHeight": "80px"}
                    ),

                    html.H5("Strudel Code"),
                    dcc.Textarea(
                        id="strudel-output",
                        readOnly=True,
                        style={
                            "width": "100%",
                            "height": "300px",
                            "fontFamily": "monospace",
                            "fontSize": "13px",
                            "backgroundColor": "#1e1e1e",
                            "color": "#d4d4d4",
                            "border": "1px solid #444",
                            "borderRadius": "4px",
                            "padding": "10px",
                        }
                    ),
                ])
            ])
        ], width=8),
    ]),

    # Hidden store for the stack list
    dcc.Store(id="stack-store", data=[]),

], fluid=True)


@app.callback(
    Output("stack-store", "data"),
    Output("status-message", "children"),
    Input("add-btn", "n_clicks"),
    Input("clear-btn", "n_clicks"),
    State("stack-store", "data"),
    State("part", "value"),
    State("order", "value"),
    State("num_bars", "value"),
    State("min_length", "value"),
    State("max_length", "value"),
    State("flags", "value"),
    prevent_initial_call=True,
)
def update_stack(add_clicks, clear_clicks, stack, part, order, num_bars, min_length, max_length, flags):
    triggered = ctx.triggered_id

    if triggered == "clear-btn":
        return [], "Stack cleared."

    if triggered == "add-btn":
        maintain_tempo = "maintain_tempo" in flags
        overlay_bars = "overlay_bars" in flags
        order = int(order)
        num_bars = int(num_bars)
        min_length = int(min_length)
        max_length = int(max_length)

        if min_length > max_length:
            return stack, "⚠️ Min length must be ≤ max length."
        if order > min_length:
            return stack, f"⚠️ Markov order ({order}) must be ≤ min length ({min_length})."

        sequences = []
        errors = 0
        for file in midi_files:
            try:
                tracks = parse_midi(file, part=part)
                flattened = [note for track in tracks for note in track]
                if flattened:
                    sequences.append(flattened)
            except Exception:
                errors += 1

        if not sequences:
            return stack, "⚠️ No sequences found for this part in the loaded files."

        model = MarkovModel(order=order)
        model.train(sequences)
        bars = model.generate(num_bars=num_bars, min_length=min_length, max_length=max_length)

        if bars is None:
            return stack, "⚠️ Generation failed. Check order vs min_length."

        formatted_bars = [
            f"[{' '.join(bar)}]{'@' + str(len(bar)) if maintain_tempo else ''}"
            for bar in bars
        ]

        if overlay_bars:
            strudel_sequence = ", ".join(formatted_bars)
        else:
            strudel_sequence = f"<{' '.join(formatted_bars)}>"

        if part == "piano":
            strudel_sequence = f'note("{strudel_sequence}").sound("piano")'
        elif part == "bass":
            strudel_sequence = f'note("{strudel_sequence}").sound("sine")'
        elif part == "drum":
            strudel_sequence = f'sound("{strudel_sequence}")'

        new_stack = stack + [strudel_sequence]
        msg = f"✅ Added {part} track ({errors} file errors ignored). Stack now has {len(new_stack)} track(s)."
        return new_stack, msg

    return stack, ""


@app.callback(
    Output("stack-display", "children"),
    Output("strudel-output", "value"),
    Input("stack-store", "data"),
)
def render_output(stack):
    if not stack:
        return html.Span("Stack is empty.", className="text-muted"), ""

    items = [
        dbc.Badge(f"Track {i+1}", color="secondary", className="me-2") for i in range(len(stack))
    ]

    strudel_code = f"stack(\n  {',\n  '.join(stack)}\n)"
    return html.Div(items), strudel_code


if __name__ == "__main__":
    app.run(debug=True)
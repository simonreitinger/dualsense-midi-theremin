# dualsense-midi-theremin

Use your PS5 Controller as MIDI Input (Theremin)

## How to run

### Prerequisites

- Python 3.12
- uv package manager (https://docs.astral.sh/uv/)
- hidapi (mac OS dylib included in repository, for linux and windows instructions see https://github.com/libusb/hidapi)
- Dualsense PS5 Controller connected via USB
- Virtual MIDI Bus (e.g. IAC Driver for mac OS)

### Installation

```shell
git clone https://github.com/simonreitinger/dualsense-midi-theremin.git
cd dualsense-midi-theremin
uv sync
```

If your virtual MIDI bus is different from "IAC Driver Bus 1", create a file called "midibus.txt" and paste the name inside.

### Run
```shell
uv run theremin.py
```

## Controls

- MIDI Range is limited from 48 to 84 (C3 to C6) to have enough room for each note
- Tilt gyroscope from left to right to select a note (logged in terminal)
- Press X to trigger a note
- Release X to stop notes
- Holding triangle activates legato mode (make sure to set mono voicing in your synth)
- Press Square to stop all notes
- Hold D-Pad down to activate pitch bend (tilt forward and backward)
- Press L1 to close the program

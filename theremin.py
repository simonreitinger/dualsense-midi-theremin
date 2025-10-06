from math import floor
from pydualsense import pydualsense
import mido
from mido import Message
import os


class Theremin:
    def __init__(self, name: str):
        self.outport = mido.open_output(name)
        self.note: int = 64  # default note
        self.pitchbend_active: bool = False

        self.ds = pydualsense()
        self.ds.init()

        self.init_callbacks()

    def kill_all_notes(self, key_pressed: bool = True):
        """
        Send note off message for all keys
        """
        if key_pressed:
            return

        for i in range(0, 128):
            self.outport.send(Message("note_off", note=i))

    def select_note(self, x, y, z):
        # value is negated so we have low notes left and high notes right
        value = -x

        if abs(value) < 100:
            return

        # this is an assumption for the gyroscope value range
        value = floor(max(-8192, min(8191, value)) / 2)

        # MIDI note range
        min_out = 48
        max_out = 84

        # gyroscope range
        min_in = -4096
        max_in = 4095
        self.note = floor(
            min_out + ((value - min_in) / (max_in - min_in)) * (max_out - min_out)
        )

        print(self.midi_to_note(self.note))

        # legato mode
        # be sure to activate mono voicing in your synth
        # to avoid all notes playing at the same time
        if self.ds.state.triangle:
            msg = Message("note_on", note=self.note, velocity=64)
            self.outport.send(msg)

    def pitchbend(self, x, y, z):
        if not self.pitchbend_active:
            return

        value = z

        pitch = max(-8192, min(8191, value))
        pitchbend = Message("pitchwheel", pitch=pitch)
        self.outport.send(pitchbend)

    def activate_pitchbend(self, key_pressed: bool):
        self.pitchbend_active = key_pressed
        if not key_pressed:
            reset_pitchbend = Message("pitchwheel", pitch=0)
            self.outport.send(reset_pitchbend)

    def play_note(self, key_pressed: bool):
        if key_pressed:
            print(f"PRESS NOTE {self.midi_to_note(self.note)}")
            msg = Message("note_on", note=self.note, velocity=64)
            self.outport.send(msg)
        else:
            if not self.ds.state.R1:
                self.kill_all_notes()

    def reset_range(self, key_pressed: bool):
        if not key_pressed:
            return

        self.note = 64

    def midi_to_note(self, midi_note: int):
        """
        Convert midi integers to human readable notes, e.g. 52 -> E3
        """
        notes = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "B♭", "B"]

        octave = (midi_note // 12) - 1
        note = notes[midi_note % 12]

        return f"{note}{octave}"

    def init_callbacks(self):
        """
        Set actions for gyroscope / keys.
        """
        self.ds.gyro_changed += self.select_note
        self.ds.gyro_changed += self.pitchbend

        self.ds.cross_pressed += self.play_note
        self.ds.square_pressed += self.kill_all_notes
        self.ds.square_pressed += self.reset_range
        self.ds.triangle_pressed += self.kill_all_notes
        self.ds.dpad_down += self.activate_pitchbend

    def run_loop(self):
        while not self.ds.state.L1:
            pass

        # "exit key" pressed
        self.ds.close()
        self.kill_all_notes()


if __name__ == "__main__":
    # check for different bus names
    if os.path.isfile("midibus.txt"):
        with open("midibus.txt") as f:
            midi_bus_name = f.readline().strip("\n")
            print(f"Using MIDI Bus '{midi_bus_name}'")
    else:
        # mac os default
        midi_bus_name = "IAC Driver Bus 1"

    t = Theremin(midi_bus_name)
    t.run_loop()

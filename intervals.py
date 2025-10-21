

import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
import scipy.io as sio
import argparse
import os

# Here we generate a list of overtones for a given fundamental frequency and inharmonicity coefficient
def generate_overtones(frequency, inharmonicity, num_overtones=10):
    overtones = []
    for n in range(1, num_overtones + 1):
        overtone_freq = frequency * n * (inharmonicity ** (n - 1))
        overtones.append(overtone_freq)
    return overtones

# Here we generate a note with overtones, given a fundamental frequency, inharmonicity coefficient (logarithmic, 1 is no inharmonicity) and duration
def generate_note_with_overtones(frequency, inharmonicity, attenuation, duration, sample_rate=44100):
    # Signal is exponentially attenuated over time
    t = np.linspace(0, duration, int(sample_rate * duration), endpoint=False)
    overtones = generate_overtones(frequency, inharmonicity)
    note = np.zeros_like(t)

    # Overtones have lower amplitude
    for i, overtone_freq in enumerate(overtones):
        note += (1 / (i + 1)) * np.sin(2 * np.pi * overtone_freq * t)

    # Normalize the note to prevent clipping
    note /= np.max(np.abs(note))

    # Apply exponential decay (simulate release phase)
    note *= np.exp(-t / attenuation)

    return note

base_octave_frequencies = {
    "C": 261.63,
    "C#": 277.18,
    "D": 293.66,
    "D#": 311.13,
    "E": 329.63,
    "F": 349.23,
    "F#": 369.99,
    "G": 392.00,
    "G#": 415.30,
    "A": 440.00,
    "A#": 466.16,
    "B": 493.88,
}

def get_note_frequency(note_name):
    # Placeholder function to convert note names to frequencies
    # In a real implementation, this would map note names (e.g., "A4") to their corresponding frequencies
    # Note name parsing (e.g., "A4" -> "A", 4)
    note = note_name[:-1]
    # Make sure it has only letter (A..G) and optional sharp (#)
    if note not in base_octave_frequencies:
        return None

    octave = int(note_name[-1])
    frequency = base_octave_frequencies[note] * (2 ** (octave - 4))  # A4 is the reference octave
    # Make sure the frequency is valid
    if frequency <= 0:
        return None
    return frequency


def get_note_name(frequency):
    # Reverse lookup for note names based on frequency
    distance_from_base_octave = 12 * np.log2(frequency / 440.0)
    semitone_index = int(round(distance_from_base_octave)) % 12
    octave = 4 + (int(round(distance_from_base_octave)) // 12)
    note_names = list(base_octave_frequencies.keys())
    note_name = note_names[semitone_index]
    return f"{note_name}{octave}"



def main():

    # Parameters
    parser = argparse.ArgumentParser(description="Generate a note with overtones.")
    # Multiple frequencies or notes can be specified
    parser.add_argument("-f", "--frequency", type=str, nargs='*', default=[], help="Fundamental frequency/frequencies (Hz)")
    parser.add_argument("-n", "--note", type=str, nargs='*', default=[], help="Note name(s) (e.g., A4, C#5)")
    parser.add_argument("-i", "--inharmonicity", type=float, default=1.001, help="Inharmonicity coefficient")
    parser.add_argument("-d", "--duration", type=float, default=10.0, help="Duration (seconds)")
    parser.add_argument("-o", "--output", type=str, default=None, help="Output WAV file name")
    parser.add_argument("-p", "--plot", type=str, default=None, help="Output plot file name")
    parser.add_argument("-a", "--attenuation", type=float, default=2.0, help="Attenuation time constant (seconds)")
    # sample rate
    parser.add_argument("-s", "--samplerate", type=int, default=44100, help="Sample rate (Hz)")

    args = parser.parse_args()


    # Merge notes and frequencies
    frequencies = []
    frequencies.extend(args.frequency)
    print(args.frequency)
    print(args.note)
    print(args)
    for note_name in args.note:
        freq = get_note_frequency(note_name)
        if freq is not None:
            frequencies.append(freq)
        else:
            print(f"Warning: Could not find frequency for note '{note_name}'")

    generated_notes = []
    for f in frequencies:
        note = generate_note_with_overtones(f, args.inharmonicity, args.attenuation, args.duration)
        generated_notes.append(note)

    # Combine all generated notes
    combined_samples = np.zeros(int(args.duration * args.samplerate))
    for note in generated_notes:
        combined_samples[:len(note)] += note
    # Normalize combined samples
    combined_samples /= np.max(np.abs(combined_samples))

    note_names = args.note
    for f in args.frequency:
        note_name = get_note_name(f)
        note_names.append(note_name)
    # Replace # with 's' for sharp
    note_names = [n.replace('#', 's') for n in note_names]
    # Save to a WAV file
    if not args.output:
        os.makedirs("out", exist_ok=True)
        args.output = "out/note_" + "_".join(note_names) + ".wav"
    sio.wavfile.write(args.output, args.samplerate, (combined_samples * 32767).astype(np.int16))
    print(f"Saved generated note to {args.output}")

    # Plot the waveform
    if not args.plot:
        os.makedirs("out", exist_ok=True)
        args.plot = "out/note_" + "_".join(note_names) + ".png"
    # We gonna plot a picture which shows first 1 second
    # We want to display not the waveform, but its amplitude envelope
    t = np.linspace(0, args.duration, int(args.samplerate * args.duration), endpoint=False)
    plt.figure(figsize=(10, 4))
    plt.plot(t, combined_samples)
    plt.title("Waveform of Generated Note")
    plt.xlabel("Time (s)")
    plt.ylabel("Amplitude")
    # plt.xlim(0, 1)
    plt.grid()
    plt.tight_layout()
    plt.savefig(args.plot)
    print(f"Saved plot to {args.plot}")


    return 0


# example usage with plotting and listening
if __name__ == "__main__":
    res = main()
    exit(res if res is not None else 0)

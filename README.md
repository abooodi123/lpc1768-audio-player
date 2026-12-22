# LPC1768 Audio Player

Plays 44.1 kHz audio from the flash of an NXP LPC1768 microcontroller (Arm Cortex-M3), with no audio chip and no SD card. The same clip can also be streamed to a PC in real time.

**Built with:** C, C++, Mbed OS, Python, GNU Arm toolchain, mbed LPC1768 board

![The clip is stored in flash and leaves through the DAC or over USB serial](docs/overview.svg)

- **[`dac-player`](dac-player)** plays the clip through the on-chip DAC. It is bare-metal C that sets up the timer and DAC through their registers.
- **[`uart-streamer`](uart-streamer)** sends the clip to a PC over USB serial. It uses Mbed OS.

## How it works

### Storage

Three seconds of 16-bit, 44.1 kHz mono audio is about 260 KB, far more than the chip's 32 KB of main RAM. `pcm_to_header.py` turns the raw audio into a `const` C array, which the linker places in the 512 KB flash.

### Playback

Timer2 interrupts once per sample. The handler converts the signed 16-bit sample to the DAC's unsigned 10-bit range and writes it to the DAC register. The CPU runs at its 4 MHz reset clock, and a 91-cycle timer period gives 43.96 kHz, 0.3% below the target rate.

### Streaming

Real-time audio needs 88,200 bytes per second, and a serial link spends 10 bits on every byte:

| Baud rate | Bytes per second | Fast enough? |
|---:|---:|---|
| 115,200 | 11,520 | No, about 8 times too slow |
| 921,600 | 92,160 | Yes, with 4% to spare |

Each pass starts with a `START` marker so the receiver knows where the audio begins.

## Build and run

### DAC player

Requires `arm-none-eabi-gcc`, GNU Make and Python 3, from a Unix-like shell such as Git Bash or MSYS2 on Windows.

```sh
cd dac-player
make                          # uses a short generated test melody
make clean
make CLIP=path/to/clip.pcm    # uses your own clip
```

Copy `dac-player.bin` to the board's USB drive and press reset. The output is on **p18** (P0.26); connect it to an amplified speaker.

Clips must be raw 16-bit little-endian mono PCM at 44.1 kHz, up to about 5.7 seconds. To convert a file with ffmpeg:

```sh
ffmpeg -i input.wav -f s16le -ac 1 -ar 44100 clip.pcm
```

### UART streamer

1. Generate the header: `python tools/pcm_to_header.py clip.pcm uart-streamer/audio_data.h`
2. Build `uart-streamer/` as an Mbed OS 6 project for the LPC1768 and flash it.
3. On the PC, capture the audio, check it against the original and play it:

```sh
pip install -r requirements.txt
python tools/receive.py COM14 clip.pcm received.pcm
python tools/play.py received.pcm
```

## Repository layout

```
dac-player/      Bare-metal firmware: main.c, startup code, linker script, Makefile
uart-streamer/   Mbed OS firmware
tools/           Python scripts to prepare, receive and play clips
```

## Related

[lpc1768-sine-synthesizer](https://github.com/abooodi123/lpc1768-sine-synthesizer) uses the same timer and DAC technique to generate a tunable sine wave.

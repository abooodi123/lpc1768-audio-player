# Usage: make                      builds with a generated test melody
#        make CLIP=path/to/clip.pcm  builds with your own clip

TARGET   = dac-player
CLIP    ?= test_clip.pcm
PYTHON  ?= python3

CC       = arm-none-eabi-gcc
OBJCOPY  = arm-none-eabi-objcopy
SIZE     = arm-none-eabi-size

CPUFLAGS = -mcpu=cortex-m3 -mthumb
CFLAGS   = $(CPUFLAGS) -std=gnu11 -O0 -g -ffreestanding -Wall -Wextra
LDFLAGS  = $(CPUFLAGS) -nostdlib -T lpc1768.ld -Wl,-Map=$(TARGET).map
OBJS     = main.o startup_lpc1768.o

all: $(TARGET).bin

test_clip.pcm: ../tools/make_test_clip.py
	$(PYTHON) $< $@

audio_data.h: $(CLIP) ../tools/pcm_to_header.py
	$(PYTHON) ../tools/pcm_to_header.py $(CLIP) $@

main.o: audio_data.h

%.o: %.c
	$(CC) -c $(CFLAGS) $< -o $@

$(TARGET).elf: $(OBJS) lpc1768.ld
	$(CC) $(LDFLAGS) $(OBJS) -o $@
	$(SIZE) $@

$(TARGET).bin: $(TARGET).elf
	$(OBJCOPY) -O binary $< $@

clean:
	$(RM) *.o *.elf *.map *.bin audio_data.h test_clip.pcm

.PHONY: all clean

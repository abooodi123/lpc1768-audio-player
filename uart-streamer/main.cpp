/* Streams the clip to a PC over the mbed board's USB serial port.
 *
 * Each pass sends the marker "START", then every sample as two little-endian
 * bytes, then waits 5 seconds. At 921600 baud (8-N-1) the link carries 92160
 * bytes/s, just above the 88200 bytes/s that 16-bit 44.1 kHz audio needs. */

#include "mbed.h"
#include "audio_data.h"

UnbufferedSerial pc(USBTX, USBRX, 921600);

int main() {
    const char start_marker[5] = {'S','T','A','R','T'};

    while (true) {
        pc.write(start_marker, 5);

        for (unsigned int i = 0; i < audio_data_length; i++) {
            int16_t sample = audio_data[i];
            uint8_t low  = sample & 0xFF;
            uint8_t high = (sample >> 8) & 0xFF;

            pc.write(&low, 1);
            pc.write(&high, 1);
        }

        thread_sleep_for(5000);
    }
}

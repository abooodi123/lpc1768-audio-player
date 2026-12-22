/* Plays a 16-bit, 44.1 kHz mono clip from flash through the LPC1768 DAC.
 *
 * Timer2 interrupts once per sample. The handler converts the sample to the
 * DAC's 10-bit unsigned range and writes it, so playback needs no CPU time
 * outside the interrupt. The clip loops forever. */

#include <stdint.h>
#include "audio_data.h"

/* Timer2 registers */
#define PCONP        (*(volatile uint32_t*)0x400FC0C4)
#define PCTIM2       (1U << 22)
#define PCLKSEL1     (*(volatile uint32_t*)0x400FC1AC)
#define T2IR         (*(volatile uint32_t*)0x40090000)
#define T2TCR        (*(volatile uint32_t*)0x40090004)
#define T2PR         (*(volatile uint32_t*)0x4009000C)
#define T2MCR        (*(volatile uint32_t*)0x40090014)
#define T2MR0        (*(volatile uint32_t*)0x40090018)
#define T2CTCR       (*(volatile uint32_t*)0x40090070)

/* NVIC */
#define ISER0        (*(volatile uint32_t*)0xE000E100)

/* DAC */
#define PINSEL1      (*(volatile uint32_t*)0x4002C004)
#define DACR         (*(volatile uint32_t*)0x4008C000)
#define DAC_FUNC     (2U << 20)   // P0.26 as AOUT (mbed pin p18)

/* The CPU stays on the 4 MHz internal oscillator it starts from after reset.
 * The timer period is MR0 + 1 = 91 cycles: 4 MHz / 91 = 43.96 kHz, which is
 * the closest whole-cycle match to 44.1 kHz (-0.3 %). */
#define SAMPLE_MATCH 90

volatile uint32_t sample_index = 0;

void TIMER2_IRQHandler(void)
{
    T2IR = 1;  // Clear interrupt flag

    // Signed 16-bit -> unsigned 16-bit -> top 10 bits
    uint16_t s = (uint16_t)(audio_data[sample_index] + 32768);
    uint16_t dac10 = s >> 6;

    DACR = (dac10 << 6);       // VALUE field is bits 15:6

    sample_index++;
    if(sample_index >= audio_data_length) sample_index = 0;
}

void setup_DAC(void)
{
    PINSEL1 &= ~(3U << 20);
    PINSEL1 |=  DAC_FUNC;
}

void setup_timer2(void)
{
    PCONP |= PCTIM2;            // Enable Timer2 power/clock

    PCLKSEL1 &= ~(3U << 12);    // PCLK_TIMER2 = CCLK / 1
    PCLKSEL1 |=  (1U << 12);

    T2CTCR = 0;                 // Timer mode
    T2PR   = 0;                 // No prescaling
    T2MCR  = (1U << 0) | (1U << 1);   // Interrupt + reset on MR0
    T2MR0  = SAMPLE_MATCH;

    ISER0 = (1U << 3);          // TIMER2 is IRQ 3
}

int main(void)
{
    setup_DAC();
    setup_timer2();

    T2TCR = 1;                  // Start Timer2

    while (1) {
        // Playback runs entirely in the interrupt handler
    }
}

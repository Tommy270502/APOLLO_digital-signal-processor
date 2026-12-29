/* APOLLO pedal effects. Portable C11: no HAL, no heap, no globals.
 * One mono block in, one mono block out. Samples are float, full scale is +-1.0. */
#ifndef PEDAL_FX_H
#define PEDAL_FX_H
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#define FX_RATE          48000.0f
#define FX_BLOCK         48U      /* 1 ms */
#define FX_DELAY_MAX     96000U   /* 2 s; 375 KiB, fits the 512 KiB AXI SRAM of the STM32H743 */
#define FX_CHORUS_MAX    2048U
#define FX_REVERB_LEN    13701U   /* sum of the delay lines in pedal_fx.c, checked there */
#define FX_KNOBS         4U

typedef enum { FX_CLEAN = 0, FX_DRIVE, FX_TREMOLO, FX_CHORUS, FX_DELAY, FX_REVERB, FX_COUNT } fx_id_t;

typedef struct { float *buf; uint32_t size, pos; float store; } fx_comb_t;

typedef struct {
    fx_id_t effect;
    bool    active;                 /* false: input passes unchanged */
    float   knob[FX_KNOBS];         /* targets, 0..1; knob 3 is always the mix */
    float   smooth[FX_KNOBS];       /* what the audio code uses */
    float   fade;                   /* 0 = dry, 1 = effect; moves in 10 ms, so switching does not click */
    fx_id_t pending;                /* effect to change to once the fade reaches 0 */
    float   tap_samples;            /* 0 = the knob sets the delay time */
    float   delay_now;              /* smoothed delay time in samples */
    float   hp_x, hp_y, tone, damp; /* filter states */
    float   phase;                  /* LFO, 0..1 */
    uint32_t dpos, cpos;
    fx_comb_t comb[8], allpass[4];
    float   delay_buf[FX_DELAY_MAX];
    float   chorus_buf[FX_CHORUS_MAX];
    float   reverb_buf[FX_REVERB_LEN];
} pedal_fx_t;

void        fx_init(pedal_fx_t *fx);
void        fx_select(pedal_fx_t *fx, fx_id_t effect);
void        fx_set_active(pedal_fx_t *fx, bool active);
void        fx_set_knob(pedal_fx_t *fx, unsigned knob, float value);   /* clamped; NaN is ignored */
void        fx_set_tap(pedal_fx_t *fx, float seconds);                 /* 0 returns to the knob */
void        fx_process(pedal_fx_t *fx, const float *in, float *out, size_t n);
const char *fx_name(fx_id_t effect);
const char *fx_knob_name(fx_id_t effect, unsigned knob);
#endif

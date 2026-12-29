#include "pedal_app.h"
#include <math.h>
#include <string.h>

#define DEBOUNCE_MS 10U

/* true once per press */
static bool pressed(button_t *b, bool raw)
{
    if (raw != b->raw) { b->raw = raw; b->count = 0; return false; }
    if (b->count < DEBOUNCE_MS) { b->count++; return false; }
    if (b->stable == raw) return false;
    b->stable = raw;
    return raw;
}

static void set_effect(pedal_app_t *a, int e)
{
    const int n = FX_COUNT - 1;                              /* CLEAN is what bypass is for */
    a->effect = (fx_id_t)(((e - 1) % n + n) % n + 1);
    fx_select(a->fx, a->effect);
}

static void set_tempo(pedal_app_t *a, uint32_t ms)
{
    a->tap_ms = ms;
    fx_set_tap(a->fx, (float)ms * 0.001f);
}

static void tap(pedal_app_t *a)
{
    uint32_t d = a->ms - a->last_tap;
    if (a->last_tap != 0U && d >= 60U && d <= PEDAL_TAP_MAX_MS) set_tempo(a, d);
    a->last_tap = a->ms;
}

void pedal_init(pedal_app_t *a, pedal_fx_t *fx)
{
    memset(a, 0, sizeof *a);
    a->fx = fx;
    fx_init(fx);
    set_effect(a, FX_DRIVE);
    for (unsigned k = 0; k < FX_KNOBS; k++) a->pot_used[k] = -1.0f;
}

void pedal_midi_byte(pedal_app_t *a, uint8_t byte)
{
    midi_msg_t m;
    if (!midi_feed(&a->midi, byte, &m)) return;
    if (m.status == 0xF8U) {                                 /* 24 clocks are one quarter note */
        if (a->clock_count == 0U) a->clock_first = a->ms;
        if (++a->clock_count == 25U) {
            uint32_t d = a->ms - a->clock_first;
            if (d >= 60U && d <= PEDAL_TAP_MAX_MS) set_tempo(a, d);
            a->clock_first = a->ms; a->clock_count = 1;
        }
        return;
    }
    if (m.status == 0xFAU || m.status == 0xFCU) { a->clock_count = 0; return; }
    if (m.status >= 0xF0U || (m.status & 0x0FU) != a->midi_channel) return;
    if ((m.status & 0xF0U) == 0xC0U) set_effect(a, m.d1 + 1);
    if ((m.status & 0xF0U) == 0xB0U) {
        if (m.d1 >= 20U && m.d1 < 20U + FX_KNOBS) fx_set_knob(a->fx, m.d1 - 20U, (float)m.d2 / 127.0f);
        if (m.d1 == 80U) a->want_on = m.d2 >= 64U;
        if (m.d1 == 81U && m.d2 >= 64U) tap(a);
    }
}

void pedal_tick(pedal_app_t *a, const pedal_in_t *in)
{
    a->ms++;

    /* a knob takes over when it is moved, so MIDI values survive until then */
    for (unsigned k = 0; k < FX_KNOBS; k++) {
        if (fabsf(in->pot[k] - a->pot_used[k]) > 0.01f) {
            a->pot_used[k] = in->pot[k];
            fx_set_knob(a->fx, k, in->pot[k]);
            if (k == 0U && a->effect == FX_DELAY && a->ms > 100U) { a->tap_ms = 0; fx_set_tap(a->fx, 0.0f); }
        }
    }
    if (in->exp_present) fx_set_knob(a->fx, 3, in->exp);     /* expression pedal: mix */
    if (in->enc_steps != 0) set_effect(a, (int)a->effect + in->enc_steps);
    if (pressed(&a->enc, in->enc_sw)) { a->tap_ms = 0; fx_set_tap(a->fx, 0.0f); }
    if (pressed(&a->fs1, in->fs1)) a->want_on = !a->want_on;
    if (pressed(&a->fs2, in->fs2)) tap(a);

    /* 9 V first, then the audio supply, the codec, the relay, the effect */
    const bool good = in->vin_mv <= PEDAL_VIN_MAX_MV && in->vin_mv >= (a->out.audio_on ? PEDAL_VIN_OFF_MV : PEDAL_VIN_ON_MV);
    if (!good) a->vin_bad = a->ms;
    if (!good || (!a->out.audio_on && a->ms - a->vin_bad < PEDAL_VIN_MS)) {
        a->out.audio_on = a->out.codec_on = a->out.relay = false;
        fx_set_active(a->fx, false);
    } else if (!a->out.audio_on) {
        a->out.audio_on = true; a->audio_since = a->ms;
    } else if (a->ms - a->audio_since >= PEDAL_AUDIO_MS) {
        if (!a->out.codec_on) { a->out.codec_on = true; a->codec_since = a->ms; }
        if (a->want_on && a->ms - a->codec_since >= PEDAL_CODEC_MS) {
            if (!a->out.relay) { a->out.relay = true; a->relay_since = a->ms; }
            if (a->ms - a->relay_since >= PEDAL_RELAY_MS) fx_set_active(a->fx, true);
            a->off_since = a->ms;
        } else if (a->out.relay) {
            fx_set_active(a->fx, false);                     /* fades to dry, then the relay lets go */
            if (a->ms - a->off_since >= PEDAL_FADE_MS) a->out.relay = false;
        }
    }
    a->out.led1 = a->out.relay;
    a->out.led2 = a->tap_ms != 0U && (a->ms - a->last_tap) % a->tap_ms < 40U;
}

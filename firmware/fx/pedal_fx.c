#include "pedal_fx.h"
#include <math.h>
#include <string.h>

#define TWO_PI 6.28318530718f
/* Freeverb tunings (Jezar at Dreampoint, public domain), scaled from 44.1 to 48 kHz */
#define COMBS(X)   X(1215) X(1293) X(1390) X(1476) X(1548) X(1623) X(1695) X(1760)
#define ALLPASS(X) X(605) X(480) X(371) X(245)
#define ITEM(n) n,
#define PLUS(n) + n
static const uint16_t comb_len[8] = {COMBS(ITEM)};
static const uint16_t ap_len[4]   = {ALLPASS(ITEM)};
_Static_assert((0 COMBS(PLUS) ALLPASS(PLUS)) == FX_REVERB_LEN, "reverb buffer length");

static float clampf(float v, float lo, float hi) { return v < lo ? lo : (v > hi ? hi : v); }
static float one_pole(float hz) { return 1.0f - expf(-TWO_PI * hz / FX_RATE); }
static float mixf(float a, float b, float t) { return a + (b - a) * t; }

/* Third-order soft clipper: linear for small signals, flat beyond +-1, no jump in slope. */
static float soft_clip(float x)
{
    x = clampf(x, -1.0f, 1.0f);
    return 1.5f * x - 0.5f * x * x * x;
}

/* Read a ring buffer d samples behind the write position, between samples linearly. */
static float ring_read(const float *buf, uint32_t size, uint32_t pos, float d)
{
    uint32_t i = (uint32_t)d;
    float f = d - (float)i;
    uint32_t a = (pos + size - i % size) % size;
    uint32_t b = (a + size - 1U) % size;
    return mixf(buf[a], buf[b], f);
}

void fx_init(pedal_fx_t *fx)
{
    memset(fx, 0, sizeof *fx);
    float *p = fx->reverb_buf;
    for (int i = 0; i < 8; i++) { fx->comb[i].buf = p; fx->comb[i].size = comb_len[i]; p += comb_len[i]; }
    for (int i = 0; i < 4; i++) { fx->allpass[i].buf = p; fx->allpass[i].size = ap_len[i]; p += ap_len[i]; }
    for (unsigned k = 0; k < FX_KNOBS; k++) fx->knob[k] = fx->smooth[k] = 0.5f;
    fx->delay_now = 0.35f * FX_RATE;
}

void fx_select(pedal_fx_t *fx, fx_id_t e)      { if ((unsigned)e < FX_COUNT) fx->pending = e; }
void fx_set_active(pedal_fx_t *fx, bool on)    { fx->active = on; }
void fx_set_knob(pedal_fx_t *fx, unsigned k, float v) { if (k < FX_KNOBS && v == v) fx->knob[k] = clampf(v, 0.0f, 1.0f); }
void fx_set_tap(pedal_fx_t *fx, float s)
{
    if (s == s) fx->tap_samples = s <= 0.0f ? 0.0f : clampf(s * FX_RATE, 0.02f * FX_RATE, (float)(FX_DELAY_MAX - 2U));
}

static float drive(pedal_fx_t *fx, float x, float gain, float tone_a, float level)
{
    /* 120 Hz high-pass before the clipper keeps low strings tight */
    float hp = 0.98441f * (fx->hp_y + x - fx->hp_x);
    fx->hp_x = x;
    /* two points per sample and their mean: less aliasing than clipping once */
    float a = soft_clip(gain * 0.5f * (hp + fx->hp_y)), b = soft_clip(gain * hp);
    fx->hp_y = hp;
    fx->tone += tone_a * (0.5f * (a + b) - fx->tone);
    return fx->tone * level;
}

static float reverb(pedal_fx_t *fx, float x, float feedback, float damp)
{
    float sum = 0.0f;
    for (int i = 0; i < 8; i++) {
        fx_comb_t *c = &fx->comb[i];
        float y = c->buf[c->pos];
        c->store += (1.0f - damp) * (y - c->store);
        c->buf[c->pos] = x * 0.03f + c->store * feedback + 1e-18f;
        if (++c->pos == c->size) c->pos = 0;
        sum += y;
    }
    for (int i = 0; i < 4; i++) {
        fx_comb_t *c = &fx->allpass[i];
        float y = c->buf[c->pos], out = y - sum;
        c->buf[c->pos] = sum + y * 0.5f;
        if (++c->pos == c->size) c->pos = 0;
        sum = out;
    }
    return sum;
}

void fx_process(pedal_fx_t *fx, const float *in, float *out, size_t n)
{
    const float knob_a = 1.0f - expf(-(float)n / (0.02f * FX_RATE)); /* 20 ms */
    const float fade_step = 1.0f / (0.010f * FX_RATE), glide = 1.0f / (0.08f * FX_RATE);
    for (unsigned k = 0; k < FX_KNOBS; k++) fx->smooth[k] += knob_a * (fx->knob[k] - fx->smooth[k]);
    const float k0 = fx->smooth[0], k1 = fx->smooth[1], k2 = fx->smooth[2], mix = fx->smooth[3];

    /* slow maths once per block */
    float c0 = 0, c1 = 0, c2 = 0;
    switch (fx->effect) {
    case FX_DRIVE:   c0 = powf(10.0f, k0 * 2.0f); c1 = one_pole(700.0f * powf(12.0f, k1)); c2 = k2 / sqrtf(sqrtf(c0)); break;
    case FX_TREMOLO: c0 = (0.5f + 11.5f * k0 * k0) / FX_RATE; c1 = k1; c2 = 1.0f + 15.0f * k2; break;
    case FX_CHORUS:  c0 = (0.05f + 5.0f * k0 * k0) / FX_RATE; c1 = 0.005f * FX_RATE * k1; c2 = 0.6f * k2; break;
    case FX_DELAY:   c0 = fx->tap_samples > 0.0f ? fx->tap_samples : (0.02f + 1.45f * k0 * k0) * FX_RATE; c1 = 0.95f * k1; c2 = one_pole(800.0f * powf(12.0f, k2)); break;
    case FX_REVERB:  c0 = 0.7f + 0.28f * k0; c1 = 0.05f + 0.6f * k1; c2 = one_pole(1500.0f * powf(8.0f, k2)); break;
    default: break;
    }

    for (size_t i = 0; i < n; i++) {
        const float x = in[i];
        float wet = x, y;
        const bool change = fx->pending != fx->effect;
        const float target = fx->active && !change ? 1.0f : 0.0f;
        fx->fade = clampf(fx->fade + (target > fx->fade ? fade_step : -fade_step), target > fx->fade ? 0.0f : target, target > fx->fade ? target : 1.0f);

        fx->delay_buf[fx->dpos] = 0.0f; /* overwritten below when the delay runs */
        if (fx->effect != FX_CHORUS) {  /* keep the short line filled: chorus then starts without a click */
            fx->cpos = (fx->cpos + 1U) % FX_CHORUS_MAX;
            fx->chorus_buf[fx->cpos] = x;
        }
        switch (fx->effect) {
        case FX_DRIVE: wet = drive(fx, x, c0, c1, c2); break;
        case FX_TREMOLO: {
            fx->phase += c0; if (fx->phase >= 1.0f) fx->phase -= 1.0f;
            float s = sinf(TWO_PI * fx->phase);                      /* shape: sine towards square */
            s = s * c2 / (1.0f + (c2 - 1.0f) * fabsf(s));
            wet = x * (1.0f - c1 * (0.5f - 0.5f * s)); break; }
        case FX_CHORUS: {
            fx->phase += c0; if (fx->phase >= 1.0f) fx->phase -= 1.0f;
            float d = 0.007f * FX_RATE + c1 * sinf(TWO_PI * fx->phase);
            float v = ring_read(fx->chorus_buf, FX_CHORUS_MAX, fx->cpos, d);
            fx->cpos = (fx->cpos + 1U) % FX_CHORUS_MAX;
            fx->chorus_buf[fx->cpos] = x + c2 * fx->fade * v;  /* feedback fades in too: a step here would click 7 ms later */
            wet = v; break; }
        case FX_DELAY: {
            /* glides like tape, no clicks; the smallest step keeps rounding from stopping it short */
            float gap = c0 - fx->delay_now, step = glide * gap;
            if (fabsf(step) < 0.004f) step = clampf(gap, -0.004f, 0.004f);
            fx->delay_now += step;
            float v = ring_read(fx->delay_buf, FX_DELAY_MAX, fx->dpos, fx->delay_now);
            fx->tone += c2 * (v - fx->tone);
            /* no new sound while fading out, so repeats do not come back later */
            fx->delay_buf[fx->dpos] = soft_clip((x * fx->fade + c1 * fx->tone) * (2.0f / 3.0f));
            wet = v; break; }
        case FX_REVERB: {
            float v = reverb(fx, x * fx->fade, c0, c1);
            fx->tone += c2 * (v - fx->tone); wet = fx->tone; break; }
        default: break;
        }
        fx->dpos = (fx->dpos + 1U) % FX_DELAY_MAX;

        /* delay and reverb add to the dry sound, the others replace it */
        y = fx->effect == FX_DELAY || fx->effect == FX_REVERB ? x + mix * wet : mixf(x, wet, mix);
        out[i] = clampf(mixf(x, y, fx->fade), -1.0f, 1.0f);

        if (change && fx->fade <= 0.0f) {
            fx->effect = fx->pending;
            fx->tone = fx->hp_x = fx->hp_y = fx->phase = 0.0f;
            memset(fx->reverb_buf, 0, sizeof fx->reverb_buf);
            for (int k = 0; k < 8; k++) fx->comb[k].store = 0.0f;
            fx_process(fx, in + i + 1, out + i + 1, n - i - 1);      /* rest of the block with the new effect; one level deep */
            return;
        }
    }
}

const char *fx_name(fx_id_t e)
{
    static const char *const names[FX_COUNT] = {"CLEAN", "DRIVE", "TREMOLO", "CHORUS", "DELAY", "REVERB"};
    return (unsigned)e < FX_COUNT ? names[e] : "?";
}

const char *fx_knob_name(fx_id_t e, unsigned k)
{
    static const char *const names[FX_COUNT][FX_KNOBS] = {{"-", "-", "-", "-"}, {"GAIN", "TONE", "LEVEL", "MIX"}, {"RATE", "DEPTH", "SHAPE", "MIX"},
        {"RATE", "DEPTH", "REGEN", "MIX"}, {"TIME", "REPEATS", "TONE", "MIX"}, {"SIZE", "DAMP", "TONE", "MIX"}};
    return (unsigned)e < FX_COUNT && k < FX_KNOBS ? names[e][k] : "?";
}

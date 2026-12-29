/* Host tests: what a player would hear going wrong. Each check prints its measured value. */
#include "pedal_fx.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
static pedal_fx_t *fx; static int failed, checks;
#define CHECK(cond, ...) do { checks++; int ok_ = (cond); if (!ok_) failed++; printf("%s ", ok_ ? "ok  " : "FAIL"); printf(__VA_ARGS__); putchar('\n'); } while (0)
#define SEC 48000

static void run(const float *in, float *out, size_t n) { for (size_t i = 0; i < n; i += FX_BLOCK) fx_process(fx, in + i, out + i, n - i < FX_BLOCK ? n - i : FX_BLOCK); }
static void settle(void) { static float z[SEC / 4]; run(memset(z, 0, sizeof z), z, SEC / 4); }
static void start(fx_id_t e, float a, float b, float c, float m)
{
    fx_init(fx); fx_select(fx, e); fx_set_active(fx, true);
    fx_set_knob(fx, 0, a); fx_set_knob(fx, 1, b); fx_set_knob(fx, 2, c); fx_set_knob(fx, 3, m); settle();
}
static void sine(float *x, size_t n, float hz, float amp) { for (size_t i = 0; i < n; i++) x[i] = amp * sinf(6.2831853f * hz * (float)i / SEC); }
static double rms(const float *x, size_t n) { double s = 0; for (size_t i = 0; i < n; i++) s += (double)x[i] * x[i]; return sqrt(s / (double)n); }
static float peak(const float *x, size_t n) { float p = 0; for (size_t i = 0; i < n; i++) p = fmaxf(p, fabsf(x[i])); return p; }
static float jump(const float *x, size_t n) { float p = 0; for (size_t i = 1; i < n; i++) p = fmaxf(p, fabsf(x[i] - x[i - 1])); return p; }
static size_t argmax(const float *x, size_t a, size_t b) { size_t m = a; for (size_t i = a; i < b; i++) if (fabsf(x[i]) > fabsf(x[m])) m = i; return m; }

int main(void)
{
    static float in[4 * SEC], out[4 * SEC]; fx = malloc(sizeof *fx);
    printf("state: %zu bytes\n", sizeof *fx);
    CHECK(sizeof *fx <= 512U * 1024U, "state fits the 512 KiB AXI SRAM");

    /* bypass is bit-exact */
    fx_init(fx); fx_select(fx, FX_REVERB); fx_set_active(fx, false); sine(in, SEC, 440, 0.8f); run(in, out, SEC);
    CHECK(memcmp(in, out, SEC * sizeof *in) == 0, "bypass leaves every sample unchanged");

    /* every effect, every knob corner: finite, inside full scale, silent when the input is silent */
    for (int e = 0; e < FX_COUNT; e++) {
        float worst = 0, tail = 0; int finite = 1;
        for (int k = 0; k < 16; k++) {
            start((fx_id_t)e, (float)(k & 1), (float)(k >> 1 & 1), (float)(k >> 2 & 1), (float)(k >> 3 & 1));
            sine(in, SEC, 196, 1.0f); memset(in + SEC, 0, SEC * sizeof *in); run(in, out, 2 * SEC);
            for (size_t i = 0; i < 2 * SEC; i++) finite &= isfinite(out[i]) != 0;
            worst = fmaxf(worst, peak(out, 2 * SEC));
            fx_set_active(fx, false); memset(in, 0, sizeof in); run(in, out, SEC); tail = fmaxf(tail, peak(out + SEC / 10, SEC / 2));
        }
        CHECK(finite && worst <= 1.0f && tail == 0.0f, "%-8s 16 knob corners: peak %.3f, after bypass %.1e", fx_name((fx_id_t)e), worst, tail);
    }

    /* tap tempo: the echo arrives when it should */
    start(FX_DELAY, 0.5f, 0.5f, 1.0f, 1.0f); fx_set_tap(fx, 0.5f); for (int i = 0; i < 8; i++) settle();
    memset(in, 0, sizeof in); in[0] = 0.5f; run(in, out, 2 * SEC); size_t t = argmax(out, 100, 2 * SEC);
    CHECK(labs((long)t - SEC / 2) <= 2, "tap 500 ms: echo after %.2f ms", t / 48.0);
    size_t t2 = argmax(out, t + 1000, 2 * SEC); CHECK(fabsf(out[t2]) < fabsf(out[t]), "second echo quieter: %.3f after %.3f", fabsf(out[t2]), fabsf(out[t]));

    /* longest repeats must not build up without end */
    start(FX_DELAY, 0.1f, 1.0f, 1.0f, 1.0f); sine(in, 4 * SEC, 110, 0.9f); run(in, out, 4 * SEC); memset(in, 0, sizeof in);
    double a = 0, b = 0; for (int i = 0; i < 6; i++) { run(in, out, 4 * SEC); if (!i) a = rms(out, SEC); b = rms(out + 3 * SEC, SEC); }
    CHECK(b < 0.05 * a, "full repeats still die away: %.4f to %.6f in 24 s", a, b);

    /* reverb: a tail that decays */
    start(FX_REVERB, 0.8f, 0.3f, 1.0f, 1.0f); memset(in, 0, sizeof in); in[0] = 0.9f; run(in, out, 4 * SEC);
    CHECK(rms(out + SEC / 10, SEC / 10) > 1e-4 && rms(out + 3 * SEC, SEC) < 0.1 * rms(out + SEC / 10, SEC / 10), "reverb tail: %.5f at 0.1 s, %.6f after 3 s", rms(out + SEC / 10, SEC / 10), rms(out + 3 * SEC, SEC));

    /* drive adds harmonics; tremolo moves the level */
    start(FX_DRIVE, 0.8f, 1.0f, 0.5f, 1.0f); sine(in, SEC, 200, 0.3f); run(in, out, SEC); double re = 0, im = 0; for (int i = 0; i < SEC / 2; i++) { double p = 6.283185307 * 200 * i / SEC; re += out[i + SEC / 2] * cos(p); im += out[i + SEC / 2] * sin(p); }
    double f0 = 2 * sqrt(re * re + im * im) / (SEC / 2), all = rms(out + SEC / 2, SEC / 2), thd = sqrt(fmax(all * all - f0 * f0 / 2, 0)) / (f0 / sqrt(2));
    CHECK(thd > 0.1 && thd < 0.6, "drive at 200 Hz: %.0f %% harmonics", 100 * thd);
    start(FX_TREMOLO, 0.4f, 1.0f, 0.0f, 1.0f); for (size_t i = 0; i < 2 * SEC; i++) in[i] = 0.5f; run(in, out, 2 * SEC); float lo = 1, hi = 0; for (size_t i = SEC / 2; i < 2 * SEC; i++) { lo = fminf(lo, out[i]); hi = fmaxf(hi, out[i]); }
    CHECK(lo < 0.01f && hi > 0.49f, "tremolo swings %.3f to %.3f of 0.5", lo, hi);

    /* footswitch and effect changes while playing: no step larger than the music itself makes */
    for (int e = 1; e < FX_COUNT; e++) {
        start((fx_id_t)e, 0.5f, 0.5f, 0.5f, 0.5f); sine(in, SEC, 110, 0.5f); run(in, out, SEC); float normal = jump(out, SEC);
        fx_set_active(fx, false); run(in, out, SEC); float s = jump(out, SEC); fx_set_active(fx, true); run(in, out, SEC); s = fmaxf(s, jump(out, SEC));
        fx_select(fx, (fx_id_t)(e % 5 + 1)); run(in, out, SEC); s = fmaxf(s, jump(out, SEC));
        CHECK(s < 2.0f * normal + 0.02f, "%-8s switching: largest step %.4f, playing %.4f", fx_name((fx_id_t)e), s, normal);
    }

    /* bad values from a cable or a knob */
    start(FX_DELAY, 0.5f, 0.5f, 0.5f, 0.5f); fx_set_knob(fx, 0, NAN); fx_set_knob(fx, 9, 1); fx_set_tap(fx, 1e9f); fx_set_tap(fx, NAN); fx_select(fx, (fx_id_t)99); sine(in, SEC, 330, 0.5f); run(in, out, SEC);
    CHECK(isfinite(rms(out, SEC)) && peak(out, SEC) <= 1.0f, "NaN, wrong knob, wrong effect, huge tap time are survived");
    printf("%d checks, %d failed\n", checks, failed); free(fx); return failed != 0;
}

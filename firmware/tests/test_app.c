#include "pedal_app.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
static int failed, checks;
#define CHECK(c, ...) do { checks++; int ok_ = (c); failed += !ok_; printf("%s ", ok_ ? "ok  " : "FAIL"); printf(__VA_ARGS__); putchar('\n'); } while (0)
static pedal_app_t a; static pedal_in_t in;
static void ms(int n) { while (n--) pedal_tick(&a, &in); }
static void press(bool *b, int hold, int rest) { *b = true; ms(hold); *b = false; ms(rest); }
static void midi(int n, const uint8_t *b) { while (n--) pedal_midi_byte(&a, *b++); }
#define MIDI(...) do { const uint8_t m_[] = {__VA_ARGS__}; midi((int)sizeof m_, m_); } while (0)
static void boot(void) { in = (pedal_in_t){.pot = {.5f, .5f, .5f, .5f}, .vin_mv = 9000}; pedal_init(&a, a.fx); ms(400); }

int main(void)
{
    a.fx = malloc(sizeof(pedal_fx_t));
    /* without 9 V: audio supply, codec and relay must stay off, whatever the player presses */
    pedal_fx_t *fx = a.fx; in = (pedal_in_t){.vin_mv = 0}; pedal_init(&a, fx); ms(500); press(&in.fs1, 30, 500);
    CHECK(!a.out.audio_on && !a.out.codec_on && !a.out.relay && !a.fx->active, "no supply: audio supply, codec, relay and effect stay off");
    in.vin_mv = 5000; ms(500);
    CHECK(!a.out.audio_on && !a.out.codec_on && !a.out.relay && !a.fx->active, "5 V only (computer, plain charger): audio part stays off, bypass");
    in.vin_mv = 9000; ms(5); in.vin_mv = 5000; ms(2); in.vin_mv = 9000; ms(PEDAL_VIN_MS - 2); bool jump = a.out.audio_on; in.vin_mv = 5000; ms(5);
    CHECK(!jump && !a.out.audio_on, "a short 9 V pulse starts nothing");
    in.vin_mv = 12000; ms(500);
    CHECK(!a.out.audio_on && !a.out.relay, "12 V: more than was asked for, audio part stays off");
    in.vin_mv = 5000; ms(5); in.vin_mv = 9000; int t_audio = 0, t_codec = 0, t_on = 0;
    for (int i = 1; i <= 600; i++) { ms(1); if (!t_audio && a.out.audio_on) t_audio = i; if (!t_codec && a.out.codec_on) t_codec = i; if (!t_on && a.out.relay) t_on = i; }
    CHECK(t_audio >= (int)PEDAL_VIN_MS && t_codec - t_audio >= (int)PEDAL_AUDIO_MS && t_on - t_codec >= (int)PEDAL_CODEC_MS, "charger agrees to 9 V: audio supply, then codec, then relay");
    in.vin_mv = 5000; ms(50);
    in.vin_mv = 9000; ms(PEDAL_VIN_MS + PEDAL_AUDIO_MS + PEDAL_CODEC_MS - 5); bool early = a.out.relay; ms(50);
    CHECK(!early && a.out.relay, "9 V arrives: relay waits for the codec");
    in.vin_mv = 7500; ms(5); bool held = a.out.relay; in.vin_mv = 7000; ms(1);
    CHECK(held && !a.out.relay && !a.out.codec_on, "sagging supply: held at 7.5 V, dry bypass at 7.0 V");

    boot(); CHECK(!a.out.relay, "starts in true bypass");
    in.fs1 = true; int t_relay = 0, t_fx = 0; for (int i = 1; i < 60; i++) { ms(1); if (a.out.relay && !t_relay) t_relay = i; if (a.fx->active && !t_fx) t_fx = i; }
    CHECK(t_relay && t_fx >= t_relay + (int)PEDAL_RELAY_MS, "on: relay after %d ms, effect after %d ms", t_relay, t_fx);
    in.fs1 = false; ms(50); in.fs1 = true; t_relay = t_fx = 0; for (int i = 1; i < 60; i++) { ms(1); if (!a.out.relay && !t_relay) t_relay = i; if (!a.fx->active && !t_fx) t_fx = i; }
    CHECK(t_fx && t_relay >= t_fx + 10, "off: effect fades from %d ms, relay lets go at %d ms", t_fx, t_relay);
    in.fs1 = false; ms(50); bool on = a.want_on; for (int i = 0; i < 9; i++) { in.fs1 = i & 1; ms(1); } in.fs1 = true; ms(40);
    CHECK(a.want_on != on, "a bouncing switch counts once"); in.fs1 = false; ms(50);

    in.enc_steps = 1; ms(1); in.enc_steps = 0; CHECK(a.effect == FX_TREMOLO, "encoder: next effect");
    in.enc_steps = -2; ms(1); in.enc_steps = 0; CHECK(a.effect == FX_REVERB, "encoder wraps and skips CLEAN");

    press(&in.fs2, 30, 470); press(&in.fs2, 30, 100); CHECK(a.tap_ms == 500 && fabsf(a.fx->tap_samples - 24000) < 1, "tap tempo: %u ms", a.tap_ms);
    ms(5000); press(&in.fs2, 30, 100); CHECK(a.tap_ms == 500, "a tap long after the last one starts anew");
    for (int i = 0; i < 25; i++) { MIDI(0xF8); ms(25); } CHECK(a.tap_ms == 600, "MIDI clock 100 bpm: %u ms", a.tap_ms);

    MIDI(0xC0, 3); CHECK(a.effect == FX_DELAY, "program change 4: delay");
    MIDI(0xB0, 20, 127, 21, 0xF8, 0); CHECK(a.fx->knob[0] == 1.0f && a.fx->knob[1] == 0.0f, "running status with a clock byte in between");
    ms(100); CHECK(a.fx->knob[0] == 1.0f, "MIDI value stays until the knob is moved"); in.pot[0] = 0.2f; ms(1); CHECK(fabsf(a.fx->knob[0] - 0.2f) < 1e-6f && a.tap_ms == 0, "then the knob takes over, also from tap tempo");
    MIDI(0xF0, 1, 2, 80, 127, 0xF7, 80, 127); MIDI(0xB1, 21, 127); CHECK(a.fx->knob[1] == 0.0f && !a.midi.running == 0, "SysEx and other channels are ignored");
    in.exp_present = true; in.exp = 0.9f; ms(1); CHECK(fabsf(a.fx->knob[3] - 0.9f) < 1e-6f, "expression pedal sets the mix");
    srand(1); for (int i = 0; i < 2000000; i++) pedal_midi_byte(&a, (uint8_t)rand()); ms(10);
    CHECK(a.effect > FX_CLEAN && a.effect < FX_COUNT, "two million random MIDI bytes are survived");
    printf("%d checks, %d failed\n", checks, failed); free(fx); return failed != 0;
}

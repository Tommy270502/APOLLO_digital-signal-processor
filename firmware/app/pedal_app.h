/* What the pedal does with its controls. Portable: the board layer fills pedal_in_t once per
 * millisecond, calls pedal_tick(), and copies pedal_out_t to the pins. */
#ifndef PEDAL_APP_H
#define PEDAL_APP_H
#include "midi.h"
#include "pedal_fx.h"

/* USB-C supply: 5 V after plugging in, 9 V once the charger has agreed. The audio part needs 9 V. */
#define PEDAL_VIN_ON_MV   8000U   /* the audio supply may be switched on above this ... */
#define PEDAL_VIN_OFF_MV  7200U   /* ... and goes off below this */
#define PEDAL_VIN_MAX_MV  11000U  /* more than 9 V was never asked for: stay off */
#define PEDAL_VIN_MS      20U     /* the voltage must hold this long before anything starts */
#define PEDAL_AUDIO_MS    50U     /* rise of the audio supplies before the codec leaves reset */
#define PEDAL_CODEC_MS    300U    /* codec start-up before the relay may close */
#define PEDAL_RELAY_MS    8U      /* relay settling, contacts bounce */
#define PEDAL_FADE_MS     12U     /* longer than the 10 ms fade in pedal_fx */
#define PEDAL_TAP_MAX_MS  2000U

typedef struct {
    float    pot[FX_KNOBS];       /* 0..1 */
    float    exp;                 /* 0..1 */
    bool     exp_present;
    bool     fs1, fs2, enc_sw;    /* true = pressed, not debounced */
    int8_t   enc_steps;           /* detents since the last call */
    uint32_t vin_mv;              /* supply from USB-C */
} pedal_in_t;

typedef struct {
    bool audio_on;                /* true: closes the switch of the audio supply */
    bool codec_on;                /* false: hold the codec in reset and its bus quiet */
    bool relay;                   /* true: signal goes through the processor */
    bool led1, led2;
} pedal_out_t;

typedef struct { bool stable, raw; uint8_t count; } button_t;

typedef struct {
    pedal_fx_t *fx;
    pedal_out_t out;
    button_t fs1, fs2, enc;
    midi_parser_t midi;
    fx_id_t  effect;
    uint8_t  midi_channel;        /* 0..15 */
    bool     want_on;             /* what the player asked for */
    uint32_t ms, vin_bad, audio_since, codec_since, relay_since, off_since, last_tap, tap_ms;
    uint32_t clock_first; uint8_t clock_count;
    float    pot_used[FX_KNOBS];  /* last pot position taken over */
} pedal_app_t;

void pedal_init(pedal_app_t *a, pedal_fx_t *fx);
void pedal_tick(pedal_app_t *a, const pedal_in_t *in);     /* every 1 ms */
void pedal_midi_byte(pedal_app_t *a, uint8_t byte);        /* same context as pedal_tick */
#endif

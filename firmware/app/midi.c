#include "midi.h"

static uint8_t data_bytes(uint8_t status)
{
    switch (status & 0xF0U) {
    case 0xC0U: case 0xD0U: return 1;
    case 0xF0U: return status == 0xF2U ? 2 : (status == 0xF1U || status == 0xF3U ? 1 : 0);
    default: return 2;
    }
}

bool midi_feed(midi_parser_t *p, uint8_t b, midi_msg_t *out)
{
    if (b >= 0xF8U) { *out = (midi_msg_t){b, 0, 0}; return true; }  /* clock etc.: does not disturb the rest */
    if (b >= 0x80U) {
        p->count = 0;
        p->running = (b == 0xF0U || b == 0xF7U) ? 0 : b;            /* SysEx: ignore data until the next status */
        if (b == 0xF6U) { p->running = 0; *out = (midi_msg_t){b, 0, 0}; return true; }
        return false;
    }
    if (p->running == 0U) return false;
    p->data[p->count++] = b;
    if (p->count < data_bytes(p->running)) return false;
    *out = (midi_msg_t){p->running, p->data[0], p->count > 1U ? p->data[1] : 0U};
    p->count = 0;
    if (p->running >= 0xF0U) p->running = 0;                        /* system messages have no running status */
    return true;
}

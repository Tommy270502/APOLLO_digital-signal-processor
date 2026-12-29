/* MIDI byte stream to messages: running status, real-time bytes anywhere, SysEx skipped. */
#ifndef MIDI_H
#define MIDI_H
#include <stdbool.h>
#include <stdint.h>
typedef struct { uint8_t status, d1, d2; } midi_msg_t;          /* status without data: d1 = d2 = 0 */
typedef struct { uint8_t running, data[2], count; } midi_parser_t;
bool midi_feed(midi_parser_t *p, uint8_t byte, midi_msg_t *out); /* true: *out holds a complete message */
#endif

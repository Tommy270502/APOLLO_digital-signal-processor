CC ?= gcc
CFLAGS ?= -std=c11 -O2 -Wall -Wextra -Werror -Ifx -Iapp
SRC := fx/pedal_fx.c app/midi.c app/pedal_app.c
HDR := $(wildcard fx/*.h app/*.h)
T := fx app
test: $(T:%=run-%)
sanitize: $(T:%=san-%)                       # the same tests with memory and arithmetic checks
run-%: build/test_%
	./$<
san-%: build/san_%
	./$<
build/test_%: tests/test_%.c $(SRC) $(HDR)
	@mkdir -p build
	$(CC) $(CFLAGS) $< $(SRC) -o $@ -lm
build/san_%: tests/test_%.c $(SRC) $(HDR)
	@mkdir -p build
	$(CC) $(CFLAGS) -O1 -g -fsanitize=address,undefined $< $(SRC) -o $@ -lm
clean:
	rm -rf build
.PHONY: test sanitize clean
.PRECIOUS: build/test_% build/san_%

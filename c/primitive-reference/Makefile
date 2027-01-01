CC ?= cc
CFLAGS ?= -std=c11 -O2 -Wall -Wextra -Werror

all: aes_test

aes_test: aes_test.c aes.c aes.h
	$(CC) $(CFLAGS) aes_test.c aes.c -o $@

test: aes_test
	./aes_test

clean:
	rm -f aes_test

.PHONY: all test clean
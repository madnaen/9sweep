CROSS   ?= arm-none-eabi-
CC      := $(CROSS)gcc
OBJCOPY := $(CROSS)objcopy
SIZE    := $(CROSS)size
HOST_CC ?= cc
PYTHON  ?= python3

BUILD    := build
KARA_INC := ../../kara/out

CFLAGS := -mcpu=cortex-m4 -mthumb -mfpu=fpv4-sp-d16 -mfloat-abi=hard \
          -std=c99 -Os -ffreestanding -fno-builtin -fdata-sections -ffunction-sections \
          -Wall -Wextra -Wdouble-promotion -Werror -Isrc -I$(KARA_INC)

LDFLAGS := -T linker/nrf52840_s140.ld -nostdlib -nostartfiles -Wl,--gc-sections
LIBGCC  = $(shell $(CC) $(CFLAGS) -print-libgcc-file-name)

SRCS := src/startup.c src/board_nrf52840.c src/saadc_nrf52840.c \
        src/matrix_scan.c src/keymap_9sweep.c src/usb_hid_9sweep.c \
        src/hid_consumer.c src/power_nrf52840.c src/split_proto.c \
        src/config_blob.c src/nvm_ring.c src/nvm_nrf52840.c \
        src/live_proto.c src/live_handler.c src/main.c

HOST_TEST_SRCS := tests/test_keymap_engine.c src/saadc_nrf52840.c \
                  src/matrix_scan.c src/keymap_9sweep.c src/usb_hid_9sweep.c \
                  src/hid_consumer.c src/power_nrf52840.c src/split_proto.c \
                  src/config_blob.c src/nvm_ring.c src/nvm_nrf52840.c \
                  src/live_proto.c src/live_handler.c

.PHONY: all clean uf2 test

all: uf2

test:
	mkdir -p $(BUILD)
	$(HOST_CC) -std=c99 -O2 -Wall -Wextra -Wdouble-promotion -Werror -Isrc -I$(KARA_INC) $(HOST_TEST_SRCS) -o $(BUILD)/test_keymap_engine
	./$(BUILD)/test_keymap_engine

$(BUILD)/9sweep_t3.elf: $(SRCS) linker/nrf52840_s140.ld $(KARA_INC)/9sweep_core_f32.h
	mkdir -p $(BUILD)
	$(CC) $(CFLAGS) $(SRCS) $(LDFLAGS) $(LIBGCC) -o $@
	$(SIZE) $@

$(BUILD)/9sweep_t3.hex: $(BUILD)/9sweep_t3.elf
	$(OBJCOPY) -O ihex $< $@

$(BUILD)/9sweep_t3.bin: $(BUILD)/9sweep_t3.elf
	$(OBJCOPY) -O binary $< $@

uf2: $(BUILD)/9sweep_t3.hex $(BUILD)/9sweep_t3.bin
	$(PYTHON) scripts/bin2uf2.py $(BUILD)/9sweep_t3.bin $(BUILD)/9sweep_t3_standalone.uf2 --base 0x00026000 --family 0xADA52840

clean:
	rm -rf $(BUILD)

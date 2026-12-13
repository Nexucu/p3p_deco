#include <stdint.h>

int32_t sub_00010348(void* a0) {
    int32_t s0 = (int32_t)a0;
    if (s0 == 0) {
        return 0;
    }
    int32_t v0 = *(int32_t*)((uint8_t*)s0 + 0x2c);
    return v0;
}

int32_t sub_00015688(int32_t a0) {
    if (a0 < 3) {
        return 0;
    }
    return 0;
}

int16_t sub_000160a0(int32_t a0, int16_t a1, int16_t a2, int16_t a3) {
    if (a0 >= 7) {
        return 0;
    }
    int16_t* t0 = (int16_t*)((uint8_t*)&a0 + (a0 << 1));
    int16_t result = t0[0];
    return result;
}

int32_t sub_000182f0(void* a0) {
    void* s0 = *(void**)((uint8_t*)a0 + 0x38);
    if (s0 == 0) {
        return 0;
    }
    int32_t v1 = *(int32_t*)s0;
    if (v1 == 0) {
        return 0;
    }
    if (v1 == 1) {
        int32_t a0_val = *(int32_t*)((uint8_t*)s0 + 4);
        return 1;
    }
    return -1;
}

int32_t sub_0001a714(void) {
    int32_t v0 = *(int32_t*)(0x08000000 + 0x63e4);
    if (v0 == 0) {
        return 0;
    }
    return 0;
}

int32_t sub_000271bc(void* a0) {
    return 0;
}

int32_t sub_00028e0c(void* a0) {
    return 0;
}

int32_t sub_0002e688(void* a0) {
    return 0;
}

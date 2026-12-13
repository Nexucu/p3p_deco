#include <stdint.h>

extern void sceKernelExitGame(void);

void module_start(int argc, char* argv[]) {
    int32_t s3 = argc;
    int32_t s2 = (int32_t)argv;
    
    if (s3 == 0) {
        return;
    }
    
    sceKernelExitGame();
}

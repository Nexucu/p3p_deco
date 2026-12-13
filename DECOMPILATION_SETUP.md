# P3P Decompilation Setup - Complete

## ✅ Verified & Ready

| Component | Status |
|-----------|--------|
| EBOOT.BIN | `baserom/EBOOT.BIN` - Hash verified (352a32f7d151a09ab5c9ebdac7cfbc1bb7e632ec) |
| Segments | Code: 0x00000000-0x3B18F4, Data: 0x003B1900-0x3B1A00 |
| Symbols | `config/symbols.txt` - 12 functions defined |
| Source | `src/entry.c`, `src/leaf.c`, `src/wrappers.c` |
| Disassembler | Capstone-based (works without pspdev) |

## 📋 Defined Functions (config/symbols.txt)

| Function | Vaddr | Size | File | Notes |
|----------|-------|------|------|-------|
| module_start | 0x00000108 | 0x120 | entry.c | Module entry point |
| sub_00010348 | 0x00010348 | 0x34 | leaf.c | Leaf, loads struct field |
| sub_00015688 | 0x00015688 | 0x28 | leaf.c | Leaf, bounds check |
| sub_000160a0 | 0x000160a0 | 0x30 | leaf.c | Leaf, array access |
| sub_000182f0 | 0x000182f0 | 0x40 | leaf.c | Leaf, struct traversal |
| sub_0001a714 | 0x0001a714 | 0x30 | leaf.c | Leaf, global access |
| sub_000271bc | 0x000271bc | 0x2c | leaf.c | Leaf (stub) |
| sub_00028e0c | 0x00028e0c | 0x30 | leaf.c | Leaf (stub) |
| sub_0002e688 | 0x0002e688 | 0x30 | leaf.c | Leaf (stub) |
| sub_00000518 | 0x00000518 | 0x20 | wrappers.c | Calls sceKernelExitGame |
| sub_000010d4 | 0x000010d4 | 0x18 | wrappers.c | Wrapper |
| sub_000010f0 | 0x000010f0 | 0x18 | wrappers.c | Wrapper |

## 🔧 Commands (require pspdev Docker)

```bash
# In pspdev Docker (ghcr.io/pspdev/pspdev):
python3 tools/p3p.py info           # Verify EBOOT
python3 tools/p3p.py asm sub_00010348   # Disassemble function
python3 tools/p3p.py check sub_00010348 # Compile & compare
python3 tools/p3p.py status         # Overall progress
```

## 🐳 Run in pspdev Docker

```bash
docker run --rm -it -v $(pwd):/workspace ghcr.io/pspdev/pspdev
cd /workspace
python3 tools/p3p.py info
```

## 📦 CPK Assets (umd0.cpk, umd1.cpk)

Extract with external tools:
- **CriPakTools** (GUI): https://github.com/Crimson-Git/CriPakTools/releases
- **quickbms**: `quickbms criware_cpk.bms umd0.cpk output/`
- **Dragon Unpacker**

Asset types: `.gmo` (models), `.gim/.tm2` (textures), `.at3/.vag` (audio), `.bin/.dat` (scripts)

## 🎯 Next Steps

1. **Run in pspdev Docker** to verify compiler flags match
2. **Start with leaf functions** (sub_00010348, sub_00015688, etc.)
3. **Use capstone disassembly** to write matching C
4. **Iterate with `check`** until byte-perfect match
5. **Document structures** in `include/` as discovered
6. **Progress to complex functions** using known SDK calls as anchors

## 📚 Known SDK Imports (from NIDs)

Key functions the game imports:
- `sceIoOpen`, `sceIoRead`, `sceIoWrite`, `sceIoClose`, `sceIoLseek`
- `sceKernelExitGame`, `sceKernelCpuSuspendIntr`, `sceKernelCpuResumeIntr`
- `sceKernelLockLwMutex`, `sceKernelUnlockLwMutex`
- `sceKernelMemcpy`, `sceKernelMemset`
- `sceKernelGetThreadId`, `sceKernelDelayThread`
- `sceKernelPrintf`, `sceKernelAllocPartitionMemory`
- `sceKernelCreateSema`, `sceKernelWaitEventFlag`
- `strstr`, `strpbrk`, `memset`, `memcpy`, `sqrtf`

These appear as calls to addresses in `.sceStub.text` (0x37BACC+).